"""Builds the public pages from src/. Run from anywhere: python tools/build.py

src/app.html    -> index.html        (adds install support, visit counter, security rule)
src/about.html  -> about/index.html  (adds font, links, visit counter, security rule)
Never edit the two built files by hand: the security rule holds a fingerprint of every script.
"""
import base64, hashlib, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COUNTER = "https://kodehouse.goatcounter.com"


def read(p): return (ROOT / p).read_text(encoding="utf-8").replace("\r\n", "\n")


def write(p, s):
    with open(ROOT / p, "w", encoding="utf-8", newline="\n") as f: f.write(s)


def once(s, a, b, n=1):
    if s.count(a) != n: raise SystemExit(f"build: expected {n} of {a[:60]!r}, found {s.count(a)}")
    return s.replace(a, b)


def lock(h):
    """Only this page's own scripts may run, and data can go only to the visit counter."""
    hashes = ["'sha256-" + base64.b64encode(hashlib.sha256(b.encode()).digest()).decode() + "'"
              for a, b in re.findall(r"<script\b([^>]*)>(.*?)</script>", h, re.S) if "src=" not in a]
    rule = ("default-src 'none'; script-src 'self' " + " ".join(hashes) + "; style-src 'unsafe-inline'; font-src data:; "
            f"img-src 'self' data: blob: {COUNTER}; connect-src 'self' {COUNTER}; manifest-src 'self'; worker-src 'self'; "
            "base-uri 'none'; form-action 'none'; object-src 'none'")
    m = re.search(r'<meta charset="?utf-8"?>', h, re.I)
    return h[:m.end()] + '\n<meta http-equiv="Content-Security-Policy" content="' + rule + '">' + h[m.end():]


def counter(path, title, src):
    return (f'<script>window.goatcounter={{path:"{path}",title:"{title}"}}</script>\n'
            f'<script data-goatcounter="{COUNTER}/count" async src="{src}"></script>')


def build_app():
    s = read("src/app.html")
    head = ('<link rel="manifest" href="manifest.webmanifest">\n<link rel="icon" href="icon-192.png">\n'
            '<link rel="apple-touch-icon" href="icon-180.png">\n'
            '<meta name="description" content="Track daily expenses and split shared costs with friends.">\n')
    s = s.replace("<title>", head + counter("/k-spender/app", "K-Spender app", "count.js") + "\n<title>", 1)
    i = s.rindex("</script>")
    s = s[:i] + 'if("serviceWorker"in navigator)navigator.serviceWorker.register("sw.js").catch(()=>{});\n' + s[i:]
    write("index.html", lock(s))


def build_about():
    font = re.search(r"@font-face\{[^}]*\}", read("src/app.html")).group(0)
    h = once(read("src/about.html"), "/*FONT*/", font)
    h = once(h, 'class="go" href="APP"', 'class="go" data-goatcounter-click="k-spender-open-app" '
             'data-goatcounter-title="Overview page: tapped Open K-Spender" href="../"', 2)
    h = once(h, "<!--ICON-->", '<link rel="icon" href="../icon-192.png">\n'
             + counter("/k-spender/about", "K-Spender overview page", "../count.js"))
    h = once(h, "It isn’t sent to anyone.", "It isn’t sent to anyone. We count visits, but never see your entries.")
    write("about/index.html", lock(h))


if __name__ == "__main__":
    build_app(); build_about(); print("Built index.html and about/index.html")
