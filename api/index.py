import sys
from pathlib import Path

PROTO_DIR = Path(__file__).resolve().parents[1]
if str(PROTO_DIR) not in sys.path:
    sys.path.insert(0, str(PROTO_DIR))

from app import app  # noqa: E402, F401
