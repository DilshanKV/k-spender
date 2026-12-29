from playwright.sync_api import sync_playwright
from common import *
with sync_playwright() as p:
    b=p.chromium.launch(); er=[]; n=0
    for W in (390,320):
        c=b.new_context(viewport={"width":W,"height":844},has_touch=True,is_mobile=True,device_scale_factor=2); g=c.new_page(); g.on("pageerror",lambda e:er.append(str(e))); g.goto(APP)
        g.add_style_tag(content="input[type=date]{min-width:210px!important}") # as wide as an iPhone makes it
        g.evaluate("S=sample();S.sample=false;ui.tab='lent';go()"); w=lambda:g.wait_for_timeout(300); w()
        def shot():
            global n
            n_=len(shots); g.screenshot(path=shot_path(f"t{n_}.png")); shots.append(n_)
            print(W,g.evaluate("[...document.querySelectorAll('dialog .datef')].map(e=>{const r=e.getBoundingClientRect();return [Math.round(r.left),Math.round(r.right),e.innerText.trim()]})"),"scroll",g.evaluate("(()=>{const d=document.querySelector('dialog');return d.scrollWidth-d.clientWidth})()"))
        shots=globals().setdefault("SH",[])
        g.tap("[data-k=gave]"); w(); shot(); [g.locator(".pad button").filter(has_text=k).first.tap() for k in "500"]; g.fill("[name=due]","2027-01-05"); assert "5 Jan 2027" in g.locator(".datef").nth(1).inner_text(); g.fill("[name=due]",""); assert "No date" in g.locator(".datef").nth(1).inner_text(); g.fill("[name=due]","2027-01-05")
        # saving uses the picked dates
        g.locator("dialog [type=search]").tap(); g.locator(".plist input").first.tap(); w(); shot(); g.tap("dialog button.main"); w(); assert g.locator("dialog").count()==0; assert g.evaluate("JSON.stringify(S).includes('2027-01-05')")
        g.evaluate("A.lendGroup({id:'g2'})"); g.tap(".fab"); w(); shot(); g.tap("dialog .x"); w()
        for s in ("[data-act=addIn]","text=Mark paid"): g.locator(s).first.tap(); w(); shot(); g.tap("dialog .x"); w()
    print("ERR",er)
