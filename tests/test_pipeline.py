"""End-to-end and unit tests for the Humanitarian Aid Allocation system."""

from pathlib import Path
import pytest

from src.data_loader import (
    compute_region_demands,
    get_disaster_message_stats,
    load_disaster_messages,
    load_india_floods,
    sample_urgent_reports,
)
from src.models import ExtractedNeeds, GuidelineChunk
from src.optimizer import optimize_aid_allocation
from src.rag_engine import _chunk_text
from src.agent_graph import run_end_to_end_pipeline


def test_data_loader_and_region_demands():
    flood_df = load_india_floods()
    assert not flood_df.empty
    assert "Estimated_Affected_Pop" in flood_df.columns

    needs = ExtractedNeeds(
        food_need_score=0.8,
        water_need_score=0.9,
        medical_need_score=0.7,
        shelter_need_score=0.6,
        urgency_level="Critical",
        key_hazards=["Severe flooding", "Water contamination"],
        summary="Critical water and food shortages reported.",
    )
    demands = compute_region_demands(flood_df, extracted_needs=needs, top_n_regions=5)
    assert len(demands) == 5
    for d in demands:
        assert 0.0 <= d.priority_score <= 100.0
        assert d.water_demand_liters > 0
        assert d.food_demand_rations > 0
        assert d.medical_demand_kits >= 1.0


def test_disaster_messages_loader():
    df = load_disaster_messages("val", max_rows=500)
    assert len(df) > 0
    stats = get_disaster_message_stats(df)
    assert not stats.empty
    samples = sample_urgent_reports(df, n=4)
    assert len(samples) == 4


def test_ortools_optimizer_scarcity_and_equity():
    flood_df = load_india_floods()
    demands = compute_region_demands(flood_df, top_n_regions=4)

    total_w_demand = sum(d.water_demand_liters for d in demands)
    total_f_demand = sum(d.food_demand_rations for d in demands)
    total_m_demand = sum(d.medical_demand_kits for d in demands)

    # Test under 50% scarcity
    avail_w = total_w_demand * 0.5
    avail_f = total_f_demand * 0.5
    avail_m = total_m_demand * 0.5

    summary = optimize_aid_allocation(
        regions=demands,
        available_water_liters=avail_w,
        available_food_rations=avail_f,
        available_medical_kits=avail_m,
        equity_weight=0.35,
    )
    assert summary.status == "OPTIMAL"
    assert summary.total_water_allocated <= avail_w + 1.0
    assert summary.total_food_allocated <= avail_f + 1.0
    assert summary.total_medical_allocated <= avail_m + 1.0
    assert len(summary.allocations) == 4
    # Equity floor ensures every region gets > 0% coverage
    for alloc in summary.allocations:
        assert alloc.water_coverage_pct > 0
        assert alloc.food_coverage_pct > 0


def test_chunk_text():
    sample = " ".join(["Humanitarian Sphere minimum water standard is 15 liters per person per day."] * 30)
    chunks = _chunk_text(sample, chunk_size=300, overlap=50)
    assert len(chunks) > 1
    assert all(len(c) <= 300 for c in chunks)


class _DummyRAGEngine:
    def retrieve(self, query: str, k: int = 5):
        return [
            GuidelineChunk(
                source="Sphere-Handbook-2018-EN.pdf",
                page=104,
                score=0.91,
                content="Minimum 15 litres of safe water per person per day for drinking, cooking, and hygiene.",
            )
        ]


def test_langgraph_end_to_end_fallback():
    flood_df = load_india_floods()
    msg_df = load_disaster_messages("val", max_rows=200)
    reports = sample_urgent_reports(msg_df, n=5)

    output = run_end_to_end_pipeline(
        reports=reports,
        flood_df=flood_df,
        rag_engine=_DummyRAGEngine(),  # type: ignore[arg-type]
        available_water_liters=400_000,
        available_food_rations=25_000,
        available_medical_kits=40,
        top_n_regions=4,
        llm_provider="groq",
        api_key="",  # Force deterministic fallback
    )
    assert output.optimization_summary.status == "OPTIMAL"
    assert len(output.region_demands) == 4
    assert len(output.retrieved_guidelines) == 1
    assert "Decision Brief" in output.executive_brief


