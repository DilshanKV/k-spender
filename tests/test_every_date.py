from playwright.sync_api import sync_playwright
from common import *
with sync_playwright() as p:
    b=p.chromium.launch(); er=[]; i=0
    def go(W,m,js):
        global i
        g=b.new_page(viewport={"width":W,"height":844}); g.on("pageerror",lambda e:er.append(str(e))); g.goto(APP)
        g.evaluate("m=>{S=fresh();const n=(d,a,c,t)=>S.ex.push({id:uid(),amt:a,cat:c,date:d,note:t,o:null});n(addD(today(),-1),50000,'c0','Lunch');n(addD(today(),-1),31000,'c0','Tea');n(addD(today(),-7),720000,'c5','Rent');setLook({mode:m,color:'black'});ui.tab='exp';go()}",m); g.evaluate(js); g.wait_for_timeout(300); g.screenshot(path=shot_path(f"al{i}.png"),full_page=True); i+=1; return g
    names=lambda g:[x.split("\n")[0] for x in g.locator(".pcard").all_inner_texts()]
    g=go(390,"dark","0"); n=names(g); print(len(n),n[:3],n[-5:],g.locator(".later").all_inner_texts())
    g.locator(".pcard.zero").nth(2).click(); g.wait_for_timeout(200); print(g.inner_text(".period"),"|",g.locator(".empty").inner_text(),"|",g.evaluate("ui.at")); at=g.evaluate("ui.at"); g.click(".fab"); g.wait_for_timeout(300); print("add date",g.evaluate("document.querySelector('dialog [name=date]').value")==at); g.click("dialog .x"); g.wait_for_timeout(300); g.click("[data-k=up]"); g.wait_for_timeout(200); print(g.evaluate("ui.view"))
    g=go(390,"dark","ui.view='year';render()"); print(names(g),g.locator(".later").count())
    g=go(390,"light","ui.view='week';render()"); print(names(g))
    g=go(390,"dark","ui.at='2026-02-10';render()"); print("empty past month",len(names(g)))
    g=go(390,"dark","ui.at='2027-02-10';render()"); print("future month",len(names(g)),names(g)[:2],g.locator(".later").count())
    g=go(390,"dark","ui.cat='c0';render()"); print("one category",names(g))
    g=go(1280,"dark","0"); print("ERR",er)
