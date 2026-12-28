"""Agent 2: Regional Needs Aggregation Agent (Python/Pandas, no LLM)."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import pandas as pd

from src.config import SYNTH_INDIVIDUAL_NEEDS_CSV, SYNTH_REGIONAL_NEEDS_CSV
from src.data_loader import load_individual_needs


def aggregate_regional_needs(
    ind_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Aggregate validated household requests by (state, district, village)
    without duplicate counting, preserving links to original request_ids.
    """
    df = ind_df.copy()
    df = df.dropna(subset=["request_id"]).drop_duplicates(subset=["request_id"], keep="first")

    grouped = (
        df.groupby(["state", "district", "village"], as_index=False)
        .agg(
            latitude=("latitude", "mean"),
            longitude=("longitude", "mean"),
            total_requests=("request_id", "count"),
            total_population=("household_size", "sum"),
            vulnerable_population=("vulnerable_members", "sum"),
            total_water_liters_needed=("water_liters_needed", "sum"),
            total_food_kits_needed=("food_kits_needed", "sum"),
            total_medical_kits_needed=("medical_kits_needed", "sum"),
            total_shelter_kits_needed=("shelter_kits_needed", "sum"),
            avg_urgency_score=("urgency_score", "mean"),
            critical_requests_count=("urgency_level", lambda s: int((s == "Critical").sum())),
            request_ids=("request_id", lambda s: ",".join(sorted(s.astype(str)))),
        )
    )

    grouped["latitude"] = grouped["latitude"].round(4)
    grouped["longitude"] = grouped["longitude"].round(4)
    grouped["avg_urgency_score"] = grouped["avg_urgency_score"].round(2)

    grouped = grouped.sort_values(
        ["avg_urgency_score", "total_population"], ascending=[False, False]
    ).reset_index(drop=True)
    grouped.insert(0, "region_id", [f"REG-{i:03d}" for i in range(1, len(grouped) + 1)])
    grouped["priority_rank"] = range(1, len(grouped) + 1)
    return grouped


def run_regional_aggregation_agent(
    individual_csv_path: Path = SYNTH_INDIVIDUAL_NEEDS_CSV,
    regional_csv_path: Optional[Path] = SYNTH_REGIONAL_NEEDS_CSV,
    save_output: bool = True,
) -> pd.DataFrame:
    """
    Read validated household requests from individual_needs.csv, aggregate by
    village and district, and optionally update regional_needs.csv.
    """
    ind_df = load_individual_needs(individual_csv_path)
    reg_df = aggregate_regional_needs(ind_df)

    if save_output and regional_csv_path is not None:
        regional_csv_path = Path(regional_csv_path)
        regional_csv_path.parent.mkdir(parents=True, exist_ok=True)
        reg_df.to_csv(regional_csv_path, index=False)

    return reg_df