def test_load_validated_synthetic_datasets():
    from src.data_loader import load_validated_synthetic_datasets

    datasets, summary = load_validated_synthetic_datasets()
    assert len(datasets) == 7
    assert summary.individual_requests_count == 500
    assert summary.regions_count == 20
    assert summary.relationship_validation.is_valid is True
    assert "region_id" in datasets["individual_needs"].columns
    assert datasets["individual_needs"]["region_id"].isna().sum() == 0


def test_synthetic_validation_error_handling():
    import pandas as pd
    from src.data_loader import _validate_and_clean_df

    bad_df = pd.DataFrame({"request_id": ["R1", "R1"], "household_size": [-3, 4]})
    with pytest.raises(ValueError, match="missing required columns"):
        _validate_and_clean_df(
            bad_df,
            required_cols=["request_id", "state"],
            dataset_name="test_df",
        )

    cleaned = _validate_and_clean_df(
        bad_df,
        required_cols=["request_id", "household_size"],
        id_col="request_id",
        numeric_cols=["household_size"],
        non_negative_cols=["household_size"],
        dataset_name="test_df",
    )
    assert len(cleaned) == 1
    assert cleaned["household_size"].iloc[0] == 0.0


def test_revised_5node_pipeline_end_to_end():
    from src.agent_graph import run_revised_pipeline
    from src.data_loader import load_validated_synthetic_datasets

    datasets, _ = load_validated_synthetic_datasets()
    new_reqs = [
        {
            "text": "Need clean drinking water, food rations, and medical help for elderly.",
            "state": "Assam",
            "district": "Dhemaji",
            "village": "Silapathar",
            "household_size": 6,
            "vulnerable_members": 2,
        }
    ]
    out = run_revised_pipeline(
        synthetic_datasets=datasets,
        rag_engine=_DummyRAGEngine(),  # type: ignore[arg-type]
        new_household_requests=new_reqs,
        top_n_regions=5,
        llm_provider="groq",
        api_key="",  # Force deterministic fallback
    )
    assert out.optimization_summary.status == "OPTIMAL"
    assert len(out.prioritized_regions) == 5
    assert len(out.optimization_summary.dispatch_lines) > 0
    assert len(out.allocation_explanations) == 5
    assert "Multi-Organization" in out.executive_brief


def test_pydantic_record_models_against_synthetic_csvs():
    from pydantic import ValidationError
    from src.data_loader import load_validated_synthetic_datasets
    from src.models import (
        BudgetConstraintRecord,
        DistributionCentreRecord,
        IndividualNeedRecord,
        OrganizationResourceRecord,
        RegionalNeedRecord,
        ResourceInventoryRecord,
        TransportLogisticsRecord,
    )

    datasets, _ = load_validated_synthetic_datasets()
    model_map = {
        "individual_needs": IndividualNeedRecord,
        "regional_needs": RegionalNeedRecord,
        "resource_inventory": ResourceInventoryRecord,
        "organization_resources": OrganizationResourceRecord,
        "distribution_centres": DistributionCentreRecord,
        "transport_logistics": TransportLogisticsRecord,
        "budget_constraints": BudgetConstraintRecord,
    }
    for key, model_cls in model_map.items():
        first_row = datasets[key].iloc[0].to_dict()
        obj = model_cls(**first_row)
        assert obj is not None

    with pytest.raises(ValidationError):
        ResourceInventoryRecord(
            inventory_id="INV-BAD",
            centre_id="DC-01",
            org_id="ORG-01",
            state="Assam",
            resource_type="water_liters",
            available_quantity=-10.0,
            unit="liters",
            unit_cost_inr=5.0,
            expiry_days=30,
        )


def test_individual_needs_agent_and_csv_export(tmp_path):
    from src.individual_needs_agent import assess_individual_request, save_validated_requests
    from src.data_loader import load_individual_needs

    # 1. Clear flood-affected household request
    rec1 = assess_individual_request(
        "We are a family of 6 in Assam with 2 elderly members. Floodwater surrounded us; we need clean drinking water, food rations, and medical help.",
        request_id="REQ-TEST-001",
        use_ollama=False,
    )
    assert rec1.state == "Assam"
    assert rec1.household_size == 6
    assert rec1.vulnerable_members == 2
    assert rec1.water == 1 and rec1.food == 1 and rec1.medical_help == 1
    assert rec1.water_liters_needed > 0

    # 2. Incomplete/unclear request: must not invent location
    rec2 = assess_individual_request(
        "Water is rising fast, please send help and shelter.",
        request_id="REQ-TEST-002",
        use_ollama=False,
    )
    assert rec2.state == "Unknown"
    assert rec2.district == "Unknown"
    assert rec2.village == "Unknown"
    assert rec2.household_size == 1

    # 3. Save to CSV and reload with data_loader validator
    out_csv = tmp_path / "validated_requests.csv"
    save_validated_requests([rec1, rec2], out_csv)
    loaded_df = load_individual_needs(out_csv)
    assert len(loaded_df) == 2


