"""Bridge between Django and the analysis code in src/ (the model agent)."""
import sys
from functools import lru_cache
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import predict as ca_predict  # noqa: E402  (src/predict.py)


@lru_cache(maxsize=1)
def get_model() -> dict:
    """Load the saved model once; it is NOT recomputed at each request."""
    return ca_predict.load_model()


def run_prediction(counts: dict) -> dict:
    return ca_predict.predict(counts, get_model())
