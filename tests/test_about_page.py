from playwright.sync_api import sync_playwright
from common import *
import urllib.request
with sync_playwright() as p:
    b=p.chromium.launch(); er=[]
    for n,W,H in (("w",1280,860),("m",390,844),("s",320,640)):
        g=b.new_page(viewport={"width":W,"height":H}); g.on("pageerror",lambda e:er.append(str(e))); g.on("requestfailed",lambda r:er.append(r.url)); g.goto(SITE+"about/"); g.wait_for_timeout(300)
        g.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')"); g.wait_for_timeout(500)
        print(W,"overflow",g.evaluate("document.documentElement.scrollWidth-innerWidth"),"broken",g.evaluate("[...document.images].filter(i=>!i.naturalWidth).length")); g.screenshot(path=shot_path(f"{n}.png"),full_page=True)
    g=b.new_page(); g.goto(SITE+"about/"); o=lambda:g.inner_text("#out").replace("\n"," ")
    print(o()); g.fill("#amt","100"); print(o()); g.check("[name=p][value=you]",force=True); g.uncheck("[name=s][value=sam]",force=True); print(o()); g.fill("#amt","abc"); print(o()); g.fill("#amt","45.5"); g.uncheck("[name=s][value=alex]",force=True); print(o()); g.uncheck("[name=s][value=you]",force=True); print(o())
    g.click(".hero .go"); g.wait_for_timeout(500); print(g.url,g.title()); print("ERR",er)
    # overview page must not replace the saved app
    c=b.new_context(); g=c.new_page(); g.goto(SITE); g.wait_for_timeout(1500); g.goto(SITE+"about/"); g.wait_for_timeout(800); c.set_offline(True); g.goto(SITE); g.wait_for_timeout(500); print("offline app:",g.title(),g.locator("#nav").count())
