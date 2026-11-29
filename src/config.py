from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

BASE_MODEL = "Qwen/Qwen2.5-0.5B-Instruct"

DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
TEST_DATA_DIR = DATA_DIR / "test_set"

MODEL_DIR = PROJECT_ROOT / "models"
ADAPTER_DIR = MODEL_DIR / "adapters"

ARTIFACT_DIR = PROJECT_ROOT / "artifacts"
REPORT_DIR = PROJECT_ROOT / "reports"

SUPPORTED_LANGUAGES = ["English", "Hindi"]

MAX_NEW_TOKENS = 256
TEMPERATURE = 0.1
RANDOM_SEED = 42

print("MediScribe configuration loaded successfully!")
