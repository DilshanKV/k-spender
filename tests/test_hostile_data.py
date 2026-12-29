from playwright.sync_api import sync_playwright
from common import *
import json,re
P='"><img src=x onerror="window.PWN=(window.PWN||0)+1">\'`${1}<svg onload=window.PWN=9>'
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={"width":390,"height":844}); er=[]; ext=[]; g.on("pageerror",lambda e:er.append(str(e)[:200])); g.on("request",lambda r:ext.append(r.url) if r.url.startswith("http") else None)
    g.goto(APP)
    raw=json.loads(g.evaluate("(()=>{const s=sample();s.sample=false;s.curs=[{sym:'$',rate:300}];s.ex=s.ex.slice(-40);s.loans=s.loans||[];return JSON.stringify(s)})()"))
    raw["ex"][0]["o"]={"cur":"$","amt":100,"rate":300}
    # put the hostile text in every string that is not a date or a mode, ids included (same id -> same text)
    keep={"equal","exact","shares","gave","got"}; ids={}
    def idm(x): return ids.setdefault(x,x+P) if x!="me" else x
    known=set()
    def coll(o):
        if isinstance(o,dict):
            if isinstance(o.get("id"),str): known.add(o["id"])
            [coll(v) for v in o.values()]
        elif isinstance(o,list): [coll(v) for v in o]
    coll(raw)
    def walk(o,idmode):
        if isinstance(o,dict): return {(idm(k) if idmode and k in known else k):walk(v,idmode) for k,v in o.items()}
        if isinstance(o,list): return [walk(v,idmode) for v in o]
        if isinstance(o,str):
            if o in keep or re.match(r"^\d{4}-\d\d",o): return o
            if o in known: return idm(o) if idmode else o
            return P
        return o
    for mode in (False,True):
        ids.clear(); er.clear(); bad=walk(raw,mode); ok=g.evaluate("r=>{const c=clean(r);if(!c)return false;S=c;save();ui.group=null;go();return [S.ex.length,S.groups.length,S.people.length]}",bad); print("ids too" if mode else "texts",ok)
        g.evaluate("""async()=>{const nap=()=>new Promise(r=>setTimeout(r,25)),shut=()=>document.querySelectorAll('dialog').forEach(d=>d.close());
          for(const t of['home','exp','split','lent','more','cats','friends']){ui.tab=t;ui.group=ui.lend=null;go();await nap()}
          for(const v of['day','week','month','year'])for(const m of['list','chart','cat']){Object.assign(ui,{tab:'exp',view:v,mode:m});go();await nap()}
          ui.q='img';go();await nap();ui.q=null;
          for(const x of S.groups){ui.tab='split';ui.group=x.id;for(const k in GT){ui.gtab=k;go();await nap()}
            for(const s of document.querySelectorAll('main [data-act]')){if(['wipe','sample'].includes(s.dataset.act)||!s.isConnected)continue;try{s.click()}catch{}await nap();shut()}}
          for(const t of['home','exp','lent','more','cats','friends']){ui.tab=t;ui.group=ui.lend=null;go();for(const s of [...document.querySelectorAll('main [data-act]')].slice(0,60)){if(['wipe','sample','restore','backup','csv'].includes(s.dataset.act)||!s.isConnected)continue;try{s.click()}catch{}await nap();shut();if(ui.tab!==t){ui.tab=t;ui.group=ui.lend=null;go()}}}}""")
        print("  code ran:",g.evaluate("window.PWN||0"),"stray images:",g.evaluate("document.querySelectorAll('main img[src=x],dialog img[src=x]').length"),"errors:",sorted(set(er))[:4])
    print("outside requests:",[u for u in ext if "x"!=u][:5])
    # prototype tricks and odd files
    for t in ('{"__proto__":{"PWNED":1},"cats":[],"ex":[],"people":[],"groups":[]}','[]','null','{"cats":[{"id":"__proto__","name":"a"}],"ex":[{"id":"1","amt":5,"cat":"__proto__","date":"2026-01-01"}],"people":[{"id":"__proto__","name":"z"}],"groups":[{"id":"g","name":"g","members":["me","__proto__"],"who":{"__proto__":{"0":false,"2026-01":true}},"ex":[],"pays":[],"ins":[],"outs":[]}]}'):
        print(g.evaluate("t=>{try{const c=clean(JSON.parse(t));if(c){S=c;ui.tab='split';ui.group=c.groups[0]?.id||null;go()}return [!!c,({}).PWNED||0,'0' in {},document.querySelector('main').innerText.length>0]}catch(e){return 'throws '+e.message}}",t))
