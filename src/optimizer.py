"""Google OR-Tools Linear Programming optimizer for humanitarian aid allocation."""

from __future__ import annotations

from typing import Dict, List

import pandas as pd
from ortools.linear_solver import pywraplp

from src.models import (
    MultiOrgOptimizationSummary,
    OptimizationSummary,
    OrgDispatchLine,
    RegionAllocation,
    RegionDemand,
    RegionalMultiResourceAllocation,
    RegionalPrioritizedNeed,
)


def optimize_aid_allocation(
    regions: List[RegionDemand],
    available_water_liters: float,
    available_food_rations: float,
    available_medical_kits: float,
    equity_weight: float = 0.35,
) -> OptimizationSummary:
    """
    Solve a multi-resource humanitarian aid allocation LP using Google OR-Tools (GLOP).

    Maximizes priority-weighted demand satisfaction across water, food, and medical kits
    while enforcing a maximin equity floor so no affected region is neglected under scarcity.
    """
    if not regions:
        return OptimizationSummary(
            status="NO_REGIONS",
            objective_value=0.0,
            total_water_available=available_water_liters,
            total_water_allocated=0.0,
            total_food_available=available_food_rations,
            total_food_allocated=0.0,
            total_medical_available=available_medical_kits,
            total_medical_allocated=0.0,
            mean_coverage_pct=0.0,
            allocations=[],
        )

    solver = pywraplp.Solver.CreateSolver("GLOP")
    if solver is None:
        raise RuntimeError("Failed to initialize OR-Tools GLOP solver.")

    n = len(regions)
    resources = [
        ("water", max(0.0, float(available_water_liters)), "water_demand_liters"),
        ("food", max(0.0, float(available_food_rations)), "food_demand_rations"),
        ("medical", max(0.0, float(available_medical_kits)), "medical_demand_kits"),
    ]

    alloc_vars = {}
    min_cov_vars = {}

    for r_name, supply, demand_attr in resources:
        min_cov = solver.NumVar(0.0, 1.0, f"min_cov_{r_name}")
        min_cov_vars[r_name] = min_cov

        supply_terms = []
        for i, reg in enumerate(regions):
            demand = max(0.0, float(getattr(reg, demand_attr)))
            var = solver.NumVar(0.0, demand, f"alloc_{r_name}_{i}")
            alloc_vars[(r_name, i)] = var
            supply_terms.append(var)

            # Equity floor constraint: alloc >= min_cov * demand
            if demand > 0:
                solver.Add(var - demand * min_cov >= 0.0)

        # Supply capacity constraint
        solver.Add(solver.Sum(supply_terms) <= supply)

    # Objective: priority-weighted coverage + equity floor bonus
    objective = solver.Objective()
    for i, reg in enumerate(regions):
        weight = max(0.1, reg.priority_score / 100.0)
        for r_name, _, demand_attr in resources:
            demand = max(1.0, float(getattr(reg, demand_attr)))
            objective.SetCoefficient(alloc_vars[(r_name, i)], weight / demand)

    for r_name, _, _ in resources:
        objective.SetCoefficient(min_cov_vars[r_name], equity_weight * n)

    objective.SetMaximization()
    status_code = solver.Solve()

    status_map = {
        pywraplp.Solver.OPTIMAL: "OPTIMAL",
        pywraplp.Solver.FEASIBLE: "FEASIBLE",
        pywraplp.Solver.INFEASIBLE: "INFEASIBLE",
        pywraplp.Solver.UNBOUNDED: "UNBOUNDED",
        pywraplp.Solver.NOT_SOLVED: "NOT_SOLVED",
    }
    status_str = status_map.get(status_code, "UNKNOWN")

    allocations: List[RegionAllocation] = []
    tot_w = tot_f = tot_m = 0.0

    for i, reg in enumerate(regions):
        w_alloc = round(alloc_vars[("water", i)].solution_value(), 1)
        f_alloc = round(alloc_vars[("food", i)].solution_value(), 1)
        m_alloc = round(alloc_vars[("medical", i)].solution_value(), 1)

        tot_w += w_alloc
        tot_f += f_alloc
        tot_m += m_alloc

        w_cov = round((w_alloc / reg.water_demand_liters) * 100.0, 1) if reg.water_demand_liters > 0 else 100.0
        f_cov = round((f_alloc / reg.food_demand_rations) * 100.0, 1) if reg.food_demand_rations > 0 else 100.0
        m_cov = round((m_alloc / reg.medical_demand_kits) * 100.0, 1) if reg.medical_demand_kits > 0 else 100.0
        overall_cov = round((w_cov + f_cov + m_cov) / 3.0, 1)

        allocations.append(
            RegionAllocation(
                region_id=reg.region_id,
                region_name=reg.region_name,
                state=reg.state,
                priority_score=reg.priority_score,
                water_demand_liters=reg.water_demand_liters,
                water_allocated_liters=w_alloc,
                water_coverage_pct=w_cov,
                food_demand_rations=reg.food_demand_rations,
                food_allocated_rations=f_alloc,
                food_coverage_pct=f_cov,
                medical_demand_kits=reg.medical_demand_kits,
                medical_allocated_kits=m_alloc,
                medical_coverage_pct=m_cov,
                overall_coverage_pct=overall_cov,
            )
        )

    mean_cov = round(sum(a.overall_coverage_pct for a in allocations) / len(allocations), 1)

    return OptimizationSummary(
        status=status_str,
        objective_value=round(objective.Value(), 4),
        total_water_available=available_water_liters,
        total_water_allocated=round(tot_w, 1),
        total_food_available=available_food_rations,
        total_food_allocated=round(tot_f, 1),
        total_medical_available=available_medical_kits,
        total_medical_allocated=round(tot_m, 1),
        mean_coverage_pct=mean_cov,
        allocations=allocations,
    )


