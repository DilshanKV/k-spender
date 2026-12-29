from playwright.sync_api import sync_playwright
from common import *
import os,mimetypes,urllib.parse as u
H="https://someone.github.io/k-spender/"
with sync_playwright() as p:
    b=p.chromium.launch(); er=[]; bad=[]; hits=[]; other=[]
    def ck(m,v): print("ok " if v else "BAD",m); v or bad.append(m)
    c=b.new_context(viewport={"width":390,"height":844},service_workers="block"); 
    def route(r):
        q=r.request.url
        if q.startswith(H):
            f=str(ROOT)+"/"+q[len(H):].split("?")[0].split("#")[0]; f=f+"index.html" if f.endswith("/") else f
            return r.fulfill(path=f,content_type=mimetypes.guess_type(f)[0] or "text/plain") if os.path.isfile(f) else r.fulfill(status=404)
        if "kodehouse.goatcounter.com" in q: hits.append({k:v[0] for k,v in u.parse_qs(u.urlparse(q).query).items()}|{"body":r.request.post_data}); return r.fulfill(status=200,body="")
        other.append(q); r.abort()
    c.route("**/*",route); g=c.new_page(); g.on("pageerror",lambda e:er.append(str(e))); w=lambda ms=500:g.wait_for_timeout(ms)
    g.goto(H); w(); ck("one hit for opening",len(hits)==1 and hits[0]["p"]=="/k-spender/app"); print(hits[0])
    g.evaluate("S=sample();S.sample=false;S.groups[0].name='SECRETGROUP';save();go()"); [ (g.evaluate("t=>A.tab({id:t})",t),w(80)) for t in("exp","split","lent","home")]; g.evaluate("A.lendGroup({id:'g2'})"); w(); ck("moving around sends nothing",len(hits)==1)
    g.evaluate("(async()=>{installEvt={prompt:async()=>{}};await A.install()})()"); w(); ck("install event",hits[-1]["p"]=="k-spender-install" and hits[-1]["e"]=="true"); ck("no private data",not any("SECRET" in str(h) for h in hits))
    g.evaluate("ui.tab='more';go()"); w(); g.locator("#countMe").scroll_into_view_if_needed(); g.screenshot(path=shot_path("gc0.png")); g.locator("#countMe").uncheck(); w(); n=len(hits); g.reload(); w(); ck("own device left out",len(hits)==n); g.evaluate("ui.tab='more';go()"); ck("stays off",not g.is_checked("#countMe")); g.locator("#countMe").check(); g.reload(); w(); ck("back on",len(hits)==n+1)
    g.goto(H+"about/"); w(); ck("about",hits[-1]["p"]=="/k-spender/about"); g.locator(".go").first.click(); w(900); ck("open button, then app",[h["p"] for h in hits[-2:]]==["k-spender-open-app","/k-spender/app"])
    ck("no other sites contacted",not other); print(other[:3])
    d=b.new_context(); d.route("**/count.js",lambda r:r.abort()); q=d.new_page(); q.on("pageerror",lambda e:er.append(str(e))); d.route(H+"*",lambda r:route(r) if "count.js" not in r.request.url else r.abort()); q.goto(H); q.wait_for_timeout(400); ck("works when blocked",q.locator("#nav").count()==1); q.evaluate("(async()=>{installEvt={prompt:async()=>{}};await A.install()})()")
    e=b.new_page(); e.goto(APP); e.evaluate("ui.tab='more';go()"); ck("Claude copy has no counter",e.locator("#countMe").count()==0)
    print("ERR",er,"BAD",bad)
