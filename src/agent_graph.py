"""LangChain + LangGraph agentic workflow for Humanitarian Needs Assessment & Aid Allocation."""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, TypedDict

import pandas as pd
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph

from src.config import (
    DEFAULT_GEMINI_MODEL,
    DEFAULT_GROQ_MODEL,
    DEFAULT_LLM_PROVIDER,
    SPHERE_STANDARDS,
    TOP_K_RAG,
)
from src.data_loader import compute_region_demands
from src.intake import (
    aggregate_individual_to_regional,
    parse_household_text_request,
    score_and_prioritize_regions,
)
from src.models import (
    EvidenceSynthesisOutput,
    ExtractedNeeds,
    GuidelineChunk,
    MultiOrgOptimizationSummary,
    OptimizationSummary,
    RegionDemand,
    RegionalPrioritizedNeed,
    RevisedPipelineOutput,
)
from src.optimizer import optimize_aid_allocation, optimize_multi_org_allocation
from src.rag_engine import HumanitarianRAGEngine


class AidGraphState(TypedDict, total=False):
    """Shared state passed across LangGraph nodes."""

    reports: List[str]
    flood_df: Any  # pd.DataFrame
    states_filter: Optional[List[str]]
    top_n_regions: int
    horizon_days: int
    available_water_liters: float
    available_food_rations: float
    available_medical_kits: float
    equity_weight: float
    llm_provider: str
    api_key: Optional[str]
    rag_engine: Any  # HumanitarianRAGEngine

    # Outputs populated by nodes
    extracted_needs: ExtractedNeeds
    retrieved_guidelines: List[GuidelineChunk]
    region_demands: List[RegionDemand]
    optimization_summary: OptimizationSummary
    executive_brief: str
    evidence_citations: List[str]
    used_llm_provider: str
    warnings: List[str]


def _get_llm(provider: str, api_key: Optional[str] = None):
    """Instantiate a Groq or Gemini chat model if an API key is available."""
    prov = (provider or DEFAULT_LLM_PROVIDER).lower().strip()
    if prov == "groq":
        key = api_key or os.getenv("GROQ_API_KEY", "").strip()
        if not key:
            return None, "fallback"
        from langchain_groq import ChatGroq

        return ChatGroq(model=DEFAULT_GROQ_MODEL, api_key=key, temperature=0.1), "groq"

    if prov == "gemini":
        key = api_key or os.getenv("GEMINI_API_KEY", "").strip() or os.getenv("GOOGLE_API_KEY", "").strip()
        if not key:
            return None, "fallback"
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=DEFAULT_GEMINI_MODEL, google_api_key=key, temperature=0.1
        ), "gemini"

    return None, "fallback"


def _heuristic_needs_extraction(reports: List[str]) -> ExtractedNeeds:
    """Deterministic fallback when no LLM API key is provided."""
    combined = " ".join(reports).lower()
    food_hits = sum(combined.count(w) for w in ["food", "eat", "hungry", "starv", "ration", "grain"])
    water_hits = sum(combined.count(w) for w in ["water", "thirst", "drink", "clean", "wash", "sanitation"])
    med_hits = sum(combined.count(w) for w in ["medic", "hospital", "injur", "sick", "doctor", "health", "wound"])
    shelter_hits = sum(combined.count(w) for w in ["tent", "shelter", "homeless", "house", "roof"])

    food_score = round(min(1.0, 0.35 + food_hits * 0.12), 2)
    water_score = round(min(1.0, 0.40 + water_hits * 0.12), 2)
    med_score = round(min(1.0, 0.35 + med_hits * 0.12), 2)
    shelter_score = round(min(1.0, 0.30 + shelter_hits * 0.12), 2)

    avg = (food_score + water_score + med_score) / 3.0
    if avg >= 0.75:
        urgency = "Critical"
    elif avg >= 0.55:
        urgency = "High"
    else:
        urgency = "Moderate"

    hazards = ["Flooding & inundation"]
    if water_hits > 0:
        hazards.append("Water contamination / WASH disruption")
    if med_hits > 0:
        hazards.append("Acute medical & trauma demand")
    if food_hits > 0:
        hazards.append("Food insecurity & supply chain disruption")

    return ExtractedNeeds(
        food_need_score=food_score,
        water_need_score=water_score,
        medical_need_score=med_score,
        shelter_need_score=shelter_score,
        urgency_level=urgency,
        key_hazards=hazards,
        summary=(
            f"Analyzed {len(reports)} field reports. Primary humanitarian pressures involve "
            f"safe drinking water (score {water_score}), emergency food rations (score {food_score}), "
            f"and medical supplies (score {med_score}) under {urgency.lower()} urgency."
        ),
    )


