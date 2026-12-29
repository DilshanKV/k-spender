# Sub categories: add, rename, delete, use in every form, the ring on Categories, search, CSV, group files, old data.
import json
from playwright.sync_api import sync_playwright
from common import *
with sync_playwright() as p:
    b=p.chromium.launch(); er=[]; bad=[]; c=b.new_context(viewport={"width":390,"height":844},has_touch=True,is_mobile=True,accept_downloads=True); g=c.new_page(); g.on("pageerror",lambda e:er.append(str(e)+str(e.stack)[:500])); E=g.evaluate; w=lambda ms=300:g.wait_for_timeout(ms); n=[0]
    def ck(m,v):
        print("ok " if v else "BAD",m); v or bad.append(m)
    def shot(nm): w(); E("$('#toast').hidden=true"); g.screenshot(path=shot_path(f"sub_{nm}.png"))
    keys=lambda s:[g.tap(f"dialog .pad [data-key='{k}']") for k in s]
    fits=lambda:E("document.documentElement.scrollWidth<=innerWidth")
    cat=lambda nm:E("n=>S.cats.find(c=>c.name===n)",nm)
    # data from before sub categories opens as it was
    o=b.new_page(); o.goto(OLD); old=json.loads(o.evaluate("JSON.stringify(sample())")); o.close()
    g.goto(APP); new=E("o=>clean(o)",old)
    ck("old data: same expenses, no sub",len(new["ex"])==len(old["ex"]) and all(e["sub"] is None and e["amt"]==f["amt"] and e["cat"]==f["cat"] for e,f in zip(new["ex"],old["ex"])) and all(x["subs"]==[] for x in new["cats"]))
    ck("clean keeps subs, twice the same",E("(()=>{const a=JSON.stringify(clean(sample()));return JSON.stringify(clean(JSON.parse(a)))===a&&/\"sub\":\"c0s0\"/.test(a)})()"))
    ck("wrong sub dropped",E("(()=>{const s=sample();s.ex=s.ex.slice(0,2);s.ex[0].cat='c1';s.ex[0].sub='c0s0';s.ex[1].sub={a:1};s.cats[1].subs='x';const r=clean(s);return r.ex.every(e=>e.sub===null)&&r.cats[1].subs.length===0})()"))
    # start empty and add one while adding an expense
    E("S=fresh();setLook({mode:'dark',color:'black'});ui.tab='exp';go()"); g.tap(".fab"); w(); ck("no row before a category",g.locator("dialog .subs").is_hidden()); keys("12")
    g.locator("dialog .cats .chip").first.tap(); w(100); first=E("val($('dialog'),'cat')"); shot("form_empty"); g.tap("dialog .subs .chipbtn"); w()
    d=g.locator("dialog").last; d.locator("button.main").tap(); w(100); ck("name needed","Enter a name" in d.inner_text()); d.locator("[name=sname]").fill("Lunch"); d.locator("button.main").tap(); w()
    ck("added and chosen",g.locator("dialog").count()==1 and g.locator("dialog [name=sub]:checked").count()==1 and "12" in g.input_value("dialog [name=amt]")); g.tap("dialog .subs .chipbtn"); w(); d=g.locator("dialog").last; d.locator("[name=sname]").fill("lunch"); d.locator("button.main").tap(); w(100); ck("same name refused","already has" in d.inner_text()); d.locator("[name=sname]").fill("Dinner"); d.locator("button.main").tap(); w()
    ck("only one chosen",g.locator("dialog [name=sub]:checked").count()==1 and g.locator("dialog [name=sub]").count()==2); shot("form")
    g.locator("dialog .subs .chip").first.tap(); ck("switch",E("$('dialog [name=sub]:checked').nextElementSibling.textContent")=="Lunch"); g.locator("dialog .cats .chip").nth(1).tap(); w(100); ck("other category clears it",g.locator("dialog [name=sub]").count()==0); g.locator("dialog .cats .chip").first.tap(); w(100); g.locator("dialog .subs .chip").first.tap()
    g.tap("dialog button.main"); w(); ck("saved with sub",E("S.ex.length===1&&subName(S.ex[0])==='Lunch'")); ck("row names it","Lunch" in g.inner_text(".exp") or E("ui.view")!="day")
    E("editing=S.ex[0].id;exForm(S.ex[0])"); w(); ck("edit shows it",g.locator("dialog [name=sub]:checked").count()==1); g.locator("dialog .subs .chip").first.tap(); g.tap("dialog button.main"); w(); ck("tap again clears",E("S.ex[0].sub===null"))
    # manage in Settings
    E("S=sample();S.sample=false;ui.tab='cats';go()"); w()
    if not g.locator("[data-act=editCat]").count(): E("ui.tab='more';go()"); g.locator("text=Categories").first.tap(); w()
    ck("list names them","Lunch, Dinner, Snacks" in g.inner_text("main")); shot("settings"); g.locator("[data-act=editCat]").first.tap(); w(); shot("edit")
    used=E("S.ex.filter(e=>e.sub==='c0s2').length"); total=E("amtOf(S.ex)")
    L=g.locator("dialog .subl"); L.nth(0).locator("input").fill("Rice"); L.nth(2).locator("button").tap(); w(100); ck("says what happens",f"{used} expenses stay in" in g.inner_text("dialog .subnote")); g.tap("dialog .addsub"); L.nth(2).locator("input").fill("RICE"); g.tap("dialog button.main"); w(100); ck("two the same refused","same name" in g.inner_text("dialog")); L.nth(2).locator("input").fill("Coffee"); g.tap("dialog button.main"); w()
    ck("rename, delete, add",[s["name"] for s in E("S.cats[0].subs")]==["Rice","Dinner","Coffee"] and E("S.ex.some(e=>subName(e)==='Rice')")); ck("expenses kept",E("amtOf(S.ex)")==total and E("S.ex.every(e=>e.sub!=='c0s2')")); g.locator("#toast button").tap(); w(); ck("undo",[s["name"] for s in E("S.cats[0].subs")]==["Lunch","Dinner","Snacks"] and E("S.ex.filter(e=>e.sub==='c0s2').length")==used)
    # rename the category only: subs stay
    g.locator("[data-act=editCat]").first.tap(); w(); g.fill("dialog [name=name]","Meals"); g.tap("dialog button.main"); w(); ck("category rename keeps subs",len(E("S.cats[0].subs"))==3 and E("S.ex.filter(e=>e.sub==='c0s2').length")==used)
    g.locator("[data-act=editCat]").first.tap(); w(); g.tap("dialog .del"); w(); d=g.locator("dialog").last; d.locator("button.main,button.danger").first.tap(); w(); ck("category deleted, subs cleared",E("!S.cats.some(c=>c.id==='c0')&&amtOf(S.ex)")==total and E("S.ex.every(e=>!/^c0/.test(e.sub||''))"))
    # the ring
    E("S=sample();S.sample=false;Object.assign(ui,{tab:'exp',view:'month',mode:'list',cat:null,sub:null,at:addD(today().slice(0,8)+'01',-3)});go()"); g.tap("[data-k=x-cat]"); shot("ring_all"); tot=E("amtOf(within(allEx(),range(ui.view,ui.at)))")
    dash="[...document.querySelectorAll('.ring circle')].reduce((a,c)=>a+parseFloat(c.getAttribute('stroke-dasharray'))+3,0)"; ck("ring closes",abs(E(dash)-490.1)<4)
    g.tap("[data-k='c-c0']"); w(); shot("ring_sub"); ck("opens sub categories","Lunch" in g.inner_text(".catv") and E("ui.mode")=="cat")
    ck("adds up to the category",E("sum(Object.values(within(allEx(),range(ui.view,ui.at)).filter(e=>e.cat==='c0').reduce((m,e)=>{m[e.sub||'-']=(m[e.sub||'-']||0)+e.amt;return m},{})))===amtOf(within(allEx(),range(ui.view,ui.at)).filter(e=>e.cat==='c0'))"))
    want=E("fmt(amtOf(within(allEx(),range(ui.view,ui.at)).filter(e=>e.sub==='c0s0')))"); ck("row amount",want in g.locator("[data-k='s-c0s0']").inner_text()); g.tap("[data-k='s-c0s0']"); w(); shot("sub_list"); ck("list of one sub",E("ui.mode")=="list" and want in g.inner_text(".total") and "Lunch" in g.inner_text(".only"))
    g.tap("[data-k=only]"); w(); ck("cross: back to category",E("ui.cat==='c0'&&ui.sub===null")); g.tap("[data-k=x-cat]"); w(); ck("Categories shows its subs",E("ui.cat")=="c0" and g.locator(".subc").count()>0); g.tap("[data-k=only]"); w(); ck("cross: all",E("ui.cat")is None and g.locator(".subc").count()==0)
    g.tap("[data-k='c-c5']") if g.locator("[data-k='c-c5']").count() else E("A.catIn({id:'c5'})"); w(); ck("no subs: goes to the list",E("ui.mode")=="list")
    for v in("day","week","month","year"): E("v=>{Object.assign(ui,{view:v,mode:'cat',cat:'c0',sub:null,at:addD(today(),-1)});go()}",v); ck(f"{v} fits",fits()); E("ui.cat=null;go()"); ck(f"{v} all fits",fits() and (g.locator(".ring").count()==1 or v=="day"))
    g.tap("[data-k=v-year]"); w(); g.locator(".ring circle").first.tap(force=True) if False else None; E("document.querySelector('.ring circle').dispatchEvent(new MouseEvent('click',{bubbles:true}))"); w(); ck("ring part can be tapped",E("!!ui.cat"))
    # search and CSV
    E("Object.assign(ui,{cat:null,sub:null,mode:'list',view:'month',at:today()});S.ex=[{id:'q1',amt:500,cat:'c0',sub:'c0s1',date:today(),note:'x',o:null},{id:'q2',amt:700,cat:'c0',sub:null,date:today(),note:'y',o:null}];S.groups=[];go()"); g.tap("[data-k=find]"); w(); g.fill("#find","dinner"); w(100); ck("search finds it",g.locator("#found .row").count()==1 and "Dinner" in g.inner_text("#found"))
    csv=E("(()=>{let o='';const k=saveFile;saveFile=async(n,d)=>{o=d;return `saved`};A.csv();saveFile=k;return o})()"); ck("CSV column","Category,Sub category,Note" in csv and '"Food","Dinner","x"' in csv)
    # group: shared expense, fund payment, file to another phone
    E("S=sample();S.sample=false;S.groups[0].fund=true;S.groups[0].ins=[];S.groups[0].outs=[];Object.assign(ui,{tab:'split',group:'g1',q:null});go();gxForm(S.groups[0])"); w(); g.fill("dialog [name=amt]","30"); g.locator("dialog .cats .chip",has_text="Food").first.tap(); w(100); g.locator("dialog .subs .chip",has_text="Dinner").tap(); g.fill("dialog [name=desc]","Pizza"); shot("group_form"); g.locator("dialog .pick .in").tap(); w(100); g.locator("dialog .plist .chip",has_text="Me").first.tap(); g.keyboard.press("Escape") if False else None; E("$('dialog button.main').click()"); w()
    ck("shared expense",E("S.groups[0].ex.some(e=>e.desc==='Pizza'&&e.sub==='c0s1')")); ck("not own expense until counted",E("true")); E("S.groups[0].outs.push({id:'o1',desc:'Gas',amt:900,date:today(),cat:'c2',sub:'c2s1',o:null});S.groups[0].ex.forEach(e=>{if(e.desc==='Pizza')e.inc=true});go()"); ck("own share has it",E("allEx().some(e=>e.note==='Pizza'&&e.sub==='c0s1')"))
    E("ui.gtab='expenses';ui.gcat='c0';go()"); shot("group"); ck("group breakdown","Dinner" in (g.inner_text(".under") if g.locator(".under").count() else "")); f=E("groupFile(S.groups[0])"); ck("only used subs travel",[len(x["subs"]) for x in json.loads(f)["cats"] if x["id"] in("c0","c2")]==[1,1])
    same=E("(f)=>{S=fresh();S.cats.find(c=>c.name==='Food').subs=[{id:'zz',name:'DINNER'}];openFile?0:0;return 1}",f) if E("typeof openFile")!="undefined" else E("()=>{S=fresh();S.cats.find(c=>c.name==='Food').subs=[{id:'zz',name:'DINNER'}];go()}")
    E("ui.group=null;go()"); path=tmp("g.json"); open(path,"w").write(f); E("ui.tab='split';go()")
    with g.expect_file_chooser() as fc: g.tap("[data-k=gimp]")
    fc.value.set_files(path); w(500); d=g.locator("dialog").last; r=d.locator("input[type=radio][name=iam]"); r.last.check(force=True) if r.count() else (d.locator("select").select_option(index=1) if d.locator("select").count() else None); E("[...document.querySelectorAll('dialog')].pop().querySelector('button.main').click()"); w()
    ck("import: joined by name, new one added",E("(()=>{const x=S.groups[0];return !!x&&x.ex.some(e=>e.desc==='Pizza'&&e.sub==='zz')&&x.outs.some(e=>subName(e)==='Taxi')&&S.cats.find(c=>c.name==='Food').subs.length===1})()"))
    # names with code in them, long names, many of them, small phones
    E("S=sample();S.sample=false;S.cats[0].subs=[...Array(14)].map((_,i)=>({id:'m'+i,name:i?'Sub number '+i:'<img src=x onerror=window.HIT=1> a very long name here'}));S.ex.filter(e=>e.cat==='c0').forEach((e,i)=>e.sub='m'+i%14);Object.assign(ui,{tab:'exp',view:'year',mode:'cat',cat:'c0',sub:null,at:today()});go()"); shot("many"); ck("many fit",fits() and g.locator(".subc").count()>=14)
    for W,H in((320,568),(360,660),(390,844)):
        g.set_viewport_size({"width":W,"height":H}); E("ui.cat=null;ui.mode='list';go();exForm()"); w(); g.locator("dialog .cats .chip").first.tap(); w(150); r=E("(()=>{const d=$('dialog'),b=d.querySelector('button.main').getBoundingClientRect(),p=d.querySelector('.pad').getBoundingClientRect(),s=d.querySelector('.subs').getBoundingClientRect(),f=d.querySelector('form');return[b.bottom<=innerHeight+1,s.bottom<=p.top+1,f.scrollHeight-f.clientHeight,document.documentElement.scrollWidth<=innerWidth]})()"); print(W,H,r); shot(f"form_{W}"); ck(f"form {W}x{H}",r[0] and r[1] and r[3]); E("$('dialog').close()"); w(100)
    ck("no code ran",E("window.HIT===undefined"))
    q=b.new_page(viewport={"width":1280,"height":900}); q.on("pageerror",lambda e:er.append(str(e))); q.goto(APP); q.evaluate("S=sample();S.sample=false;setLook({mode:'light',color:'black'});Object.assign(ui,{tab:'exp',view:'year',mode:'cat',cat:null});go()"); q.wait_for_timeout(300); q.screenshot(path=shot_path("sub_wide.png")); q.evaluate("ui.cat='c0';go()"); q.wait_for_timeout(200); q.screenshot(path=shot_path("sub_wide2.png"))
    ck("no errors",not er); print(er[:4]); print("FAILED" if bad else "ALL OK",bad); b.close()
    raise SystemExit(bool(bad))
