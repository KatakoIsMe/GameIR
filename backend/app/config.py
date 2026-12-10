from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parents[2]
DEFAULT_CSV_PATH = Path(
    os.getenv("IR_DATASET_PATH", BASE_DIR / "data" / "Ultimate_Games_Dataset.csv")
)
FRONTEND_DIST_DIR = BASE_DIR / "frontend" / "dist"

DEFAULT_N_DOCS = int(os.getenv("IR_DEFAULT_N_DOCS", "300"))
DEFAULT_SEED = int(os.getenv("IR_DEFAULT_SEED", "42"))
ALLOWED_ORIGINS = os.getenv(
    "IR_ALLOWED_ORIGINS",
    "http://localhost:5174,http://127.0.0.1:5174"
).split(",")
