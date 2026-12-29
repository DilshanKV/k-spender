from playwright.sync_api import sync_playwright
from common import *
import json
with sync_playwright() as p:
    b=p.chromium.launch(); er=[]; bad=[]; i=[0]
    def ck(m,v): print("ok " if v else "BAD",m); v or bad.append(m)
    def app():
        c=b.new_context(viewport={"width":390,"height":844},has_touch=True,is_mobile=True,accept_downloads=True); g=c.new_page(); g.on("pageerror",lambda e:er.append(str(e))); g.goto(APP); return g
    w=lambda g:g.wait_for_timeout(350)
    def shot(g): w(g); g.screenshot(path=shot_path(f"gf{i[0]}.png")); i[0]+=1
    # phone A: Rafi
    A=app(); A.evaluate("S=sample();S.sample=false;S.people[0].name='Rafi';const c={id:'zz1',name:'Gas',icon:'🔥',col:3,subs:[]};S.cats.push(c);S.groups[1].ex[0].cat='zz1';S.groups[1].ex[0].inc=true;S.ex.push({id:'secret',amt:999,cat:'c0',date:today(),note:'PRIVATE'});S.loans=[{id:'l1',who:'p1',dir:'gave',amt:5000,date:today(),note:'LOANNOTE',due:null,off:false}];save();A.lendGroup({id:'g2'})"); w(A)
    A.tap("[data-act=share]"); shot(A)
    with A.expect_download() as d: A.tap("[data-s=file]")
    f=tmp("group.json"); d.value.save_as(f); print(d.value.suggested_filename); raw=open(f,encoding="utf-8").read(); ck("only this group",all(x not in raw for x in("PRIVATE","LOANNOTE","Sachini","Ella")))
    base=A.evaluate("(()=>{const b=balances(groupOf('g2'));return Object.fromEntries(Object.entries(b).map(([k,v])=>[nameOf(k),v.net]))})()")
    # phone B: Nimal
    B=app(); B.evaluate("S.people[0].name='Nimal';S.people.push({id:'x9',name:'KASUN'});save();ui.tab='split';go()"); shot(B)
    B.set_input_files("#file",f); shot(B); ck("guessed me",B.is_checked("[name=iam][value=p1]") if B.locator("[name=iam][value=p1]").count() else B.evaluate("document.querySelector('[name=iam]:checked').parentElement.innerText")=="Nimal"); B.tap("dialog button.main"); shot(B)
    net=lambda g,id="'g2'":g.evaluate("(()=>{const b=balances(groupOf(%s));return Object.fromEntries(Object.entries(b).map(([k,v])=>[nameOf(k),v.net]))})()"%id)
    n=net(B); print(base,n); ck("same balances",{k.lower():v for k,v in base.items()}=={k.lower():v for k,v in n.items()})
    ck("matched Kasun, new Rafi",B.evaluate("S.people.length")==3 and B.evaluate("groupOf('g2').members.includes('x9')&&groupOf('g2').members.includes('me')")); ck("category came",B.evaluate("S.cats.filter(c=>c.name=='Gas').length")==1 and B.evaluate("catOf(groupOf('g2').ex[0].cat).name")=="Gas"); ck("not in my expenses",B.evaluate("allEx().length")==0)
    ck("fund same",A.evaluate("JSON.stringify(viewOf(groupOf('g2')).fund.left)")==B.evaluate("JSON.stringify(viewOf(groupOf('g2')).fund.left)")); ck("valid after reload check",B.evaluate("JSON.stringify(clean(JSON.parse(JSON.stringify(S))).groups)===JSON.stringify(S.groups)"))
    # B adds an entry and sends back; A adds only what is new
    B.evaluate("const g=groupOf('g2');g.ex.push({id:'fromB',desc:'Milk from B',amt:3000,date:today(),payers:{me:3000},mode:'equal',split:Object.fromEntries(g.members.map(m=>[m,1])),cat:S.cats[0].id,inc:true,o:null});save()")
    fb=B.evaluate("groupFile(groupOf('g2'))"); open(tmp("b.json"),"w",encoding="utf-8",newline="\n").write(fb); A.evaluate("groupOf('g2').ex.push({id:'onlyA',desc:'Only A',amt:900,date:today(),payers:{me:900},mode:'equal',split:{me:1},cat:'c0',inc:false,o:null});save()"); na=A.evaluate("groupOf('g2').ex.length")
    A.set_input_files("#file",tmp("b.json")); shot(A); print(A.inner_text("dialog").replace("\n"," | ")[-420:]); A.tap("dialog button.main"); w(A)
    ck("added one",A.evaluate("groupOf('g2').ex.length")==na+1 and A.evaluate("Object.keys(groupOf('g2').ex.find(e=>e.id=='fromB').payers)[0]=='p1'") and A.evaluate("!groupOf('g2').ex.find(e=>e.id=='fromB').inc&&groupOf('g2').ex[0].inc")); ck("no new friends",A.evaluate("S.people.length")==4)
    # replace, both, undo
    A.set_input_files("#file",tmp("b.json")); w(A); A.locator("[name=how][value=replace]").tap(); A.tap("dialog button.main"); w(A); ck("replaced",not A.evaluate("groupOf('g2').ex.some(e=>e.id=='onlyA')") and A.evaluate("groupOf('g2').ex[0].inc")); A.tap("#toast button"); w(A); ck("undo",A.evaluate("groupOf('g2').ex.some(e=>e.id=='onlyA')"))
    k=A.evaluate("S.groups.length"); A.set_input_files("#file",tmp("b.json")); w(A); A.locator("[name=how][value=both]").tap(); A.tap("dialog button.main"); w(A); ck("both",A.evaluate("S.groups.length")==k+1 and "(copy)" in A.inner_text("main"))
    # not in it; needs a choice; other currency; broken; sample; full backup
    C=app(); C.set_input_files("#file",f); w(C); C.tap("dialog button.main"); w(C); ck("must choose","Pick which one" in C.inner_text("dialog .err")); C.locator("[name=iam][value='-']").tap(force=True); C.tap("dialog button.main"); shot(C); ck("viewer",not C.evaluate("groupOf('g2').members.includes('me')") and C.evaluate("groupOf('g2').members.length")==3); [ (C.evaluate("t=>{A.tab({id:t})}",t),w(C)) for t in("home","split","exp") ]
    D=app(); D.evaluate("S.cur='$';save()"); D.set_input_files("#file",f); w(D); ck("currency","Different currency" in D.inner_text("dialog")); D.tap("dialog button.main"); w(D); ck("not added",D.evaluate("S.groups.length")==0)
    o=json.loads(raw); o["group"]["ex"]="x"; open(tmp("bad.json"),"w",encoding="utf-8",newline="\n").write(json.dumps(o)); D.set_input_files("#file",tmp("bad.json")); w(D); print(D.inner_text("dialog h2")); D.tap("dialog .x"); w(D); o["group"]={"name":"<img src=x onerror=alert(1)>"}; open(tmp("bad.json"),"w",encoding="utf-8",newline="\n").write(json.dumps(o)); D.set_input_files("#file",tmp("bad.json")); w(D); ck("broken file","can’t be read" in D.inner_text("dialog")); D.tap("dialog .x"); w(D)
    F=app(); F.evaluate("S=sample();save();go()"); F.set_input_files("#file",f); w(F); ck("sample asks","sample data" in F.inner_text("dialog")); F.locator("dialog .actions button").last.tap(); w(F); w(F); ck("goes on","Which one is you" in F.inner_text("dialog") and not F.evaluate("S.sample")); F.tap("dialog .x"); w(F)
    open(tmp("full.json"),"w",encoding="utf-8",newline="\n").write(A.evaluate("JSON.stringify(S)")); F.set_input_files("#file",tmp("full.json")); w(F); ck("backup still works","Restore this backup" in F.inner_text("dialog"))
    print("ERR",er,"BAD",bad)
