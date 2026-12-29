from playwright.sync_api import sync_playwright
from common import *
with sync_playwright() as p:
    b=p.chromium.launch(); er=[]; bad=[]; c=b.new_context(viewport={"width":390,"height":844},has_touch=True,is_mobile=True); g=c.new_page(); g.on("pageerror",lambda e:er.append(str(e))); E=g.evaluate; w=lambda ms=300:g.wait_for_timeout(ms); n=[0]
    def ck(m,v):
        print("ok " if v else "BAD",m); v or bad.append(m)
    def shot(): w(); E("$('#toast').hidden=true"); g.screenshot(path=shot_path(f"e{n[0]}.png")); n[0]+=1
    txt=lambda s=".exp":g.inner_text(s)
    g.goto(APP); shot()
    E("S=sample();S.sample=false;setLook({mode:'dark',color:'black'});go()"); g.screenshot(path=shot_path("e_full.png"),full_page=True); shot()
    ck("home shows 3 last",g.locator("main [data-k^='e-']").count()==3); ck("home total = month",E("fmt(amtOf(within(allEx(),range('month',today()))))") in g.inner_text(".total"))
    g.tap("[data-k=t-exp]"); shot(); ck("month cards sum",E("(()=>{const l=within(allEx(),range('month',today()));return document.querySelectorAll('.pcard').length===gap(...range('month',today()))+1&&document.querySelectorAll('.pcard:not(.zero)').length===new Set(l.map(e=>e.date)).size})()"))
    g.tap("[data-k=v-year]"); shot(); ck("year: 12 months",g.locator(".pcard").count()==12 and g.locator(".pcard:not(.zero)").count()==E("new Set(within(allEx(),range('year',today())).map(e=>e.date.slice(0,7))).size"))
    m=g.locator(".pcard").nth(1); nm=m.locator("strong").first.inner_text(); amt=m.locator("strong").last.inner_text(); m.tap(); w(); ck(f"month {nm} {amt}",nm in txt() and amt in g.inner_text(".total") and "Back to" in txt()); 
    d=g.locator(".pcard").first; amt=d.locator("strong").last.inner_text(); d.tap(); shot(); ck("day total",amt in g.inner_text(".total") and E("ui.view")=="day" and g.locator(".cards .row").count()>0)
    # add, edit, delete on that day
    day=E("ui.at"); g.tap(".fab"); w(); [g.tap(f".pad [data-key='{k}']") for k in "77"]; g.locator("dialog .cats .chip").nth(1).tap(); g.fill("dialog [name=note]","Test bus"); g.tap("dialog button.main"); w()
    ck("added to that day",E("d=>S.ex.some(e=>e.note=='Test bus'&&e.date==d&&e.amt==7700)",day) and "Test bus" in txt() and E("ui.view")=="day")
    g.locator(".cards >> text=Test bus").tap(); w(); g.fill("dialog [name=note]","Test train"); g.tap("dialog button.main"); w(); ck("edited","Test train" in txt())
    g.locator(".cards >> text=Test train").tap(); w(); g.tap("dialog .del"); w(); 
    if g.locator("dialog").count(): g.locator("dialog").last.locator("button.main,button.danger").first.tap(); w()
    ck("deleted","Test train" not in txt() and not E("S.ex.some(e=>e.note=='Test train')"))
    g.tap("[data-k=up]"); w(); ck("back to month",E("ui.view")=="month" and nm in txt()); g.tap("[data-k=up]"); w(); ck("back to year",E("ui.view")=="year" and g.locator("[data-k=up]").count()==0)
    g.tap("[data-k=x-chart]"); shot(); g.locator(".col").nth(10).tap(); w(); ck("bar opens month, still chart",E("ui.view+ui.mode")=="monthchart"); shot()
    g.tap("[data-k=v-year]"); g.tap("[data-k=x-cat]"); shot(); g.locator(".cat").first.tap(); shot(); ck("category in list",E("ui.mode=='list'&&!!ui.cat") and "Only" in txt())
    s=E("(()=>{const l=within(allEx().filter(e=>e.cat===ui.cat),range('year',ui.at));return fmt(amtOf(l))})()"); ck("filter total",s in g.inner_text(".total")); g.tap("[data-k=only]"); w(); ck("filter off",E("ui.cat")is None)
    for v in("day","week","month","year"):
        for x in("list","chart","cat"): g.tap(f"[data-k=v-{v}]"); g.tap(f"[data-k=x-{x}]"); w(60); ck(f"{v}/{x} fits",E("document.documentElement.scrollWidth<=innerWidth"))
    g.tap("[data-k=x-list]"); g.tap("[data-k=find]"); w(); g.fill("#find","kottu"); w(100); shot(); ck("search",g.locator("#found .row").count()==E("allEx().filter(e=>/kottu/i.test(e.note||'')).length")); g.locator("#found .row").first.tap(); w(); ck("result opens",g.locator("dialog").count()==1); g.tap("dialog .x"); w(); g.fill("#find","<b>zzz"); w(80); ck("none found","Nothing found" in g.inner_text("#found")); g.tap("[data-act=find]"); w()
    # swipe
    g.tap("[data-k=v-month]"); at=E("ui.at.slice(0,7)"); cdp=c.new_cdp_session(g)
    def sw(a,z,y=600):
        cdp.send("Input.dispatchTouchEvent",{"type":"touchStart","touchPoints":[{"x":a,"y":y}]}); [cdp.send("Input.dispatchTouchEvent",{"type":"touchMove","touchPoints":[{"x":a+(z-a)*i/5,"y":y}]}) for i in range(1,6)]; cdp.send("Input.dispatchTouchEvent",{"type":"touchEnd","touchPoints":[]}); w(450)
    sw(80,320); ck("swipe",E("ui.at.slice(0,7)")<at)
    # home links
    g.tap("[data-k=t-home]"); w(); ck("7 bars, no categories",g.locator(".col").count()==7 and g.locator("main .leg").count()==0); g.locator(".col").nth(4).tap(); w(); ck("home bar",E("ui.tab+ui.view+ui.trail")=="expdaymonth"); g.tap("[data-k=t-home]"); w(); g.locator("[data-k^='hg-']").first.tap(); w(); ck("home group",E("ui.tab=='split'&&!!ui.group")); g.tap("[data-k=t-home]"); w(); g.tap("[data-k=gear]"); shot(); ck("settings","Theme" in g.inner_text("main")); g.tap(".iconb.phone"); w(); ck("settings back",E("ui.tab")=="home")
    E("S.ex=[];S.groups.forEach(g=>{g.ex.forEach(e=>e.inc=0);(g.ins||[]).forEach(e=>e.inc=0)});go()"); shot()
    g.set_viewport_size({"width":320,"height":640}); E("S=sample();S.sample=false;S.ex[0].amt=98765432109;S.ex[0].date=today();go()"); shot(); ck("320 home",E("document.documentElement.scrollWidth<=innerWidth")); g.tap("[data-k=t-exp]"); shot(); ck("320 exp",E("document.documentElement.scrollWidth<=innerWidth"))
    q=b.new_page(viewport={"width":1280,"height":900}); q.on("pageerror",lambda e:er.append(str(e))); q.goto(APP)
    for i,(look,js) in enumerate((("light","go()"),("light","ui.tab='exp';go()"),("dark","ui.tab='exp';ui.view='year';ui.mode='chart';go()"))): q.evaluate("S=sample();S.sample=false;setLook({mode:'%s',color:'%s'});%s"%(look,"black" if i<2 else "navy",js)); q.wait_for_timeout(300); q.screenshot(path=shot_path(f"ed{i}.png"))
    print("shots",n[0],"ERR",er,"BAD",bad)
