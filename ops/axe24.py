import os,json,subprocess,time,sys
from playwright.sync_api import sync_playwright
os.chdir('/home/claude')
exec(open('work/qa30.py',encoding='utf-8').read().split('def main')[0])
AXE=open('/tmp/node_modules/axe-core/axe.min.js').read()
only=sys.argv[1:] 
ps=[subprocess.Popen(["python3","-m","http.server",str(p)],cwd=r,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) for r,p in port.items()];time.sleep(1.5)
agg={};per={}
try:
  with sync_playwright() as p:
    b=p.chromium.launch()
    for key,repo,f in PAGES:
        if only and key not in only: continue
        pg=b.new_page(viewport={'width':1280,'height':900});pg.route('**/*',lambda x:x.continue_() if 'localhost' in x.request.url else (x.fulfill(path='/home/claude/baroapp-kr/shared/gip-shared.js',headers={'Content-Type':'application/javascript'}) if 'baroapp.kr/shared/gip-shared.js' in x.request.url else x.abort()))
        pg.goto(f"http://localhost:{port[repo]}/{f}",wait_until='load');pg.wait_for_timeout(1500)
        pg.evaluate("async()=>{const H=document.documentElement.scrollHeight;for(let y=0;y<H;y+=innerHeight*0.8){document.documentElement.style.scrollBehavior='auto';scrollTo(0,y);await new Promise(r=>setTimeout(r,80));window.__gipContrastFix&&window.__gipContrastFix()}scrollTo(0,0)}")
        pg.wait_for_timeout(300)
        pg.evaluate(AXE)
        r=pg.evaluate("""async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa']},resultTypes:['violations']});return r.violations.map(v=>({id:v.id,impact:v.impact,n:v.nodes.length,t:v.nodes.slice(0,3).map(n=>n.target.join(' ')+' | '+(n.failureSummary||'').slice(0,110)),all:v.id==='color-contrast'?v.nodes.map(n=>{const d=(n.any[0]||{}).data||{};return {sel:n.target.join(' '),fg:d.fgColor,bg:d.bgColor,need:d.expectedContrastRatio}}):[]}))}""")
        per[key]=r
        for v in r: agg.setdefault(v['id'],[0,0,v['impact']]);agg[v['id']][0]+=v['n'];agg[v['id']][1]+=1
        print(key,[(v['id'],v['n']) for v in r])
        pg.close()
finally:
    for q in ps:q.kill()
json.dump(per,open('work/axe24.json','w'),ensure_ascii=False,indent=1)
print('AGG',sorted(agg.items(),key=lambda x:-x[1][0]))
