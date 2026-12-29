from playwright.sync_api import sync_playwright
from common import *
import re
U=SITE
with sync_playwright() as p:
    c=p.chromium.launch_persistent_context(tmp("pwa-prof"),viewport={"width":390,"height":844}); g=c.new_page(); er=[]; g.on("pageerror",lambda e:er.append(str(e)))
    g.goto(U); g.evaluate("navigator.serviceWorker.ready.then(()=>1)"); g.evaluate("caches.open('other-app').then(()=>1)"); g.wait_for_timeout(500)
    cd=c.new_cdp_session(g); print("install errors",cd.send("Page.getInstallabilityErrors")); print("manifest errors",cd.send("Page.getAppManifest")["errors"])
    g.evaluate("S.ex.push({id:'a',amt:12300,cat:'c0',date:today(),note:'x'});save()"); g.wait_for_timeout(200)
    c.set_offline(True); g.reload(); g.wait_for_timeout(300); print("offline:",g.title(),g.inner_text(".total"),g.evaluate("caches.keys()")); c.set_offline(False)
    f=str(ROOT/"index.html"); o=open(f,encoding="utf-8").read(); open(f,"w",encoding="utf-8",newline="\n").write(o.replace("<title>K-Spender","<title>NEW K-Spender")); g.reload(); print("after update:",g.title()); open(f,"w",encoding="utf-8",newline="\n").write(o)
    g.evaluate("(()=>{const e=new Event('beforeinstallprompt');e.prompt=async()=>{window.asked=1};ui.tab='more';dispatchEvent(e)})()"); g.wait_for_timeout(100); g.screenshot(path=shot_path("inst.png"),full_page=True); g.click("[data-act=install]"); g.wait_for_timeout(50); assert g.evaluate("window.asked"); assert not g.locator("[data-act=install]").count(); print("ERR",er)
