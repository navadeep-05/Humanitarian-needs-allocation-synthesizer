"""Household request intake, regional aggregation, and transparent priority scoring."""

from __future__ import annotations

from typing import Dict, List, Optional

import numpy as np
import pandas as pd

from src.models import PriorityBreakdown, RegionalPrioritizedNeed


def parse_household_text_request(
    text: str,
    state: str = "Assam",
    district: str = "Dhemaji",
    village: str = "Silapathar",
    household_size: int = 4,
    vulnerable_members: int = 1,
    request_id: str = "REQ-NEW-001",
) -> Dict[str, object]:
    """Convert a free-text (or voice-transcribed) household request into a structured record."""
    lower = text.lower()
    water_flag = int(any(w in lower for w in ["water", "drink", "thirst", "clean", "wash"]))
    food_flag = int(any(w in lower for w in ["food", "eat", "hungry", "ration", "grain", "milk"]))
    med_flag = int(any(w in lower for w in ["medic", "doctor", "sick", "injur", "fever", "diarr", "health"]))
    shelter_flag = int(any(w in lower for w in ["tent", "shelter", "roof", "house", "tarp", "homeless"]))

    if water_flag + food_flag + med_flag + shelter_flag == 0:
        water_flag, food_flag = 1, 1

    hh = max(1, int(household_size))
    vuln = max(0, min(hh, int(vulnerable_members)))

    water_liters = round(hh * 15.0 * 3.0 * (1.0 + 0.15 * vuln), 1) if water_flag else 0.0
    food_kits = int(np.ceil(hh * 0.5 * 3.0)) if food_flag else 0
    med_kits = int(1 + (1 if vuln >= 2 else 0)) if med_flag else 0
    shelter_kits = 1 if shelter_flag else 0

    urgency_score = round(
        min(99.0, 35.0 + med_flag * 25.0 + water_flag * 15.0 + vuln * 7.0), 1
    )
    if urgency_score >= 80:
        urgency_level = "Critical"
    elif urgency_score >= 60:
        urgency_level = "High"
    elif urgency_score >= 40:
        urgency_level = "Moderate"
    else:
        urgency_level = "Low"

    return {
        "request_id": request_id,
        "timestamp": pd.Timestamp.now().isoformat(),
        "state": state.strip(),
        "district": district.strip(),
        "village": village.strip(),
        "latitude": np.nan,
        "longitude": np.nan,
        "household_size": hh,
        "vulnerable_members": vuln,
        "water_liters_needed": water_liters,
        "food_kits_needed": food_kits,
        "medical_kits_needed": med_kits,
        "shelter_kits_needed": shelter_kits,
        "urgency_level": urgency_level,
        "urgency_score": urgency_score,
        "request_status": "Pending",
        "message": text.strip(),
        "water": water_flag,
        "food": food_flag,
        "medical_help": med_flag,
        "shelter": shelter_flag,
        "floods": 1,
    }


def aggregate_individual_to_regional(ind_df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate individual household requests into regional_needs by (state, district, village)."""
    grouped = (
        ind_df.groupby(["state", "district", "village"], as_index=False)
        .agg(
            total_requests=("request_id", "count"),
            total_population=("household_size", "sum"),
            vulnerable_population=("vulnerable_members", "sum"),
            total_water_liters_needed=("water_liters_needed", "sum"),
            total_food_kits_needed=("food_kits_needed", "sum"),
            total_medical_kits_needed=("medical_kits_needed", "sum"),
            total_shelter_kits_needed=("shelter_kits_needed", "sum"),
            avg_urgency_score=("urgency_score", "mean"),
            critical_requests_count=("urgency_level", lambda s: int((s == "Critical").sum())),
        )
    )
    grouped["avg_urgency_score"] = grouped["avg_urgency_score"].round(2)
    grouped = grouped.sort_values(
        ["avg_urgency_score", "total_population"], ascending=[False, False]
    ).reset_index(drop=True)
    grouped.insert(0, "region_id", [f"REG-{i:03d}" for i in range(1, len(grouped) + 1)])
    grouped["priority_rank"] = range(1, len(grouped) + 1)
    return grouped


def score_and_prioritize_regions(
    reg_df: pd.DataFrame,
    states_filter: Optional[List[str]] = None,
    top_n_regions: int = 8,
) -> List[RegionalPrioritizedNeed]:
    """
    Compute transparent, auditable priority scores (0-100) for each region:
      - Urgency (45 pts): avg_urgency_score / 100 * 45
      - Vulnerability (25 pts): (vulnerable_population / total_population) * 25
      - Critical Density (20 pts): (critical_requests_count / total_requests) * 20
      - Scale (10 pts): (total_population / max_population) * 10
    """
    df = reg_df.copy()
    if states_filter:
        filtered = df[df["state"].isin(states_filter)]
        if not filtered.empty:
            df = filtered

    max_pop = max(float(df["total_population"].max()), 1.0)
    results: List[RegionalPrioritizedNeed] = []

    for _, row in df.iterrows():
        pop = max(int(row["total_population"]), 1)
        reqs = max(int(row["total_requests"]), 1)
        vuln = int(row["vulnerable_population"])
        crit = int(row["critical_requests_count"])
        avg_urg = float(row["avg_urgency_score"])

        u_comp = round(min(45.0, (avg_urg / 100.0) * 45.0), 2)
        v_comp = round(min(25.0, (vuln / pop) * 25.0), 2)
        c_comp = round(min(20.0, (crit / reqs) * 20.0), 2)
        s_comp = round(min(10.0, (pop / max_pop) * 10.0), 2)
        total = round(min(100.0, u_comp + v_comp + c_comp + s_comp), 2)

        results.append(
            RegionalPrioritizedNeed(
                region_id=str(row["region_id"]),
                state=str(row["state"]),
                district=str(row["district"]),
                village=str(row["village"]),
                total_requests=reqs,
                total_population=pop,
                vulnerable_population=vuln,
                critical_requests_count=crit,
                avg_urgency_score=round(avg_urg, 2),
                water_demand_liters=round(float(row["total_water_liters_needed"]), 1),
                food_demand_kits=round(float(row["total_food_kits_needed"]), 1),
                medical_demand_kits=round(float(row["total_medical_kits_needed"]), 1),
                shelter_demand_kits=round(float(row["total_shelter_kits_needed"]), 1),
                priority_score=total,
                priority_breakdown=PriorityBreakdown(
                    urgency_component=u_comp,
                    vulnerability_component=v_comp,
                    critical_density_component=c_comp,
                    scale_component=s_comp,
                    total_score=total,
                ),
            )
        )

    results.sort(key=lambda r: r.priority_score, reverse=True)
    return results[:top_n_regions]
