"""Builds the site and runs every test.  python tests/run_all.py [names]   e.g. python tests/run_all.py groups expenses"""
import http.server, os, subprocess, sys, threading
from pathlib import Path
T = Path(__file__).resolve().parent; ROOT = T.parent
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, p):
        p = p.split("?")[0].split("#")[0]
        return super().translate_path(p[len("/k-spender"):]) if p.startswith("/k-spender/") else str(ROOT / "none")
    def __init__(self, *a, **k): super().__init__(*a, directory=str(ROOT), **k)
    def log_message(self, *a): pass
subprocess.check_call([sys.executable, str(ROOT / "tools/build.py")])
srv = http.server.ThreadingHTTPServer(("localhost", 8124), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
names = sys.argv[1:] or sorted(f.stem[5:] for f in T.glob("test_*.py")); failed = []
for n in names:
    r = subprocess.run([sys.executable, str(T / f"test_{n}.py")], capture_output=True, text=True, encoding="utf-8", cwd=ROOT, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    out = r.stdout + r.stderr; ok = r.returncode == 0 and "\nBAD " not in "\n" + out and "ERR ['" not in out and 'ERR ["' not in out
    print(("ok     " if ok else "FAILED ") + n, flush=True)
    if not ok: failed.append(n); print(out[-2500:])
print("\nAll passed." if not failed else f"\nFailed: {', '.join(failed)}"); sys.exit(bool(failed))