def extract_needs_node(state: AidGraphState) -> Dict[str, Any]:
    """Node 1: Analyze unstructured disaster reports to quantify sector needs."""
    reports = state.get("reports", [])
    warnings = list(state.get("warnings", []))
    llm, active_provider = _get_llm(state.get("llm_provider", "groq"), state.get("api_key"))

    if llm is None or not reports:
        if not reports:
            warnings.append("No field reports provided; using baseline flood scenario.")
        else:
            warnings.append("No LLM API key detected; used deterministic keyword-based needs extraction.")
        return {
            "extracted_needs": _heuristic_needs_extraction(reports),
            "used_llm_provider": "fallback",
            "warnings": warnings,
        }

    joined_reports = "\n".join(f"- {r}" for r in reports[:25])
    system_prompt = (
        "You are a senior humanitarian needs assessment analyst. "
        "Analyze the disaster field reports and output structured need scores (0.0 to 1.0) "
        "for food, water, medical supplies, and shelter, along with urgency level and key hazards."
    )
    try:
        structured_llm = llm.with_structured_output(ExtractedNeeds)
        result = structured_llm.invoke(
            [
                SystemMessage(content=system_prompt),
                HumanMessage(content=f"Field Reports:\n{joined_reports}"),
            ]
        )
        return {
            "extracted_needs": result,
            "used_llm_provider": active_provider,
            "warnings": warnings,
        }
    except Exception as exc:
        warnings.append(f"LLM needs extraction failed ({exc}); reverted to deterministic fallback.")
        return {
            "extracted_needs": _heuristic_needs_extraction(reports),
            "used_llm_provider": "fallback",
            "warnings": warnings,
        }


def retrieve_guidelines_node(state: AidGraphState) -> Dict[str, Any]:
    """Node 2: Retrieve relevant Sphere Handbook and NDMA flood guidelines via FAISS."""
    rag: HumanitarianRAGEngine = state["rag_engine"]
    needs = state["extracted_needs"]
    hazards_str = ", ".join(needs.key_hazards) if needs.key_hazards else "flood emergency relief"

    query = (
        f"Minimum humanitarian standards for emergency water supply liters per person, "
        f"food rations kcal, and medical kits during floods. Hazards: {hazards_str}. "
        f"Summary: {needs.summary}"
    )
    chunks = rag.retrieve(query=query, k=TOP_K_RAG)
    citations = [f"[{c.source}, p.{c.page}]" for c in chunks]
    return {
        "retrieved_guidelines": chunks,
        "evidence_citations": citations,
    }


def prioritize_and_optimize_node(state: AidGraphState) -> Dict[str, Any]:
    """Node 3: Prioritize affected regions and run Google OR-Tools allocation LP."""
    flood_df: pd.DataFrame = state["flood_df"]
    needs = state["extracted_needs"]

    region_demands = compute_region_demands(
        flood_df=flood_df,
        extracted_needs=needs,
        top_n_regions=state.get("top_n_regions", 6),
        horizon_days=state.get("horizon_days", SPHERE_STANDARDS["default_response_horizon_days"]),
        states_filter=state.get("states_filter"),
    )

    opt_summary = optimize_aid_allocation(
        regions=region_demands,
        available_water_liters=state.get("available_water_liters", 500_000.0),
        available_food_rations=state.get("available_food_rations", 35_000.0),
        available_medical_kits=state.get("available_medical_kits", 50.0),
        equity_weight=state.get("equity_weight", 0.35),
    )

    return {
        "region_demands": region_demands,
        "optimization_summary": opt_summary,
    }


