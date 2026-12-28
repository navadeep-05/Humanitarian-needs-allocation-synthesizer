"""Configuration constants and paths for the Humanitarian Aid Allocation system."""

from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv(override=True)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAG_DATASETS_DIR = PROJECT_ROOT / "RAG datasets"
REAL_DATASETS_DIR = PROJECT_ROOT / "Real Human datasets"
SYNTHETIC_DATASETS_DIR = PROJECT_ROOT / "Synthetic datasets"
VECTOR_STORE_DIR = PROJECT_ROOT / "vector_store" / "faiss_index"

# Dataset file paths
INDIA_FLOODS_CSV = REAL_DATASETS_DIR / "India_Flood_Inventory_v3.csv"
DISASTER_TRAIN_CSV = REAL_DATASETS_DIR / "disaster_response_training.csv"
DISASTER_VAL_CSV = REAL_DATASETS_DIR / "disaster_response_validation.csv"
DISASTER_TEST_CSV = REAL_DATASETS_DIR / "disaster_response_test.csv"

SYNTH_INDIVIDUAL_NEEDS_CSV = SYNTHETIC_DATASETS_DIR / "individual_needs.csv"
SYNTH_REGIONAL_NEEDS_CSV = SYNTHETIC_DATASETS_DIR / "regional_needs.csv"
SYNTH_RESOURCE_INVENTORY_CSV = SYNTHETIC_DATASETS_DIR / "resource_inventory.csv"
SYNTH_ORG_RESOURCES_CSV = SYNTHETIC_DATASETS_DIR / "organization_resources.csv"
SYNTH_TRANSPORT_LOGISTICS_CSV = SYNTHETIC_DATASETS_DIR / "transport_logistics.csv"
SYNTH_BUDGET_CONSTRAINTS_CSV = SYNTHETIC_DATASETS_DIR / "budget_constraints.csv"
SYNTH_DISTRIBUTION_CENTRES_CSV = SYNTHETIC_DATASETS_DIR / "distribution_centres.csv"

# Embedding & RAG defaults
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
CHUNK_SIZE = 900
CHUNK_OVERLAP = 150
TOP_K_RAG = 5

# Sphere Handbook (2018) baseline daily per-person / per-population standards
# Used to translate affected/displaced population & report severity into resource demand
SPHERE_STANDARDS = {
    "water_liters_per_person_per_day": 15.0,  # Sphere WASH: 15 L/person/day minimum
    "food_rations_per_person_per_day": 1.0,   # 1 standard daily ration (~2,100 kcal)
    "medical_kits_per_1000_people": 1.0,      # Interagency Emergency Health Kit (IEHK) baseline
    "default_response_horizon_days": 3,       # Initial 72-hour emergency response window
}

# LLM Configuration
DEFAULT_LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq").lower()
DEFAULT_GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
DEFAULT_GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
