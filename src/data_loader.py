"""Data ingestion and preprocessing for humanitarian and flood datasets."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from src.config import (
    DISASTER_TEST_CSV,
    DISASTER_TRAIN_CSV,
    DISASTER_VAL_CSV,
    INDIA_FLOODS_CSV,
    SPHERE_STANDARDS,
    SYNTHETIC_DATASETS_DIR,
)
from src.models import (
    ExtractedNeeds,
    RegionDemand,
    RelationshipValidationSummary,
    SyntheticDataSummary,
)


def _parse_numeric(val: object, default: float = 0.0) -> float:
    """Safely extract the first numeric value from messy CSV strings."""
    if pd.isna(val):
        return default
    if isinstance(val, (int, float, np.number)):
        return float(val) if not np.isnan(val) else default
    text = str(val).replace(",", "").strip()
    match = re.search(r"-?\d+(?:\.\d+)?", text)
    if match:
        try:
            return float(match.group(0))
        except ValueError:
            return default
    return default


def load_india_floods(csv_path: Path = INDIA_FLOODS_CSV) -> pd.DataFrame:
    """Load and clean the India Flood Inventory CSV."""
    df = pd.read_csv(csv_path, low_memory=False)
    df.columns = [c.strip() for c in df.columns]

    df["Start Date"] = pd.to_datetime(df["Start Date"], format="%d-%m-%Y %H:%M", errors="coerce")
    df["End Date"] = pd.to_datetime(df["End Date"], format="%d-%m-%Y %H:%M", errors="coerce")
    df["Year"] = df["Start Date"].dt.year

    for col in ["Duration(Days)", "Human fatality", "Human injured", "Human Displaced", "Latitude", "Longitude"]:
        if col in df.columns:
            df[col] = df[col].apply(lambda x: _parse_numeric(x, default=np.nan))

    df["Duration(Days)"] = df["Duration(Days)"].fillna(3.0).clip(lower=1.0)
    df["Human fatality"] = df["Human fatality"].fillna(0.0).clip(lower=0.0)
    df["Human injured"] = df["Human injured"].fillna(0.0).clip(lower=0.0)
    df["Human Displaced"] = df["Human Displaced"].fillna(0.0).clip(lower=0.0)

    text_defaults = {
        "State": "Unknown",
        "Districts": "",
        "Location": "",
        "Severity": "Moderate",
        "Main Cause": "Floods",
        "Extent of damage": "",
        "Description of Casualties/injured": "",
    }
    for col, default_val in text_defaults.items():
        if col in df.columns:
            df[col] = df[col].astype("string").fillna(default_val).astype(str).str.strip()

    # Estimate affected population when displaced count is missing
    inferred_pop = (
        df["Human Displaced"]
        + df["Human injured"] * 10.0
        + df["Human fatality"] * 50.0
    )
    df["Estimated_Affected_Pop"] = np.where(inferred_pop > 0, inferred_pop, 2500.0).astype(int)
    return df


def load_disaster_messages(
    split: str = "train", max_rows: Optional[int] = None
) -> pd.DataFrame:
    """Load disaster response messages from train, validation, or test CSV."""
    path_map = {
        "train": DISASTER_TRAIN_CSV,
        "val": DISASTER_VAL_CSV,
        "validation": DISASTER_VAL_CSV,
        "test": DISASTER_TEST_CSV,
    }
    csv_path = path_map.get(split.lower(), DISASTER_TRAIN_CSV)
    df = pd.read_csv(csv_path, nrows=max_rows, low_memory=False)
    df["message"] = df["message"].fillna("").astype(str).str.strip()
    return df


def get_disaster_message_stats(df: pd.DataFrame) -> pd.DataFrame:
    """Compute counts of key humanitarian need categories in the message dataset."""
    categories = [
        "request",
        "aid_related",
        "water",
        "food",
        "medical_help",
        "medical_products",
        "shelter",
        "search_and_rescue",
        "electricity",
        "floods",
    ]
    rows = []
    for cat in categories:
        if cat in df.columns:
            count = int(pd.to_numeric(df[cat], errors="coerce").fillna(0).sum())
            rows.append({"Category": cat, "Count": count})
    return pd.DataFrame(rows).sort_values("Count", ascending=False).reset_index(drop=True)


def sample_urgent_reports(
    df: pd.DataFrame, n: int = 8, seed: int = 42
) -> List[str]:
    """Sample realistic aid-request messages mentioning food, water, or medical needs."""
    need_cols = [c for c in ["water", "food", "medical_help", "medical_products", "shelter"] if c in df.columns]
    if not need_cols:
        return df["message"].dropna().head(n).tolist()

    mask = df[need_cols].sum(axis=1) > 0
    if "request" in df.columns:
        mask = mask & (df["request"] == 1)

    subset = df[mask & (df["message"].str.len() > 25)]
    if subset.empty:
        subset = df[df["message"].str.len() > 25]

    sample_n = min(n, len(subset))
    return subset.sample(n=sample_n, random_state=seed)["message"].tolist()


def compute_region_demands(
    flood_df: pd.DataFrame,
    extracted_needs: Optional[ExtractedNeeds] = None,
    top_n_regions: int = 6,
    horizon_days: int = SPHERE_STANDARDS["default_response_horizon_days"],
    states_filter: Optional[List[str]] = None,
) -> List[RegionDemand]:
    """
    Convert flood inventory records + GenAI extracted need weights into prioritized
    RegionDemand objects with Sphere-grounded water, food, and medical demand.
    """
    df = flood_df.copy()
    if states_filter:
        df = df[df["State"].isin(states_filter)]

    if df.empty:
        df = flood_df.copy()

    # Prefer records that have casualty/displacement impact or coordinates
    df["impact_rank"] = (
        df["Human fatality"] * 25.0
        + df["Human injured"] * 5.0
        + df["Human Displaced"] * 0.05
        + df["Duration(Days)"] * 2.0
    )
    df = df.sort_values(["impact_rank", "Year"], ascending=[False, False]).head(top_n_regions)

    water_mult = 1.0 + (extracted_needs.water_need_score * 0.4 if extracted_needs else 0.2)
    food_mult = 1.0 + (extracted_needs.food_need_score * 0.4 if extracted_needs else 0.2)
    med_mult = 1.0 + (extracted_needs.medical_need_score * 0.6 if extracted_needs else 0.3)

    max_impact = max(float(df["impact_rank"].max()), 1.0)
    demands: List[RegionDemand] = []

    for idx, row in df.iterrows():
        pop = int(max(row["Estimated_Affected_Pop"], 500))
        duration = int(max(row["Duration(Days)"], 1))
        eff_days = min(duration, horizon_days)

        # Priority score 0-100 combining normalized impact + duration + medical urgency
        raw_priority = (float(row["impact_rank"]) / max_impact) * 75.0 + min(eff_days * 5.0, 25.0)
        priority_score = round(min(max(raw_priority, 15.0), 100.0), 2)

        water_demand = round(
            pop * SPHERE_STANDARDS["water_liters_per_person_per_day"] * eff_days * water_mult, 1
        )
        food_demand = round(
            pop * SPHERE_STANDARDS["food_rations_per_person_per_day"] * eff_days * food_mult, 1
        )
        medical_demand = round(
            max(1.0, (pop / 1000.0) * SPHERE_STANDARDS["medical_kits_per_1000_people"] * med_mult), 1
        )

        district_label = row["Districts"].split(",")[0].strip() if row["Districts"] else ""
        loc_label = row["Location"].split(",")[0].strip() if row["Location"] else ""
        region_name = district_label or loc_label or row["State"]
        if len(region_name) > 40:
            region_name = region_name[:37] + "..."

        excerpt_parts = [
            f"Cause: {row['Main Cause']}.",
            row["Description of Casualties/injured"],
            row["Extent of damage"],
        ]
        excerpt = " ".join([p for p in excerpt_parts if p]).strip()

        lat = float(row["Latitude"]) if pd.notna(row["Latitude"]) else None
        lon = float(row["Longitude"]) if pd.notna(row["Longitude"]) else None

        demands.append(
            RegionDemand(
                region_id=str(row.get("UEI", f"REG-{idx}")),
                region_name=region_name,
                state=str(row["State"]),
                latitude=lat,
                longitude=lon,
                estimated_affected_pop=pop,
                fatalities=int(row["Human fatality"]),
                injured=int(row["Human injured"]),
                displaced=int(row["Human Displaced"]),
                duration_days=duration,
                severity_label=str(row["Severity"]),
                priority_score=priority_score,
                water_demand_liters=water_demand,
                food_demand_rations=food_demand,
                medical_demand_kits=medical_demand,
                report_excerpt=excerpt[:350],
            )
        )

    return sorted(demands, key=lambda r: r.priority_score, reverse=True)


def _validate_and_clean_df(
    df: pd.DataFrame,
    required_cols: List[str],
    id_col: Optional[str] = None,
    numeric_cols: Optional[List[str]] = None,
    non_negative_cols: Optional[List[str]] = None,
    dataset_name: str = "dataset",
) -> pd.DataFrame:
    """Validate required columns, deduplicate by ID, coerce numerics, and sanitize invalid values."""
    df = df.copy()
    df.columns = [c.strip() for c in df.columns]

    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ValueError(f"{dataset_name} is missing required columns: {missing}")

    if id_col and id_col in df.columns:
        df = df.dropna(subset=[id_col])
        df[id_col] = df[id_col].astype(str).str.strip()
        df = df.drop_duplicates(subset=[id_col], keep="first")

    for col in numeric_cols or []:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)

    for col in non_negative_cols or []:
        if col in df.columns:
            df[col] = df[col].clip(lower=0.0)

    return df.reset_index(drop=True)


def load_individual_needs(csv_path: Path) -> pd.DataFrame:
    """Load and validate individual_needs.csv."""
    df = pd.read_csv(csv_path, low_memory=False)
    df = _validate_and_clean_df(
        df,
        required_cols=[
            "request_id", "state", "district", "village", "household_size",
            "water_liters_needed", "food_kits_needed", "medical_kits_needed",
            "shelter_kits_needed", "urgency_level", "urgency_score", "request_status",
        ],
        id_col="request_id",
        numeric_cols=[
            "latitude", "longitude", "household_size", "vulnerable_members",
            "water_liters_needed", "food_kits_needed", "medical_kits_needed",
            "shelter_kits_needed", "urgency_score",
        ],
        non_negative_cols=[
            "household_size", "vulnerable_members", "water_liters_needed",
            "food_kits_needed", "medical_kits_needed", "shelter_kits_needed",
        ],
        dataset_name="individual_needs.csv",
    )
    df["urgency_score"] = df["urgency_score"].clip(lower=0.0, upper=100.0)
    df["household_size"] = df["household_size"].clip(lower=1).astype(int)
    for col in ["state", "district", "village", "urgency_level", "request_status"]:
        df[col] = df[col].astype("string").fillna("Unknown").astype(str).str.strip()
    return df


def load_regional_needs(csv_path: Path) -> pd.DataFrame:
    """Load and validate regional_needs.csv."""
    df = pd.read_csv(csv_path, low_memory=False)
    df = _validate_and_clean_df(
        df,
        required_cols=[
            "region_id", "state", "district", "village", "total_requests",
            "total_population", "total_water_liters_needed", "total_food_kits_needed",
            "total_medical_kits_needed", "total_shelter_kits_needed", "avg_urgency_score",
        ],
        id_col="region_id",
        numeric_cols=[
            "latitude", "longitude", "total_requests", "total_population",
            "vulnerable_population", "total_water_liters_needed",
            "total_food_kits_needed", "total_medical_kits_needed",
            "total_shelter_kits_needed", "avg_urgency_score", "priority_rank",
        ],
        non_negative_cols=[
            "total_requests", "total_population", "vulnerable_population",
            "total_water_liters_needed", "total_food_kits_needed",
            "total_medical_kits_needed", "total_shelter_kits_needed",
        ],
        dataset_name="regional_needs.csv",
    )
    for col in ["state", "district", "village"]:
        df[col] = df[col].astype("string").fillna("Unknown").astype(str).str.strip()
    return df


def load_distribution_centres(csv_path: Path) -> pd.DataFrame:
    """Load and validate distribution_centres.csv."""
    df = pd.read_csv(csv_path, low_memory=False)
    return _validate_and_clean_df(
        df,
        required_cols=["centre_id", "centre_name", "state", "district", "storage_capacity_tons"],
        id_col="centre_id",
        numeric_cols=["latitude", "longitude", "storage_capacity_tons", "current_utilization_pct"],
        non_negative_cols=["storage_capacity_tons", "current_utilization_pct"],
        dataset_name="distribution_centres.csv",
    )


def load_organization_resources(csv_path: Path) -> pd.DataFrame:
    """Load and validate organization_resources.csv."""
    df = pd.read_csv(csv_path, low_memory=False)
    return _validate_and_clean_df(
        df,
        required_cols=[
            "org_id", "organization_name", "water_liters_available",
            "food_kits_available", "medical_kits_available", "shelter_kits_available",
        ],
        id_col="org_id",
        numeric_cols=[
            "water_liters_available", "food_kits_available",
            "medical_kits_available", "shelter_kits_available",
            "personnel_count", "response_time_hours",
        ],
        non_negative_cols=[
            "water_liters_available", "food_kits_available",
            "medical_kits_available", "shelter_kits_available",
            "personnel_count", "response_time_hours",
        ],
        dataset_name="organization_resources.csv",
    )


def load_resource_inventory(csv_path: Path) -> pd.DataFrame:
    """Load and validate resource_inventory.csv."""
    df = pd.read_csv(csv_path, low_memory=False)
    return _validate_and_clean_df(
        df,
        required_cols=["inventory_id", "centre_id", "org_id", "resource_type", "available_quantity", "unit_cost_inr"],
        id_col="inventory_id",
        numeric_cols=["available_quantity", "unit_cost_inr", "expiry_days"],
        non_negative_cols=["available_quantity", "unit_cost_inr", "expiry_days"],
        dataset_name="resource_inventory.csv",
    )


def load_transport_logistics(csv_path: Path) -> pd.DataFrame:
    """Load and validate transport_logistics.csv."""
    df = pd.read_csv(csv_path, low_memory=False)
    return _validate_and_clean_df(
        df,
        required_cols=["vehicle_id", "centre_id", "vehicle_type", "capacity_kg", "cost_per_km_inr", "availability_status"],
        id_col="vehicle_id",
        numeric_cols=["capacity_kg", "cost_per_km_inr", "max_range_km"],
        non_negative_cols=["capacity_kg", "cost_per_km_inr", "max_range_km"],
        dataset_name="transport_logistics.csv",
    )


def load_budget_constraints(csv_path: Path) -> pd.DataFrame:
    """Load and validate budget_constraints.csv."""
    df = pd.read_csv(csv_path, low_memory=False)
    return _validate_and_clean_df(
        df,
        required_cols=["org_id", "organization_name", "total_budget_inr", "remaining_budget_inr"],
        id_col="org_id",
        numeric_cols=[
            "total_budget_inr", "allocated_budget_inr", "remaining_budget_inr",
            "max_food_spend_inr", "max_water_spend_inr", "max_medical_spend_inr",
            "max_shelter_spend_inr", "max_transport_spend_inr", "emergency_reserve_pct",
        ],
        non_negative_cols=[
            "total_budget_inr", "allocated_budget_inr", "remaining_budget_inr",
            "max_food_spend_inr", "max_water_spend_inr", "max_medical_spend_inr",
            "max_shelter_spend_inr", "max_transport_spend_inr",
        ],
        dataset_name="budget_constraints.csv",
    )


def link_individual_to_regional_needs(
    ind_df: pd.DataFrame, reg_df: pd.DataFrame
) -> Tuple[pd.DataFrame, int, int]:
    """Attach region_id to individual requests and check regional population consistency."""
    region_lookup = reg_df[["region_id", "state", "district", "village"]].drop_duplicates()
    linked = ind_df.merge(region_lookup, on=["state", "district", "village"], how="left")
    unlinked_count = int(linked["region_id"].isna().sum())

    ind_pop = (
        linked.dropna(subset=["region_id"])
        .groupby("region_id")["household_size"]
        .sum()
        .reset_index(name="ind_pop")
    )
    pop_check = reg_df[["region_id", "total_population"]].merge(ind_pop, on="region_id", how="left")
    pop_check["ind_pop"] = pop_check["ind_pop"].fillna(0)
    mismatch_count = int((pop_check["total_population"] != pop_check["ind_pop"]).sum())
    return linked, unlinked_count, mismatch_count


def load_validated_synthetic_datasets(
    synthetic_dir: Path = SYNTHETIC_DATASETS_DIR,
) -> Tuple[Dict[str, pd.DataFrame], SyntheticDataSummary]:
    """
    Load all seven synthetic datasets, validate schemas and foreign-key relationships,
    link individual requests to regional needs, and return structured outputs for agents.
    """
    ind_df = load_individual_needs(synthetic_dir / "individual_needs.csv")
    reg_df = load_regional_needs(synthetic_dir / "regional_needs.csv")
    centres_df = load_distribution_centres(synthetic_dir / "distribution_centres.csv")
    orgs_df = load_organization_resources(synthetic_dir / "organization_resources.csv")
    inv_df = load_resource_inventory(synthetic_dir / "resource_inventory.csv")
    trans_df = load_transport_logistics(synthetic_dir / "transport_logistics.csv")
    budget_df = load_budget_constraints(synthetic_dir / "budget_constraints.csv")

    linked_ind_df, unlinked_count, mismatch_count = link_individual_to_regional_needs(ind_df, reg_df)

    centre_ids = set(centres_df["centre_id"])
    org_ids = set(orgs_df["org_id"])

    orphan_inv_centres = int((~inv_df["centre_id"].isin(centre_ids)).sum())
    orphan_inv_orgs = int((~inv_df["org_id"].isin(org_ids)).sum())
    orphan_trans_centres = int((~trans_df["centre_id"].isin(centre_ids)).sum())
    orphan_budget_orgs = int((~budget_df["org_id"].isin(org_ids)).sum())

    warnings: List[str] = []
    if unlinked_count > 0:
        warnings.append(f"{unlinked_count} individual requests could not be linked to a region_id.")
    if mismatch_count > 0:
        warnings.append(f"{mismatch_count} regions have population totals differing from individual requests.")
    if orphan_inv_centres or orphan_inv_orgs:
        warnings.append("Found orphan centre_id or org_id references in resource_inventory.csv.")
    if orphan_trans_centres:
        warnings.append("Found orphan centre_id references in transport_logistics.csv.")
    if orphan_budget_orgs:
        warnings.append("Found orphan org_id references in budget_constraints.csv.")

    is_valid = (
        unlinked_count == 0
        and mismatch_count == 0
        and orphan_inv_centres == 0
        and orphan_inv_orgs == 0
        and orphan_trans_centres == 0
        and orphan_budget_orgs == 0
    )

    rel_summary = RelationshipValidationSummary(
        is_valid=is_valid,
        orphan_inventory_centres=orphan_inv_centres,
        orphan_inventory_orgs=orphan_inv_orgs,
        orphan_transport_centres=orphan_trans_centres,
        orphan_budget_orgs=orphan_budget_orgs,
        unlinked_individual_requests=unlinked_count,
        population_mismatch_regions=mismatch_count,
        warnings=warnings,
    )

    summary = SyntheticDataSummary(
        individual_requests_count=len(linked_ind_df),
        regions_count=len(reg_df),
        total_affected_population=int(reg_df["total_population"].sum()),
        distribution_centres_count=len(centres_df),
        organizations_count=len(orgs_df),
        inventory_records_count=len(inv_df),
        vehicles_count=len(trans_df),
        total_remaining_budget_inr=round(float(budget_df["remaining_budget_inr"].sum()), 2),
        relationship_validation=rel_summary,
    )

    datasets = {
        "individual_needs": linked_ind_df,
        "regional_needs": reg_df,
        "distribution_centres": centres_df,
        "organization_resources": orgs_df,
        "resource_inventory": inv_df,
        "transport_logistics": trans_df,
        "budget_constraints": budget_df,
    }
    return datasets, summary