def synthesize_evidence_node(state: AidGraphState) -> Dict[str, Any]:
    """Node 4: Synthesize an evidence-backed executive decision brief."""
    needs = state["extracted_needs"]
    guidelines = state.get("retrieved_guidelines", [])
    opt = state["optimization_summary"]
    warnings = list(state.get("warnings", []))

    top_regions_text = "\n".join(
        f"- {a.region_name} ({a.state}) | Priority {a.priority_score}/100 | "
        f"Water {a.water_allocated_liters:,.0f}/{a.water_demand_liters:,.0f} L ({a.water_coverage_pct}%), "
        f"Food {a.food_allocated_rations:,.0f}/{a.food_demand_rations:,.0f} ({a.food_coverage_pct}%), "
        f"Medical {a.medical_allocated_kits:,.1f}/{a.medical_demand_kits:,.1f} kits ({a.medical_coverage_pct}%)"
        for a in opt.allocations
    )
    guidelines_text = "\n".join(
        f"[{g.source}, p.{g.page}] (score {g.score}): {g.content[:320]}..."
        for g in guidelines
    )

    llm, active_provider = _get_llm(state.get("llm_provider", "groq"), state.get("api_key"))
    if llm is not None:
        prompt = (
            "You are a Senior Humanitarian Operations Coordinator. Write a concise, actionable "
            "Executive Decision Brief (max 250 words) in markdown.\n"
            "Include:\n"
            "1. Situation & Urgency Assessment\n"
            "2. Sphere/NDMA Guideline Alignment (cite exact sources like [Sphere-Handbook-2018-EN.pdf, p.X])\n"
            "3. Optimal Allocation & Bottleneck Recommendations\n\n"
            f"Extracted Needs: {needs.model_dump_json()}\n\n"
            f"Retrieved Guidelines:\n{guidelines_text}\n\n"
            f"OR-Tools Optimization ({opt.status}, Mean Coverage {opt.mean_coverage_pct}%):\n{top_regions_text}"
        )
        try:
            response = llm.invoke(
                [
                    SystemMessage(content="Cite only the provided guidelines and optimization numbers."),
                    HumanMessage(content=prompt),
                ]
            )
            return {
                "executive_brief": str(response.content),
                "used_llm_provider": active_provider,
                "warnings": warnings,
            }
        except Exception as exc:
            warnings.append(f"LLM brief synthesis failed ({exc}); generated structured template brief.")

    # Deterministic evidence brief fallback
    cite_str = ", ".join(state.get("evidence_citations", [])[:3]) or "Sphere Handbook 2018"
    top_reg = opt.allocations[0] if opt.allocations else None
    top_line = (
        f"**{top_reg.region_name} ({top_reg.state})** holds the highest priority ({top_reg.priority_score}/100) "
        f"with {top_reg.overall_coverage_pct}% overall demand satisfaction."
        if top_reg
        else "No regions evaluated."
    )
    brief = (
        f"### Humanitarian Needs & Allocation Decision Brief\n"
        f"- **Urgency Level:** {needs.urgency_level} | **Water:** {needs.water_need_score:.2f} | "
        f"**Food:** {needs.food_need_score:.2f} | **Medical:** {needs.medical_need_score:.2f}\n"
        f"- **Situation Summary:** {needs.summary}\n"
        f"- **Guideline Grounding:** Aligned with {cite_str} (15 L/person/day water, 1 ration/person/day, IEHK medical kits).\n"
        f"- **OR-Tools Optimization ({opt.status}):** Mean regional coverage is **{opt.mean_coverage_pct}%**. {top_line}\n"
        f"- **Resource Utilization:** Water {opt.total_water_allocated:,.0f}/{opt.total_water_available:,.0f} L | "
        f"Food {opt.total_food_allocated:,.0f}/{opt.total_food_available:,.0f} rations | "
        f"Medical {opt.total_medical_allocated:,.1f}/{opt.total_medical_available:,.1f} kits."
    )
    return {
        "executive_brief": brief,
        "warnings": warnings,
    }