def test_regional_aggregation_agent_accuracy_and_dedup(tmp_path):
    import pandas as pd
    from src.config import SYNTH_INDIVIDUAL_NEEDS_CSV
    from src.data_loader import load_individual_needs, load_regional_needs
    from src.regional_aggregation_agent import aggregate_regional_needs, run_regional_aggregation_agent

    ind_df = load_individual_needs(SYNTH_INDIVIDUAL_NEEDS_CSV)
    # Inject duplicate request_id to verify no double counting
    dup_df = pd.concat([ind_df, ind_df.iloc[[0]]], ignore_index=True)
    agg_df = aggregate_regional_needs(dup_df)

    assert int(agg_df["total_requests"].sum()) == len(ind_df)
    assert int(agg_df["total_population"].sum()) == int(ind_df["household_size"].sum())
    assert "request_ids" in agg_df.columns
    assert ind_df["request_id"].iloc[0] in ",".join(agg_df["request_ids"].tolist())

    out_reg = tmp_path / "regional_needs.csv"
    saved_df = run_regional_aggregation_agent(
        individual_csv_path=SYNTH_INDIVIDUAL_NEEDS_CSV,
        regional_csv_path=out_reg,
        save_output=True,
    )
    reloaded = load_regional_needs(out_reg)
    assert len(reloaded) == len(saved_df) == 20


def test_fastapi_endpoints(monkeypatch):
    from fastapi.testclient import TestClient
    import src.api as api_mod
    from src.config import SYNTH_INDIVIDUAL_NEEDS_CSV

    dummy_rag = _DummyRAGEngine()
    dummy_rag.is_index_ready = lambda: True  # type: ignore[attr-defined]
    dummy_rag._index = True  # type: ignore[attr-defined]
    monkeypatch.setattr(api_mod, "get_rag_engine", lambda: dummy_rag)

    client = TestClient(api_mod.app)

    # 1. Health check
    r_health = client.get("/health")
    assert r_health.status_code == 200
    assert r_health.json()["status"] == "ok"

    # 2. Submit text need
    r_text = client.post(
        "/api/v1/needs/text",
        json={"text": "Family of 4 in Bihar needs clean water and food.", "use_ollama": False},
    )
    assert r_text.status_code == 200
    assert r_text.json()["state"] == "Bihar"
    assert r_text.json()["household_size"] == 4

    # 3. Upload household CSV
    with open(SYNTH_INDIVIDUAL_NEEDS_CSV, "rb") as f:
        r_csv = client.post("/api/v1/needs/upload-csv", files={"file": ("individual_needs.csv", f, "text/csv")})
    assert r_csv.status_code == 200
    assert r_csv.json()["requests_count"] == 500
    assert r_csv.json()["regions_count"] == 20

    # 4. Run complete LangGraph workflow
    r_wf = client.post(
        "/api/v1/workflow/run",
        json={"top_n_regions": 4, "equity_weight": 0.35, "llm_provider": "fallback"},
    )
    assert r_wf.status_code == 200
    body = r_wf.json()
    assert body["optimization_summary"]["status"] == "OPTIMAL"
    assert len(body["prioritized_regions"]) == 4
    assert len(body["allocation_explanations"]) == 4


def test_fastapi_audio_endpoint(monkeypatch):
    import io
    from fastapi.testclient import TestClient
    import src.api as api_mod

    monkeypatch.setattr(
        api_mod,
        "transcribe_audio_bytes",
        lambda audio_bytes, suffix=".wav": (
            "Family of 5 in Assam needs clean drinking water and food rations.",
            None,
        ),
    )

    client = TestClient(api_mod.app)
    r_audio = client.post(
        "/api/v1/needs/audio?use_ollama=false",
        files={"file": ("request.wav", io.BytesIO(b"RIFF....WAVEfmt "), "audio/wav")},
    )
    assert r_audio.status_code == 200
    body = r_audio.json()
    assert body["state"] == "Assam"
    assert body["household_size"] == 5
    assert body["water"] == 1 and body["food"] == 1
