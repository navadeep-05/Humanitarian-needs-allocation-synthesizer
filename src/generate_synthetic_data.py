"""Phase 1: Synthetic Dataset Generator for Humanitarian Needs & Aid Allocation."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SYNTHETIC_DIR = PROJECT_ROOT / "Synthetic datasets"

# Realistic flood-prone Indian states, districts, villages, and coordinates
LOCATIONS: List[Dict[str, object]] = [
    {"state": "Assam", "district": "Dhemaji", "village": "Silapathar", "lat": 27.61, "lon": 94.72},
    {"state": "Assam", "district": "Dhemaji", "village": "Jonai", "lat": 27.77, "lon": 95.16},
    {"state": "Assam", "district": "Barpeta", "village": "Sarthebari", "lat": 26.37, "lon": 91.21},
    {"state": "Assam", "district": "Barpeta", "village": "Howly", "lat": 26.43, "lon": 90.97},
    {"state": "Bihar", "district": "Darbhanga", "village": "Benipur", "lat": 26.07, "lon": 86.14},
    {"state": "Bihar", "district": "Darbhanga", "village": "Biraul", "lat": 25.92, "lon": 86.19},
    {"state": "Bihar", "district": "Supaul", "village": "Nirmali", "lat": 26.31, "lon": 86.58},
    {"state": "Bihar", "district": "Supaul", "village": "Triveniganj", "lat": 26.13, "lon": 86.88},
    {"state": "Kerala", "district": "Wayanad", "village": "Meppadi", "lat": 11.55, "lon": 76.13},
    {"state": "Kerala", "district": "Wayanad", "village": "Vythiri", "lat": 11.55, "lon": 76.02},
    {"state": "Kerala", "district": "Alappuzha", "village": "Kuttanad", "lat": 9.42, "lon": 76.45},
    {"state": "Kerala", "district": "Alappuzha", "village": "Chengannur", "lat": 9.32, "lon": 76.61},
    {"state": "Odisha", "district": "Puri", "village": "Gop", "lat": 19.99, "lon": 86.01},
    {"state": "Odisha", "district": "Puri", "village": "Kakatpur", "lat": 20.00, "lon": 86.19},
    {"state": "Odisha", "district": "Kendrapara", "village": "Rajnagar", "lat": 20.56, "lon": 86.68},
    {"state": "Uttar Pradesh", "district": "Bahraich", "village": "Nanpara", "lat": 27.86, "lon": 81.50},
    {"state": "Uttar Pradesh", "district": "Gorakhpur", "village": "Campierganj", "lat": 26.95, "lon": 83.27},
    {"state": "West Bengal", "district": "Jalpaiguri", "village": "Malbazar", "lat": 26.86, "lon": 88.74},
    {"state": "Maharashtra", "district": "Kolhapur", "village": "Shirol", "lat": 16.73, "lon": 74.60},
    {"state": "Uttarakhand", "district": "Chamoli", "village": "Joshimath", "lat": 30.55, "lon": 79.56},
]

ORGS: List[Dict[str, object]] = [
    {"org_id": "ORG-01", "organization_name": "NDRF Rapid Relief", "org_type": "Government Agency", "states": "Assam, Bihar, Uttar Pradesh, Uttarakhand"},
    {"org_id": "ORG-02", "organization_name": "Indian Red Cross Society", "org_type": "National NGO", "states": "Assam, Bihar, Odisha, West Bengal"},
    {"org_id": "ORG-03", "organization_name": "SEEDS India", "org_type": "National NGO", "states": "Kerala, Maharashtra, Odisha, Uttarakhand"},
    {"org_id": "ORG-04", "organization_name": "Goonj Disaster Response", "org_type": "National NGO", "states": "Bihar, Uttar Pradesh, West Bengal, Assam"},
    {"org_id": "ORG-05", "organization_name": "Doctors Without Borders (MSF)", "org_type": "International NGO", "states": "Assam, Bihar, Kerala, Maharashtra"},
    {"org_id": "ORG-06", "organization_name": "Oxfam WASH Humanitarian", "org_type": "International NGO", "states": "Odisha, West Bengal, Kerala, Bihar"},
]


def generate_individual_needs(rng: np.random.Generator, n_requests: int = 500) -> pd.DataFrame:
    """Generate household/individual flood relief requests compatible with disaster_response_*.csv."""
    rows = []
    base_time = pd.Timestamp("2026-08-10 06:00:00")
    statuses = ["Pending", "Verified", "Partially Fulfilled", "Dispatched"]
    status_probs = [0.45, 0.30, 0.15, 0.10]

    for i in range(1, n_requests + 1):
        loc = LOCATIONS[int(rng.integers(0, len(LOCATIONS)))]
        hh_size = int(rng.integers(2, 9))
        vulnerable = int(rng.integers(0, min(4, hh_size) + 1))

        water_flag = int(rng.random() < 0.82)
        food_flag = int(rng.random() < 0.78)
        med_flag = int(rng.random() < 0.48)
        shelter_flag = int(rng.random() < 0.55)
        if water_flag + food_flag + med_flag + shelter_flag == 0:
            water_flag = 1

        # 3-day Sphere-aligned household demand
        water_liters = round(hh_size * 15.0 * 3.0 * (1.0 + 0.15 * vulnerable), 1) if water_flag else 0.0
        food_kits = int(np.ceil(hh_size * 0.5 * 3.0)) if food_flag else 0
        med_kits = int(1 + (1 if vulnerable >= 2 else 0)) if med_flag else 0
        shelter_kits = 1 if shelter_flag else 0

        urgency_score = round(
            float(
                np.clip(
                    30.0
                    + med_flag * 25.0
                    + water_flag * 15.0
                    + vulnerable * 6.5
                    + rng.normal(0, 8.0),
                    15.0,
                    99.5,
                )
            ),
            1,
        )
        if urgency_score >= 80:
            urgency_level = "Critical"
        elif urgency_score >= 60:
            urgency_level = "High"
        elif urgency_score >= 40:
            urgency_level = "Moderate"
        else:
            urgency_level = "Low"

        needs_list = []
        if water_flag:
            needs_list.append("clean drinking water")
        if food_flag:
            needs_list.append("food rations")
        if med_flag:
            needs_list.append("medical supplies")
        if shelter_flag:
            needs_list.append("emergency shelter tarps")
        msg = (
            f"Floodwaters stranded our household of {hh_size} in {loc['village']}, "
            f"{loc['district']} ({loc['state']}). Urgent need for {', '.join(needs_list)}."
        )

        rows.append(
            {
                "request_id": f"REQ-{i:04d}",
                "timestamp": (base_time + pd.Timedelta(minutes=int(rng.integers(0, 7200)))).isoformat(),
                "state": loc["state"],
                "district": loc["district"],
                "village": loc["village"],
                "latitude": round(float(loc["lat"]) + float(rng.normal(0, 0.015)), 4),
                "longitude": round(float(loc["lon"]) + float(rng.normal(0, 0.015)), 4),
                "household_size": hh_size,
                "vulnerable_members": vulnerable,
                "water_liters_needed": water_liters,
                "food_kits_needed": food_kits,
                "medical_kits_needed": med_kits,
                "shelter_kits_needed": shelter_kits,
                "urgency_level": urgency_level,
                "urgency_score": urgency_score,
                "request_status": str(rng.choice(statuses, p=status_probs)),
                "message": msg,
                "water": water_flag,
                "food": food_flag,
                "medical_help": med_flag,
                "shelter": shelter_flag,
                "floods": 1,
            }
        )
    return pd.DataFrame(rows)


def generate_regional_needs(ind_df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate regional_needs.csv consistently from individual_needs.csv."""
    grouped = (
        ind_df.groupby(["state", "district", "village"], as_index=False)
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


def generate_distribution_centres(rng: np.random.Generator) -> pd.DataFrame:
    """Generate simulated warehouses and relief centres."""
    centres = [
        ("DC-01", "Guwahati Central Relief Hub", "State Warehouse", "Assam", "Kamrup", 26.14, 91.73),
        ("DC-02", "Dibrugarh Forward Staging Base", "Forward Staging Base", "Assam", "Dibrugarh", 27.47, 94.91),
        ("DC-03", "Patna State Disaster Warehouse", "State Warehouse", "Bihar", "Patna", 25.59, 85.13),
        ("DC-04", "Darbhanga District Relief Hub", "District Relief Hub", "Bihar", "Darbhanga", 26.15, 85.89),
        ("DC-05", "Kochi Coastal Logistics Base", "State Warehouse", "Kerala", "Ernakulam", 9.93, 76.26),
        ("DC-06", "Kozhikode Hill Relief Hub", "District Relief Hub", "Kerala", "Kozhikode", 11.25, 75.78),
        ("DC-07", "Bhubaneswar Cyclone & Flood Hub", "State Warehouse", "Odisha", "Khordha", 20.29, 85.82),
        ("DC-08", "Gorakhpur Purvanchal Staging Base", "District Relief Hub", "Uttar Pradesh", "Gorakhpur", 26.76, 83.37),
        ("DC-09", "Siliguri North Bengal Hub", "District Relief Hub", "West Bengal", "Darjeeling", 26.72, 88.39),
        ("DC-10", "Kolhapur Western Relief Base", "District Relief Hub", "Maharashtra", "Kolhapur", 16.70, 74.24),
    ]
    rows = []
    for cid, name, ctype, state, dist, lat, lon in centres:
        rows.append(
            {
                "centre_id": cid,
                "centre_name": name,
                "centre_type": ctype,
                "state": state,
                "district": dist,
                "latitude": lat,
                "longitude": lon,
                "storage_capacity_tons": int(rng.integers(150, 900)),
                "current_utilization_pct": round(float(rng.uniform(35.0, 82.0)), 1),
                "cold_chain_available": bool(rng.random() < 0.7),
                "operational_status": "Operational" if rng.random() < 0.85 else "Limited Access",
            }
        )
    return pd.DataFrame(rows)


def generate_organization_resources(rng: np.random.Generator) -> pd.DataFrame:
    """Generate NGO/relief organization capabilities."""
    rows = []
    for org in ORGS:
        rows.append(
            {
                "org_id": org["org_id"],
                "organization_name": org["organization_name"],
                "org_type": org["org_type"],
                "operational_states": org["states"],
                "water_liters_available": int(rng.integers(25_000, 95_000)),
                "food_kits_available": int(rng.integers(800, 3_500)),
                "medical_kits_available": int(rng.integers(60, 280)),
                "shelter_kits_available": int(rng.integers(200, 950)),
                "personnel_count": int(rng.integers(35, 220)),
                "response_time_hours": int(rng.integers(4, 24)),
            }
        )
    return pd.DataFrame(rows)


def generate_resource_inventory(
    rng: np.random.Generator, centres_df: pd.DataFrame, orgs_df: pd.DataFrame
) -> pd.DataFrame:
    """Generate granular inventory by distribution centre, organization, and resource type."""
    unit_meta = [
        ("water_liters", "liters", 5.0, 180),
        ("food_kits", "kits", 450.0, 90),
        ("medical_kits", "kits", 3200.0, 365),
        ("shelter_kits", "kits", 1800.0, 720),
    ]
    rows = []
    inv_idx = 1
    for _, centre in centres_df.iterrows():
        sampled_orgs = orgs_df.sample(n=2, random_state=int(rng.integers(0, 10000)))
        for _, org in sampled_orgs.iterrows():
            for r_type, unit, cost, exp in unit_meta:
                qty = (
                    int(rng.integers(8_000, 40_000))
                    if r_type == "water_liters"
                    else int(rng.integers(40, 800))
                )
                rows.append(
                    {
                        "inventory_id": f"INV-{inv_idx:03d}",
                        "centre_id": centre["centre_id"],
                        "org_id": org["org_id"],
                        "state": centre["state"],
                        "resource_type": r_type,
                        "available_quantity": qty,
                        "unit": unit,
                        "unit_cost_inr": cost,
                        "expiry_days": exp,
                    }
                )
                inv_idx += 1
    return pd.DataFrame(rows)


def generate_transport_logistics(
    rng: np.random.Generator, centres_df: pd.DataFrame
) -> pd.DataFrame:
    """Generate fleet vehicles, capacities, and transport costs."""
    fleet_specs = [
        ("Heavy Relief Truck", 10000, 48.0, 450, False),
        ("4x4 Pickup", 1800, 24.0, 280, True),
        ("Medical Van", 1200, 30.0, 320, True),
        ("Rescue Boat", 1500, 55.0, 90, True),
        ("Cargo Helicopter", 3500, 420.0, 600, True),
    ]
    rows = []
    veh_idx = 1
    for _, centre in centres_df.iterrows():
        for v_type, cap, cost_km, max_range, flood_ok in fleet_specs[:4]:
            rows.append(
                {
                    "vehicle_id": f"VEH-{veh_idx:03d}",
                    "centre_id": centre["centre_id"],
                    "vehicle_type": v_type,
                    "capacity_kg": cap,
                    "cost_per_km_inr": cost_km,
                    "max_range_km": max_range,
                    "availability_status": str(
                        rng.choice(["Available", "In Transit", "Maintenance"], p=[0.70, 0.20, 0.10])
                    ),
                    "flood_terrain_capable": flood_ok,
                }
            )
            veh_idx += 1
    return pd.DataFrame(rows)


def generate_budget_constraints(
    rng: np.random.Generator, orgs_df: pd.DataFrame
) -> pd.DataFrame:
    """Generate organization-wise budgets and sector spending caps."""
    rows = []
    for _, org in orgs_df.iterrows():
        total_budget = int(rng.integers(2_500_000, 12_000_000))
        allocated = int(total_budget * float(rng.uniform(0.20, 0.45)))
        remaining = total_budget - allocated
        rows.append(
            {
                "org_id": org["org_id"],
                "organization_name": org["organization_name"],
                "total_budget_inr": total_budget,
                "allocated_budget_inr": allocated,
                "remaining_budget_inr": remaining,
                "max_food_spend_inr": int(remaining * 0.30),
                "max_water_spend_inr": int(remaining * 0.25),
                "max_medical_spend_inr": int(remaining * 0.25),
                "max_shelter_spend_inr": int(remaining * 0.12),
                "max_transport_spend_inr": int(remaining * 0.08),
                "emergency_reserve_pct": round(float(rng.uniform(10.0, 20.0)), 1),
            }
        )
    return pd.DataFrame(rows)


def main() -> None:
    SYNTHETIC_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)

    ind_df = generate_individual_needs(rng, n_requests=500)
    reg_df = generate_regional_needs(ind_df)
    centres_df = generate_distribution_centres(rng)
    orgs_df = generate_organization_resources(rng)
    inv_df = generate_resource_inventory(rng, centres_df, orgs_df)
    trans_df = generate_transport_logistics(rng, centres_df)
    budget_df = generate_budget_constraints(rng, orgs_df)

    outputs = {
        "individual_needs.csv": ind_df,
        "regional_needs.csv": reg_df,
        "resource_inventory.csv": inv_df,
        "organization_resources.csv": orgs_df,
        "transport_logistics.csv": trans_df,
        "budget_constraints.csv": budget_df,
        "distribution_centres.csv": centres_df,
    }
    for fname, df in outputs.items():
        df.to_csv(SYNTHETIC_DIR / fname, index=False)
        print(f"Generated {fname}: {len(df)} rows, {len(df.columns)} columns")


if __name__ == "__main__":
    main()