def build_aid_workflow():
    """Compile the LangGraph StateGraph for the end-to-end pipeline."""
    graph = StateGraph(AidGraphState)
    graph.add_node("extract_needs", extract_needs_node)
    graph.add_node("retrieve_guidelines", retrieve_guidelines_node)
    graph.add_node("prioritize_and_optimize", prioritize_and_optimize_node)
    graph.add_node("synthesize_evidence", synthesize_evidence_node)

    graph.add_edge(START, "extract_needs")
    graph.add_edge("extract_needs", "retrieve_guidelines")
    graph.add_edge("retrieve_guidelines", "prioritize_and_optimize")
    graph.add_edge("prioritize_and_optimize", "synthesize_evidence")
    graph.add_edge("synthesize_evidence", END)

    return graph.compile()


def run_end_to_end_pipeline(
    reports: List[str],
    flood_df: pd.DataFrame,
    rag_engine: HumanitarianRAGEngine,
    available_water_liters: float = 500_000.0,
    available_food_rations: float = 35_000.0,
    available_medical_kits: float = 50.0,
    top_n_regions: int = 6,
    horizon_days: int = 3,
    states_filter: Optional[List[str]] = None,
    equity_weight: float = 0.35,
    llm_provider: str = "groq",
    api_key: Optional[str] = None,
) -> EvidenceSynthesisOutput:
    """Execute the compiled LangGraph workflow and return a validated EvidenceSynthesisOutput."""
    app = build_aid_workflow()
    final_state = app.invoke(
        {
            "reports": reports,
            "flood_df": flood_df,
            "rag_engine": rag_engine,
            "available_water_liters": available_water_liters,
            "available_food_rations": available_food_rations,
            "available_medical_kits": available_medical_kits,
            "top_n_regions": top_n_regions,
            "horizon_days": horizon_days,
            "states_filter": states_filter,
            "equity_weight": equity_weight,
            "llm_provider": llm_provider,
            "api_key": api_key,
            "warnings": [],
        }
    )

    def _to_dict(obj: Any) -> Any:
        return obj.model_dump() if hasattr(obj, "model_dump") else obj

    return EvidenceSynthesisOutput(
        extracted_needs=_to_dict(final_state["extracted_needs"]),
        retrieved_guidelines=[_to_dict(g) for g in final_state["retrieved_guidelines"]],
        region_demands=[_to_dict(r) for r in final_state["region_demands"]],
        optimization_summary=_to_dict(final_state["optimization_summary"]),
        executive_brief=final_state["executive_brief"],
        evidence_citations=final_state.get("evidence_citations", []),
        used_llm_provider=final_state.get("used_llm_provider", "fallback"),
        warnings=final_state.get("warnings", []),
    )


class RevisedAidGraphState(TypedDict, total=False):
    """Shared state for the revised 5-node humanitarian allocation workflow."""

    new_household_requests: List[Dict[str, object]]
    synthetic_datasets: Dict[str, pd.DataFrame]
    states_filter: Optional[List[str]]
    top_n_regions: int
    equity_weight: float
    llm_provider: str
    api_key: Optional[str]
    rag_engine: Any

    # Intermediate & output fields
    merged_individual_df: pd.DataFrame
    aggregated_regional_df: pd.DataFrame
    extracted_needs: ExtractedNeeds
    retrieved_guidelines: List[GuidelineChunk]
    evidence_citations: List[str]
    prioritized_regions: List[RegionalPrioritizedNeed]
    optimization_summary: MultiOrgOptimizationSummary
    executive_brief: str
    allocation_explanations: List[str]
    used_llm_provider: str
    warnings: List[str]


