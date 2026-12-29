import tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
APP = (ROOT / "src/app.html").as_uri()            # the source, opened as a file
OLD = (ROOT / "tests/old-version.html").as_uri()  # an earlier version, to check that old data still opens
SITE = "http://localhost:8124/k-spender/"         # the built site, served by run_all.py
SHOTS = ROOT / "tests/shots"; SHOTS.mkdir(exist_ok=True)
TMP = Path(tempfile.mkdtemp())
def shot_path(name): return str(SHOTS / name)
def tmp(name): return str(TMP / name)
