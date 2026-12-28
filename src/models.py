"""Pydantic data models for structured needs assessment, RAG evidence, and aid allocation."""

from typing import List, Optional, Dict
from pydantic import BaseModel, Field


class ExtractedNeeds(BaseModel):
    """Structured humanitarian needs extracted from unstructured disaster reports."""

    food_need_score: float = Field(
        ..., ge=0.0, le=1.0, description="Normalized urgency for food aid (0 to 1)."
    )
    water_need_score: float = Field(
        ..., ge=0.0, le=1.0, description="Normalized urgency for clean water/WASH (0 to 1)."
    )
    medical_need_score: float = Field(
        ..., ge=0.0, le=1.0, description="Normalized urgency for medical aid/supplies (0 to 1)."
    )
    shelter_need_score: float = Field(
        default=0.5, ge=0.0, le=1.0, description="Normalized urgency for shelter (0 to 1)."
    )
    urgency_level: str = Field(
        ..., description="Overall urgency level: Critical, High, Moderate, or Low."
    )
    key_hazards: List[str] = Field(
        default_factory=list, description="Identified hazards or compounding risks."
    )
    summary: str = Field(
        ..., description="Concise 2-3 sentence needs summary grounded in the reports."
    )


class GuidelineChunk(BaseModel):
    """A retrieved humanitarian guideline chunk from FAISS."""

    source: str
    page: int
    score: float
    content: str


class RegionDemand(BaseModel):
    """Affected region profile with computed priority and resource demand."""

    region_id: str
    region_name: str
    state: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    estimated_affected_pop: int = Field(..., ge=1)
    fatalities: int = Field(default=0, ge=0)
    injured: int = Field(default=0, ge=0)
    displaced: int = Field(default=0, ge=0)
    duration_days: int = Field(default=3, ge=1)
    severity_label: str = "High"
    priority_score: float = Field(..., ge=0.0, le=100.0)
    water_demand_liters: float = Field(..., ge=0.0)
    food_demand_rations: float = Field(..., ge=0.0)
    medical_demand_kits: float = Field(..., ge=0.0)
    report_excerpt: str = ""


class RegionAllocation(BaseModel):
    """OR-Tools optimal allocation output for a single region."""

    region_id: str
    region_name: str
    state: str
    priority_score: float
    water_demand_liters: float
    water_allocated_liters: float
    water_coverage_pct: float
    food_demand_rations: float
    food_allocated_rations: float
    food_coverage_pct: float
    medical_demand_kits: float
    medical_allocated_kits: float
    medical_coverage_pct: float
    overall_coverage_pct: float


class OptimizationSummary(BaseModel):
    """Overall optimization status and aggregate metrics."""

    status: str
    objective_value: float
    total_water_available: float
    total_water_allocated: float
    total_food_available: float
    total_food_allocated: float
    total_medical_available: float
    total_medical_allocated: float
    mean_coverage_pct: float
    allocations: List[RegionAllocation]


class EvidenceSynthesisOutput(BaseModel):
    """End-to-end output from the LangGraph agentic workflow."""

    extracted_needs: ExtractedNeeds
    retrieved_guidelines: List[GuidelineChunk]
    region_demands: List[RegionDemand]
    optimization_summary: OptimizationSummary
    executive_brief: str
    evidence_citations: List[str] = Field(default_factory=list)
    used_llm_provider: str = "fallback"
    warnings: List[str] = Field(default_factory=list)


class RelationshipValidationSummary(BaseModel):
    """Cross-table referential integrity and consistency summary."""

    is_valid: bool
    orphan_inventory_centres: int = 0
    orphan_inventory_orgs: int = 0
    orphan_transport_centres: int = 0
    orphan_budget_orgs: int = 0
    unlinked_individual_requests: int = 0
    population_mismatch_regions: int = 0
    warnings: List[str] = Field(default_factory=list)