def intake_and_aggregate_node(state: RevisedAidGraphState) -> Dict[str, Any]:
    """Node 1: Merge new household text/voice requests and aggregate regional needs."""
    datasets = state["synthetic_datasets"]
    ind_df = datasets["individual_needs"].copy()
    new_reqs = state.get("new_household_requests", [])

    if new_reqs:
        new_rows = []
        for idx, req in enumerate(new_reqs, start=1):
            parsed = parse_household_text_request(
                text=str(req.get("text", "")),
                state=str(req.get("state", "Assam")),
                district=str(req.get("district", "Dhemaji")),
                village=str(req.get("village", "Silapathar")),
                household_size=int(req.get("household_size", 4)),
                vulnerable_members=int(req.get("vulnerable_members", 1)),
                request_id=f"REQ-NEW-{idx:03d}",
            )
            new_rows.append(parsed)
        ind_df = pd.concat([ind_df, pd.DataFrame(new_rows)], ignore_index=True)

    reg_df = aggregate_individual_to_regional(ind_df)
    sample_reports = ind_df["message"].dropna().head(15).tolist()

    # Reuse existing needs extraction logic
    needs_out = extract_needs_node(
        {
            "reports": sample_reports,
            "llm_provider": state.get("llm_provider", "groq"),
            "api_key": state.get("api_key"),
            "warnings": list(state.get("warnings", [])),
        }
    )
    return {
        "merged_individual_df": ind_df,
        "aggregated_regional_df": reg_df,
        "extracted_needs": needs_out["extracted_needs"],
        "used_llm_provider": needs_out["used_llm_provider"],
        "warnings": needs_out["warnings"],
    }


def rag_assessment_node(state: RevisedAidGraphState) -> Dict[str, Any]:
    """Node 2: Retrieve Sphere & NDMA guidelines for evidence-based needs assessment."""
    return retrieve_guidelines_node(
        {
            "rag_engine": state["rag_engine"],
            "extracted_needs": state["extracted_needs"],
        }
    )


def prioritize_regions_node(state: RevisedAidGraphState) -> Dict[str, Any]:
    """Node 3: Compute transparent, itemized regional priority scores."""
    reg_df = state["aggregated_regional_df"]
    prioritized = score_and_prioritize_regions(
        reg_df=reg_df,
        states_filter=state.get("states_filter"),
        top_n_regions=state.get("top_n_regions", 8),
    )
    return {"prioritized_regions": prioritized}


def multi_org_optimize_node(state: RevisedAidGraphState) -> Dict[str, Any]:
    """Node 4: Solve multi-organization constrained allocation using Google OR-Tools."""
    datasets = state["synthetic_datasets"]
    opt_summary = optimize_multi_org_allocation(
        regions=state["prioritized_regions"],
        inventory_df=datasets["resource_inventory"],
        orgs_df=datasets["organization_resources"],
        budget_df=datasets["budget_constraints"],
        equity_weight=state.get("equity_weight", 0.35),
    )
    return {"optimization_summary": opt_summary}


