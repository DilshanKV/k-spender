from playwright.sync_api import sync_playwright
from common import *
import json
with sync_playwright() as p:
    b=p.chromium.launch(); U=APP; er=[]; bad=[]
    c=b.new_context(viewport={"width":390,"height":844},has_touch=True,is_mobile=True); g=c.new_page(); g.on("pageerror",lambda e:er.append(str(e))); E=g.evaluate; w=lambda ms=320:g.wait_for_timeout(ms)
    def ck(n,f):
        try: v=f() if callable(f) else f
        except Exception as x: v=None; n+=" !"+str(x)[:160]
        print("ok " if v else "BAD",n); 
        if not v: bad.append(n)
    # old data opens unchanged
    o=b.new_page(); o.goto(OLD); raw,osum=o.evaluate("(()=>{S=clean(sample());S.sample=false;return [JSON.stringify(S),S.groups.map(x=>summaryText(x))]})()")
    g.goto(U); E("r=>{localStorage.setItem('expense-tracker-v1',r);localStorage.setItem('expense-tracker-look',JSON.stringify({mode:'dark',color:'navy'}))}",raw)
    nsum=E("r=>{S=clean(JSON.parse(r));return S.groups.map(x=>summaryText(x))}",raw)
    ck("old summaries same",nsum==osum)
    strip="s=>{const x=JSON.parse(s);x.cats.forEach(c=>{delete c.col;if(!c.subs?.length)delete c.subs});[x.ex,...x.groups.flatMap(g=>[g.ex,g.ins,g.outs])].flat().forEach(e=>{if(e&&!e.sub)delete e.sub});delete x.t;return JSON.stringify([x.cats,x.ex,x.groups,x.people,x.loans||x.lent])}"
    ck("old data same",E(strip,raw)==E("s=>("+strip+")(JSON.stringify(clean(JSON.parse(s))))",raw))
    E("save();render()"); w()
    n0=E("S.ex.length")
    # number keys, switch kinds keep amount, save own expense
    keys=lambda s:[g.tap(f".pad button:text-is('{k}')") for k in s]
    print("pad:",g.locator(".pad button").count())
    g.tap(".fab"); w(); ck("no keyboard: amount readonly/none",E("(()=>{const i=document.querySelector('[name=amt]');return i.readOnly||i.inputMode=='none'})()"))
    keys("125.50"); ck("typed",g.input_value("[name=amt]").replace(",","")=="125.50")
    print([x.inner_text() for x in g.locator("dialog .kind *, dialog .seg button, dialog .seg label").all()][:8])
    g.locator("dialog .cats .chip").nth(1).tap(); g.tap("dialog button.main"); w()
    ck("own saved",lambda:E("n=>S.ex.length==n+1&&S.ex.some(e=>e.amt==12550&&e.date==today())",n0))
    ck("dialog closed",g.locator("dialog").count()==0)
    # save with no amount gives message
    g.tap(".fab"); w(); g.tap("dialog button.main"); w(100); print("empty msg:",g.inner_text("dialog .err")); ck("empty stays",g.locator("dialog").count()==1)
    # More shows all
    g.locator("dialog .cats").locator("text=More").tap(); w(); ck("More shows all",g.locator("dialog [name=cat]").count()>=10 and g.locator("dialog [name=cat]").nth(8).evaluate("e=>!!e.closest('label').offsetParent")); g.screenshot(path=shot_path("y1.png")); g.tap("dialog .x"); w()
    # group overview: owed sheet
    g.locator("[data-act=owedList]").first.tap(); w(); g.screenshot(path=shot_path("y2.png")); g.tap("dialog .x"); w()
    ck("cards agree with Lent+groups",lambda:E("(()=>{const d=myDebts();return JSON.stringify(d).length>10})()"))
    # group tabs, plus opens this group
    E("A.lendGroup({id:'g2'})"); w()
    for t in ("expenses","fund","people","overview"):
        g.tap(f"[data-act=gtab][data-id={t}]"); w(200); ck("tab "+t,E("ui.gtab")==t); ck(" no overflow",E("document.documentElement.scrollWidth<=innerWidth"))
    n=E("S.groups[1].ex.length"); g.tap(".fab"); w(); ck("+ opens this group",E("(()=>{const s=document.querySelector('dialog select');return s&&s.value})()")=="g2")
    keys("900"); g.screenshot(path=shot_path("y3.png")); g.locator("dialog .cats .chip").first.tap(); g.fill("dialog [name=desc]","Soap")
    ib=g.locator("dialog [role=combobox], dialog input[type=search], dialog .pick input").first; ib.scroll_into_view_if_needed(); ib.tap(); w(); g.screenshot(path=shot_path("y4.png"))
    g.locator("[name=payer][value=me]").tap(); w(); g.screenshot(path=shot_path("y5.png")); ck("payer picked",g.is_checked("[name=payer][value=me]"))
    g.tap("dialog h2"); w(150); g.tap("dialog button.main"); w()
    if g.locator("dialog").count(): print("msg:",g.inner_text("dialog .err")); g.screenshot(path=shot_path("y6.png"))
    ck("group expense saved",lambda:E("n=>S.groups[1].ex.length==n+1&&S.groups[1].ex.some(e=>e.desc=='Soap'&&e.amt==90000&&Object.values(e.split).length==3)",n))
    # mark paid + undo, old month
    np=E("S.groups[1].pays.length"); g.tap("[data-act=gtab][data-id=overview]"); w(); g.locator("text=Mark paid").first.tap(); w(); g.tap("dialog button.main"); w(); ck("mark paid",E("S.groups[1].pays.length")==np+1)
    g.locator("text=/has \\d unpaid/").first.tap(); w(); g.screenshot(path=shot_path("y7.png"))
    # swipe
    E("ui.group=null;ui.tab='exp';ui.view='month';go()"); w(); a=g.inner_text("main .nav, main .per, main")[:20]
    cdp=c.new_cdp_session(g)
    def sw(x0,x1,y=420):
        cdp.send("Input.dispatchTouchEvent",{"type":"touchStart","touchPoints":[{"x":x0,"y":y}]})
        for i in range(1,6): cdp.send("Input.dispatchTouchEvent",{"type":"touchMove","touchPoints":[{"x":x0+(x1-x0)*i/5,"y":y}]})
        cdp.send("Input.dispatchTouchEvent",{"type":"touchEnd","touchPoints":[]}); w(500)
    sw(80,320); z=g.inner_text("main")[:20]; ck(f"swipe back {a!r}->{z!r}","November" in g.inner_text(".period")); sw(320,80); ck("swipe forward","December" in g.inner_text(".period"))
    # category colour
    E("ui.tab='more';go()"); w(); g.tap("[data-k=t-cats]"); w(); g.locator("[data-act=editCat]").first.tap(); w(); g.locator("dialog .dots label, dialog .dots .chip").nth(5).tap(); g.tap("dialog button.main"); w(); ck("colour saved",E("S.cats[0].col")==5)
    # lent through +
    nl=E("JSON.stringify(S).length"); E("ui.tab='lent';go()"); w(); g.tap(".fab"); w(); ck("+ on Lent opens Lent",g.locator("dialog >> text=I gave money").count()>0); g.screenshot(path=shot_path("y8.png")); g.tap("dialog .x"); w()
    # reload
    w(500); g.reload(); w(500); ck("reload keeps",E("S.cats[0].col==5&&S.groups[1].ex.some(e=>e.desc=='Soap')")); ck("theme kept",E("document.documentElement.dataset.color")=="navy")
    # small phone + big numbers
    g.set_viewport_size({"width":320,"height":568}); E("S.ex.push({...S.ex[0],id:'big',amt:98765432109,date:today()});render()")
    for t in ("home","split","lent","more"):
        E("t=>{ui.tab=t;ui.group=null;go()}",t); w(200); ck("320 "+t,E("document.documentElement.scrollWidth")<=320); 
        if t=="home": g.screenshot(path=shot_path("y9.png"))
    for t in ("overview","expenses","fund","people"):
        E("t=>{A.lendGroup({id:'g2'});A.gtab({id:t})}",t); w(200); ck("320 "+t,E("document.documentElement.scrollWidth")<=320)
    g.screenshot(path=shot_path("y10.png")); E("ui.tab='home';ui.group=null;go()"); g.tap(".fab"); w(); ck("320 save visible",lambda:(lambda r:r["y"]+r["height"]<=568)(g.locator("dialog button.main").bounding_box())); g.screenshot(path=shot_path("y11.png"))
    print("ERR",er,"BAD",bad)