class SyntheticDataSummary(BaseModel):
    """Structured summary of validated synthetic datasets for downstream AI agents."""

    individual_requests_count: int
    regions_count: int
    total_affected_population: int
    distribution_centres_count: int
    organizations_count: int
    inventory_records_count: int
    vehicles_count: int
    total_remaining_budget_inr: float
    relationship_validation: RelationshipValidationSummary



class PriorityBreakdown(BaseModel):
    """Transparent, auditable breakdown of a region's priority score (0-100)."""

    urgency_component: float = Field(..., ge=0.0, le=45.0)
    vulnerability_component: float = Field(..., ge=0.0, le=25.0)
    critical_density_component: float = Field(..., ge=0.0, le=20.0)
    scale_component: float = Field(..., ge=0.0, le=10.0)
    total_score: float = Field(..., ge=0.0, le=100.0)


class RegionalPrioritizedNeed(BaseModel):
    """Aggregated regional need with transparent priority scoring."""

    region_id: str
    state: str
    district: str
    village: str
    total_requests: int
    total_population: int
    vulnerable_population: int
    critical_requests_count: int
    avg_urgency_score: float
    water_demand_liters: float
    food_demand_kits: float
    medical_demand_kits: float
    shelter_demand_kits: float
    priority_score: float
    priority_breakdown: PriorityBreakdown


class OrgDispatchLine(BaseModel):
    """Single organization/centre-to-region dispatch assignment."""

    org_id: str
    organization_name: str
    centre_id: str
    region_id: str
    region_label: str
    resource_type: str
    allocated_qty: float
    unit_cost_inr: float
    estimated_cost_inr: float


class RegionalMultiResourceAllocation(BaseModel):
    """Per-region allocation summary across all 4 resources."""

    region_id: str
    region_label: str
    priority_score: float
    water_demand: float
    water_allocated: float
    water_coverage_pct: float
    food_demand: float
    food_allocated: float
    food_coverage_pct: float
    medical_demand: float
    medical_allocated: float
    medical_coverage_pct: float
    shelter_demand: float
    shelter_allocated: float
    shelter_coverage_pct: float
    overall_coverage_pct: float


class MultiOrgOptimizationSummary(BaseModel):
    """Multi-organization OR-Tools optimization output."""

    status: str
    objective_value: float
    mean_coverage_pct: float
    total_estimated_cost_inr: float
    regional_allocations: List[RegionalMultiResourceAllocation]
    dispatch_lines: List[OrgDispatchLine]
    org_spend_inr: Dict[str, float] = Field(default_factory=dict)


class RevisedPipelineOutput(BaseModel):
    """End-to-end output for the revised 5-node humanitarian allocation workflow."""

    extracted_needs: ExtractedNeeds
    retrieved_guidelines: List[GuidelineChunk]
    prioritized_regions: List[RegionalPrioritizedNeed]
    optimization_summary: MultiOrgOptimizationSummary
    executive_brief: str
    allocation_explanations: List[str] = Field(default_factory=list)
    evidence_citations: List[str] = Field(default_factory=list)
    used_llm_provider: str = "fallback"
    warnings: List[str] = Field(default_factory=list)


# --- Structured Record Models Aligned with the 7 Synthetic CSV Datasets ---


class IndividualNeedRecord(BaseModel):
    """Individual/household request record (individual_needs.csv)."""

    request_id: str = Field(..., min_length=1)
    timestamp: str
    state: str
    district: str
    village: str
    region_id: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    household_size: int = Field(..., ge=1)
    vulnerable_members: int = Field(default=0, ge=0)
    water_liters_needed: float = Field(..., ge=0.0)
    food_kits_needed: int = Field(..., ge=0)
    medical_kits_needed: int = Field(..., ge=0)
    shelter_kits_needed: int = Field(..., ge=0)
    urgency_level: str
    urgency_score: float = Field(..., ge=0.0, le=100.0)
    request_status: str
    message: str = ""
    water: int = Field(default=0, ge=0, le=1)
    food: int = Field(default=0, ge=0, le=1)
    medical_help: int = Field(default=0, ge=0, le=1)
    shelter: int = Field(default=0, ge=0, le=1)
    floods: int = Field(default=1, ge=0, le=1)