def explain_and_report_node(state: RevisedAidGraphState) -> Dict[str, Any]:
    """Node 5: Generate AI/template allocation explanations and executive decision brief."""
    needs = state["extracted_needs"]
    regions = state["prioritized_regions"]
    opt = state["optimization_summary"]
    guidelines = state.get("retrieved_guidelines", [])
    warnings = list(state.get("warnings", []))

    explanations: List[str] = []
    for alloc in opt.regional_allocations:
        reg_obj = next((r for r in regions if r.region_id == alloc.region_id), None)
        bd = reg_obj.priority_breakdown if reg_obj else None
        bd_str = (
            f"(Urgency {bd.urgency_component}/45, Vulnerability {bd.vulnerability_component}/25, "
            f"Criticality {bd.critical_density_component}/20, Scale {bd.scale_component}/10)"
            if bd
            else ""
        )
        orgs_serving = sorted(
            {d.organization_name for d in opt.dispatch_lines if d.region_id == alloc.region_id}
        )
        org_str = ", ".join(orgs_serving) if orgs_serving else "No dispatch assigned"
        explanations.append(
            f"**{alloc.region_id} — {alloc.region_label}** | Priority **{alloc.priority_score}/100** {bd_str} | "
            f"Overall Coverage **{alloc.overall_coverage_pct}%** | Fulfilled by: {org_str}."
        )

    cite_str = ", ".join(state.get("evidence_citations", [])[:3]) or "Sphere Handbook 2018"
    brief = (
        f"### Multi-Organization Humanitarian Allocation Brief\n"
        f"- **Urgency:** {needs.urgency_level} | **Water:** {needs.water_need_score:.2f} | "
        f"**Food:** {needs.food_need_score:.2f} | **Medical:** {needs.medical_need_score:.2f}\n"
        f"- **Evidence Grounding:** {cite_str}\n"
        f"- **OR-Tools Status:** {opt.status} | **Mean Regional Coverage:** {opt.mean_coverage_pct}% | "
        f"**Estimated Dispatch Cost:** INR {opt.total_estimated_cost_inr:,.2f}\n"
        f"- **Top Priority Region:** {explanations[0] if explanations else 'N/A'}"
    )
    return {
        "executive_brief": brief,
        "allocation_explanations": explanations,
        "warnings": warnings,
    }


def build_revised_aid_workflow():
    """Compile the 5-node LangGraph StateGraph."""
    graph = StateGraph(RevisedAidGraphState)
    graph.add_node("intake_and_aggregate", intake_and_aggregate_node)
    graph.add_node("rag_assessment", rag_assessment_node)
    graph.add_node("prioritize_regions", prioritize_regions_node)
    graph.add_node("multi_org_optimize", multi_org_optimize_node)
    graph.add_node("explain_and_report", explain_and_report_node)

    graph.add_edge(START, "intake_and_aggregate")
    graph.add_edge("intake_and_aggregate", "rag_assessment")
    graph.add_edge("rag_assessment", "prioritize_regions")
    graph.add_edge("prioritize_regions", "multi_org_optimize")
    graph.add_edge("multi_org_optimize", "explain_and_report")
    graph.add_edge("explain_and_report", END)
    return graph.compile()


def run_revised_pipeline(
    synthetic_datasets: Dict[str, pd.DataFrame],
    rag_engine: HumanitarianRAGEngine,
    new_household_requests: Optional[List[Dict[str, object]]] = None,
    states_filter: Optional[List[str]] = None,
    top_n_regions: int = 8,
    equity_weight: float = 0.35,
    llm_provider: str = "groq",
    api_key: Optional[str] = None,
) -> RevisedPipelineOutput:
    """Execute the revised 5-node workflow and return a validated RevisedPipelineOutput."""
    app = build_revised_aid_workflow()
    final_state = app.invoke(
        {
            "synthetic_datasets": synthetic_datasets,
            "rag_engine": rag_engine,
            "new_household_requests": new_household_requests or [],
            "states_filter": states_filter,
            "top_n_regions": top_n_regions,
            "equity_weight": equity_weight,
            "llm_provider": llm_provider,
            "api_key": api_key,
            "warnings": [],
        }
    )

    def _to_dict(obj: Any) -> Any:
        return obj.model_dump() if hasattr(obj, "model_dump") else obj

    return RevisedPipelineOutput(
        extracted_needs=_to_dict(final_state["extracted_needs"]),
        retrieved_guidelines=[_to_dict(g) for g in final_state["retrieved_guidelines"]],
        prioritized_regions=[_to_dict(r) for r in final_state["prioritized_regions"]],
        optimization_summary=_to_dict(final_state["optimization_summary"]),
        executive_brief=final_state["executive_brief"],
        allocation_explanations=final_state.get("allocation_explanations", []),
        evidence_citations=final_state.get("evidence_citations", []),
        used_llm_provider=final_state.get("used_llm_provider", "fallback"),
        warnings=final_state.get("warnings", []),
    )