def optimize_multi_org_allocation(
    regions: List[RegionalPrioritizedNeed],
    inventory_df: pd.DataFrame,
    orgs_df: pd.DataFrame,
    budget_df: pd.DataFrame,
    equity_weight: float = 0.35,
) -> MultiOrgOptimizationSummary:
    """
    Solve a multi-organization, multi-centre, 4-resource humanitarian allocation LP
    using Google OR-Tools (GLOP), constrained by inventory and org remaining budgets.
    """
    if not regions or inventory_df.empty:
        return MultiOrgOptimizationSummary(
            status="NO_DATA",
            objective_value=0.0,
            mean_coverage_pct=0.0,
            total_estimated_cost_inr=0.0,
            regional_allocations=[],
            dispatch_lines=[],
            org_spend_inr={},
        )

    solver = pywraplp.Solver.CreateSolver("GLOP")
    if solver is None:
        raise RuntimeError("Failed to initialize OR-Tools GLOP solver.")

    resource_demand_map = {
        "water_liters": "water_demand_liters",
        "food_kits": "food_demand_kits",
        "medical_kits": "medical_demand_kits",
        "shelter_kits": "shelter_demand_kits",
    }
    org_names = dict(zip(orgs_df["org_id"], orgs_df["organization_name"]))
    org_budgets = dict(zip(budget_df["org_id"], budget_df["remaining_budget_inr"]))

    # Decision variables: x[(inv_idx, reg_idx)] >= 0
    x_vars: Dict[tuple, object] = {}
    inv_rows = inventory_df.reset_index(drop=True)

    for inv_idx, inv_row in inv_rows.iterrows():
        avail = max(0.0, float(inv_row["available_quantity"]))
        inv_terms = []
        for reg_idx, reg in enumerate(regions):
            var = solver.NumVar(0.0, avail, f"x_{inv_idx}_{reg_idx}")
            x_vars[(inv_idx, reg_idx)] = var
            inv_terms.append(var)
        solver.Add(solver.Sum(inv_terms) <= avail)

    # Organization budget constraints
    for org_id, rem_budget in org_budgets.items():
        org_indices = inv_rows.index[inv_rows["org_id"] == org_id].tolist()
        if not org_indices:
            continue
        cost_terms = []
        for inv_idx in org_indices:
            unit_cost = max(0.0, float(inv_rows.loc[inv_idx, "unit_cost_inr"]))
            for reg_idx in range(len(regions)):
                cost_terms.append(x_vars[(inv_idx, reg_idx)] * unit_cost)
        solver.Add(solver.Sum(cost_terms) <= max(0.0, float(rem_budget)))

    # Regional demand bounds & equity floor per resource
    min_cov_vars = {}
    for r_type, demand_attr in resource_demand_map.items():
        min_cov = solver.NumVar(0.0, 1.0, f"min_cov_{r_type}")
        min_cov_vars[r_type] = min_cov
        r_indices = inv_rows.index[inv_rows["resource_type"] == r_type].tolist()

        for reg_idx, reg in enumerate(regions):
            demand = max(0.0, float(getattr(reg, demand_attr)))
            reg_supply_terms = [x_vars[(inv_idx, reg_idx)] for inv_idx in r_indices]
            if reg_supply_terms:
                solver.Add(solver.Sum(reg_supply_terms) <= demand)
                if demand > 0:
                    solver.Add(solver.Sum(reg_supply_terms) - demand * min_cov >= 0.0)

    # Objective: priority-weighted coverage + equity floor bonus
    objective = solver.Objective()
    n_reg = len(regions)
    for reg_idx, reg in enumerate(regions):
        weight = max(0.1, reg.priority_score / 100.0)
        for r_type, demand_attr in resource_demand_map.items():
            demand = max(1.0, float(getattr(reg, demand_attr)))
            r_indices = inv_rows.index[inv_rows["resource_type"] == r_type].tolist()
            for inv_idx in r_indices:
                objective.SetCoefficient(x_vars[(inv_idx, reg_idx)], weight / demand)

    for r_type in resource_demand_map:
        objective.SetCoefficient(min_cov_vars[r_type], equity_weight * n_reg)

    objective.SetMaximization()
    status_code = solver.Solve()
    status_map = {
        pywraplp.Solver.OPTIMAL: "OPTIMAL",
        pywraplp.Solver.FEASIBLE: "FEASIBLE",
        pywraplp.Solver.INFEASIBLE: "INFEASIBLE",
        pywraplp.Solver.UNBOUNDED: "UNBOUNDED",
        pywraplp.Solver.NOT_SOLVED: "NOT_SOLVED",
    }
    status_str = status_map.get(status_code, "UNKNOWN")

    dispatch_lines: List[OrgDispatchLine] = []
    org_spend: Dict[str, float] = {str(oid): 0.0 for oid in org_budgets}
    reg_totals: Dict[tuple, float] = {}

    for inv_idx, inv_row in inv_rows.iterrows():
        org_id = str(inv_row["org_id"])
        centre_id = str(inv_row["centre_id"])
        r_type = str(inv_row["resource_type"])
        unit_cost = float(inv_row["unit_cost_inr"])
        for reg_idx, reg in enumerate(regions):
            val = float(x_vars[(inv_idx, reg_idx)].solution_value())
            reg_totals[(reg_idx, r_type)] = reg_totals.get((reg_idx, r_type), 0.0) + val
            if val > 0.01:
                est_cost = round(val * unit_cost, 2)
                org_spend[org_id] = round(org_spend.get(org_id, 0.0) + est_cost, 2)
                dispatch_lines.append(
                    OrgDispatchLine(
                        org_id=org_id,
                        organization_name=str(org_names.get(org_id, org_id)),
                        centre_id=centre_id,
                        region_id=reg.region_id,
                        region_label=f"{reg.village}, {reg.district} ({reg.state})",
                        resource_type=r_type,
                        allocated_qty=round(val, 1),
                        unit_cost_inr=unit_cost,
                        estimated_cost_inr=est_cost,
                    )
                )

    regional_allocations: List[RegionalMultiResourceAllocation] = []
    for reg_idx, reg in enumerate(regions):
        w_a = round(reg_totals.get((reg_idx, "water_liters"), 0.0), 1)
        f_a = round(reg_totals.get((reg_idx, "food_kits"), 0.0), 1)
        m_a = round(reg_totals.get((reg_idx, "medical_kits"), 0.0), 1)
        s_a = round(reg_totals.get((reg_idx, "shelter_kits"), 0.0), 1)

        w_c = round((w_a / reg.water_demand_liters) * 100.0, 1) if reg.water_demand_liters > 0 else 100.0
        f_c = round((f_a / reg.food_demand_kits) * 100.0, 1) if reg.food_demand_kits > 0 else 100.0
        m_c = round((m_a / reg.medical_demand_kits) * 100.0, 1) if reg.medical_demand_kits > 0 else 100.0
        s_c = round((s_a / reg.shelter_demand_kits) * 100.0, 1) if reg.shelter_demand_kits > 0 else 100.0
        overall = round((w_c + f_c + m_c + s_c) / 4.0, 1)

        regional_allocations.append(
            RegionalMultiResourceAllocation(
                region_id=reg.region_id,
                region_label=f"{reg.village}, {reg.district} ({reg.state})",
                priority_score=reg.priority_score,
                water_demand=reg.water_demand_liters,
                water_allocated=w_a,
                water_coverage_pct=w_c,
                food_demand=reg.food_demand_kits,
                food_allocated=f_a,
                food_coverage_pct=f_c,
                medical_demand=reg.medical_demand_kits,
                medical_allocated=m_a,
                medical_coverage_pct=m_c,
                shelter_demand=reg.shelter_demand_kits,
                shelter_allocated=s_a,
                shelter_coverage_pct=s_c,
                overall_coverage_pct=overall,
            )
        )

    mean_cov = round(
        sum(a.overall_coverage_pct for a in regional_allocations) / max(len(regional_allocations), 1), 1
    )
    total_cost = round(sum(d.estimated_cost_inr for d in dispatch_lines), 2)

    return MultiOrgOptimizationSummary(
        status=status_str,
        objective_value=round(objective.Value(), 4),
        mean_coverage_pct=mean_cov,
        total_estimated_cost_inr=total_cost,
        regional_allocations=regional_allocations,
        dispatch_lines=dispatch_lines,
        org_spend_inr=org_spend,
    )