class RegionalNeedRecord(BaseModel):
    """Aggregated regional need record (regional_needs.csv)."""

    region_id: str = Field(..., min_length=1)
    state: str
    district: str
    village: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    total_requests: int = Field(..., ge=1)
    total_population: int = Field(..., ge=1)
    vulnerable_population: int = Field(default=0, ge=0)
    total_water_liters_needed: float = Field(..., ge=0.0)
    total_food_kits_needed: int = Field(..., ge=0)
    total_medical_kits_needed: int = Field(..., ge=0)
    total_shelter_kits_needed: int = Field(..., ge=0)
    avg_urgency_score: float = Field(..., ge=0.0, le=100.0)
    critical_requests_count: int = Field(default=0, ge=0)
    priority_rank: int = Field(..., ge=1)


class ResourceInventoryRecord(BaseModel):
    """Humanitarian resource inventory record (resource_inventory.csv)."""

    inventory_id: str = Field(..., min_length=1)
    centre_id: str = Field(..., min_length=1)
    org_id: str = Field(..., min_length=1)
    state: str
    resource_type: str
    available_quantity: float = Field(..., ge=0.0)
    unit: str
    unit_cost_inr: float = Field(..., ge=0.0)
    expiry_days: int = Field(..., ge=0)


class OrganizationResourceRecord(BaseModel):
    """NGO / relief organization capability record (organization_resources.csv)."""

    org_id: str = Field(..., min_length=1)
    organization_name: str
    org_type: str
    operational_states: str
    water_liters_available: float = Field(..., ge=0.0)
    food_kits_available: int = Field(..., ge=0)
    medical_kits_available: int = Field(..., ge=0)
    shelter_kits_available: int = Field(..., ge=0)
    personnel_count: int = Field(..., ge=0)
    response_time_hours: int = Field(..., ge=1)


class DistributionCentreRecord(BaseModel):
    """Warehouse / relief distribution centre record (distribution_centres.csv)."""

    centre_id: str = Field(..., min_length=1)
    centre_name: str
    centre_type: str
    state: str
    district: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    storage_capacity_tons: float = Field(..., ge=0.0)
    current_utilization_pct: float = Field(..., ge=0.0, le=100.0)
    cold_chain_available: bool
    operational_status: str


class TransportLogisticsRecord(BaseModel):
    """Transport vehicle & logistics record (transport_logistics.csv)."""

    vehicle_id: str = Field(..., min_length=1)
    centre_id: str = Field(..., min_length=1)
    vehicle_type: str
    capacity_kg: float = Field(..., gt=0.0)
    cost_per_km_inr: float = Field(..., ge=0.0)
    max_range_km: float = Field(..., gt=0.0)
    availability_status: str
    flood_terrain_capable: bool


class BudgetConstraintRecord(BaseModel):
    """Organization budget & sector spending cap record (budget_constraints.csv)."""

    org_id: str = Field(..., min_length=1)
    organization_name: str
    total_budget_inr: float = Field(..., ge=0.0)
    allocated_budget_inr: float = Field(..., ge=0.0)
    remaining_budget_inr: float = Field(..., ge=0.0)
    max_food_spend_inr: float = Field(..., ge=0.0)
    max_water_spend_inr: float = Field(..., ge=0.0)
    max_medical_spend_inr: float = Field(..., ge=0.0)
    max_shelter_spend_inr: float = Field(..., ge=0.0)
    max_transport_spend_inr: float = Field(..., ge=0.0)
    emergency_reserve_pct: float = Field(..., ge=0.0, le=100.0)
