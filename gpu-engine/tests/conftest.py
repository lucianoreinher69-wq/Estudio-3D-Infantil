from pathlib import Path
import os
import sys

ENGINE_ROOT = Path(__file__).resolve().parents[1]
if str(ENGINE_ROOT) not in sys.path:
    sys.path.insert(0, str(ENGINE_ROOT))

os.environ.setdefault("DATA_DIR", str(ENGINE_ROOT / ".test-data"))
