"""GIP 24개 홈페이지 품질 기준 30 — 자동 검사"""
import os, re, json, subprocess, time, sys
from playwright.sync_api import sync_playwright
os.chdir(os.environ.get('GIP_ROOT','/home/claude'))
# 2026-12-19: 패밀리 배너 칸 수 = gip-shared.js 의 FAM 목록 길이(12-18 32칸으로 확장, 맨 앞 'GIP 모멘텀' 안내 칸 제외). 24칸 고정 판정은 오탐.
def _famn():
    try:
        import re as _re
        src=open(os.path.join(os.environ.get('GIP_ROOT','/home/claude'),'baroapp-kr/shared/gip-shared.js'),encoding='utf-8').read()
        line=_re.search(r'var FAM = (\[\[.*?\]\]);',src).group(1)
        return line.count('["https://')
    except Exception: return 24
# 2026-12-20: 12-19 대표 지시로 하단 패밀리 상자(#gip-fambanner) 삭제 → 남은 오른쪽 세로 배너(#gbr) 칸 수로 판정(오탐 정리)
# 2026-12-24: 12-23 공통 보정(base100)이 멈춘 홈(삶의 신호)으로 가는 링크를 다른 홈에서 지움 → 레일은 FAMN-1 칸이 정상(오탐 정리)
FAMN=_famn()  # 모멘텀(성장) 안내 칸은 패밀리 칸 수에서 제외
REPOS=["globalinvestpartner-com","intelcore-kr","bizauto-co-kr","policyfund-co-kr","bojo24","kidsmoneyai-kr","newsengineai-com","matgimai-com","baroapp-kr","fingame-kr","gipax-kr","gipguard-kr","gip-reserve"]
port={r:8930+i for i,r in enumerate(REPOS)}
CANON={"gip":"https://globalinvestpartner.com/","intelcore":"https://intelcore.kr/","qlens":"https://intelcore.kr/qlens","bizauto":"https://bizauto.co.kr/","policy":"https://policyfund.co.kr/","bojo24":"https://bojo24.co.kr/","kids":"https://kidsmoneyai.com/","news":"https://newsengineai.com/","solo":"https://intelcore.kr/solo/","matgim":"https://matgimai.com/","baroapp":"https://baroapp.kr/","fingame":"https://www.fingame.kr/","aitx":"https://www.gipax.kr/"}
PAGES=[("gip","globalinvestpartner-com","index.html"),("intelcore","intelcore-kr","index.html"),("qlens","intelcore-kr","qlens.html"),("bizauto","bizauto-co-kr","index.html"),("policy","policyfund-co-kr","index.html"),("bojo24","bojo24","index.html"),("kids","kidsmoneyai-kr","index.html"),("news","newsengineai-com","index.html"),("solo","intelcore-kr","solo/index.html"),("matgim","matgimai-com","index.html"),("baroapp","baroapp-kr","index.html"),("fingame","fingame-kr","index.html"),("aitx","gipax-kr","index.html")]+[(k,"gipax-kr",k+".html") for k in "agentbuild agentops vibe saas d2c crew lens content creator niche reserve".split()]
for k in "agentbuild agentops vibe saas d2c crew lens content creator niche reserve".split(): CANON[k]="https://www.gipax.kr/"+k
# 2026-12-13 24개 홈 확정 구성에 맞춰 추가
PAGES+=[("meditour","gipax-kr","meditour.html"),("kbeauty","gipax-kr","kbeauty.html"),("dub","gipax-kr","dub.html"),("lifesignal","gipax-kr","lifesignal/index.html"),("guard","gipguard-kr","index.html"),("gipreserve","gip-reserve","index.html")]
CANON.update({"meditour":"https://www.gipax.kr/meditour","kbeauty":"https://www.gipax.kr/kbeauty","dub":"https://www.gipax.kr/dub","lifesignal":"https://www.gipax.kr/lifesignal/","guard":"https://gipguard.kr/","gipreserve":"https://chochanwoo7114-dot.github.io/gip-reserve/"})
FIN={"gip","intelcore","qlens","kids","fingame","baroapp","solo","reserve","news","gipreserve"}
CRIT=[
 (1,"제목 10~70자"),(2,"설명 50~160자"),(3,"키워드 10개"),(4,"공유 카드(og 제목·설명·이미지)"),(5,"대표 주소(canonical) 정확"),
 (6,"한국어 lang 지정"),(7,"모바일 viewport"),(8,"구조화 데이터(JSON-LD)"),(9,"파비콘"),(10,"홈 화면 아이콘(apple-touch-icon)"),
 (11,"H1 정확히 1개"),(12,"본문 바로가기 또는 main 영역"),(13,"모든 이미지 대체 텍스트"),(14,"중복 id 없음(화면 기준)"),(15,"자바스크립트 오류 0"),
 (16,"내부 파일 깨짐 0"),(17,"휴대폰(390px) 가로 넘침 없음"),(18,"PC(1280px) 가로 넘침 없음"),(19,"터치 영역 24px 이상"),(20,"내부 링크 깨짐 0"),
 (21,"상단 패밀리 띠 24곳"),(22,"보안(https) 링크만 사용"),(23,"마스터 허브 띠"),(24,"패밀리 배너 24곳"),(25,"박스 간격 2cm"),
 (26,"고객 문의 창"),(27,"입증 못할 최상급 표현 없음"),(28,"투자 관련 사이트 '투자 권유 아님' 고지"),(29,"운영사 표시(국회일보사·GIP)"),(30,"사이트맵·robots 등록"),
]
def main():
    ps=[subprocess.Popen(["python3","-m","http.server",str(p)],cwd=r,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) for r,p in port.items()]
    time.sleep(1.5); out={}
    try:
      with sync_playwright() as p:
        b=p.chromium.launch()
        for key,repo,f in PAGES:
            src=open(os.path.join(repo,f),encoding='utf-8').read(); R={}
            g=lambda pat:re.search(pat,src,re.I|re.S)
            t=(g(r'<title>(.*?)</title>') or [0,''])[1].strip(); R[1]=10<=len(t)<=70
            d=g(r'<meta name="description" content="([^"]*)"'); R[2]=bool(d) and 50<=len(d.group(1))<=160
            kw=g(r'<meta name="keywords" content="([^"]*)"'); R[3]=bool(kw) and len([x for x in kw.group(1).split(',') if x.strip()])==10
            R[4]=all(g(x) for x in [r'property="og:title"',r'property="og:description"',r'property="og:image"'])
            c=g(r'<link rel="canonical" href="([^"]*)"'); R[5]=bool(c) and c.group(1).rstrip('/')==CANON[key].rstrip('/')
            R[6]=bool(g(r'<html[^>]*lang="ko')); R[7]=bool(g(r'name="viewport"')); R[8]=bool(g(r'application/ld\+json'))
            R[9]=bool(g(r'rel="(?:shortcut )?icon"')); R[10]=bool(g(r'apple-touch-icon'))
            base=f"http://localhost:{port[repo]}/"
            errs=[];bad=[]
            res={}
            for W in (390,1280):
                pg=b.new_page(viewport={'width':W,'height':900})
                if W==390: pg.on('pageerror',lambda e:errs.append(str(e)[:120]))
                pg.on('response',lambda r:bad.append(r.url) if r.status>=400 and r.url.startswith('http://localhost') else None)
                pg.route('**/*',lambda x:x.continue_() if 'localhost' in x.request.url else (x.fulfill(path=os.path.join(os.environ.get('GIP_ROOT','/home/claude'),'baroapp-kr/shared/gip-shared.js'),headers={'Content-Type':'application/javascript'}) if 'baroapp.kr/shared/gip-shared.js' in x.request.url else x.abort()))
                pg.goto(base+f,wait_until='load');pg.wait_for_timeout(1900)
                res[W]=pg.evaluate("""()=>{const w=document.documentElement.clientWidth;
                 const vis=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0};
                 const ids={};document.querySelectorAll('[id]').forEach(e=>{ids[e.id]=(ids[e.id]||0)+1});
                 let tiny=0,tl=[];document.querySelectorAll('a,button,[role=button]').forEach(e=>{const r=e.getBoundingClientRect();const cs=getComputedStyle(e);if(r.width>0&&r.height>0&&r.height<24&&cs.display!=='inline'&&cs.visibility!=='hidden'&&!e.closest('p,li>p,td')&&!e.closest('[aria-hidden=true]')){tiny++;tl.push((e.textContent||'').trim().slice(0,12)+':'+Math.round(r.height))}});
                 const txt=document.body.innerText;
                 return {sw:document.documentElement.scrollWidth,w,h1:[...document.querySelectorAll('h1')].filter(vis).length,
                  skip:!!document.querySelector('main,[role=main],a[href^="#main"],a.skip'),
                  noalt:[...document.querySelectorAll('img')].filter(i=>!i.hasAttribute('alt')).length,
                  dup:Object.keys(ids).filter(k=>ids[k]>1).slice(0,5),tiny,tl:tl.slice(0,5),
                  fam:[...document.querySelectorAll('nav.gip-family > a')].map(a=>a.getAttribute('href')),
                  gmh:document.querySelectorAll('#gip-eco .ge-card').length===12,fb:[...document.querySelectorAll('#gip-fambanner li>a').length?document.querySelectorAll('#gip-fambanner li>a'):document.querySelectorAll('#gbr a')].filter(a=>!/gipax\.kr\/growth\//.test(a.href)&&!/GIP MOMENTUM/.test(a.textContent)).length,
                  g2c:document.querySelectorAll('.g2c-b').length,csd:!!document.querySelector('#customer-desk,.csd,[id^=csd]'),
                  sup:(txt.match(/(세계|국내|업계|아시아) ?최초|유일한 (플랫폼|서비스|시스템)/g)||[]),
                  disc:/투자 ?권유(가)? ?(아님|아닙니다|아니며|하지)/.test(document.body.textContent),
                  op:/국회일보사|Global Invest Partner|GIP/.test(txt),
                  http:[...document.querySelectorAll('a[href^="http://"],img[src^="http://"],script[src^="http://"],link[href^="http://"]')].map(e=>e.getAttribute('href')||e.getAttribute('src')).slice(0,3),
                  links:[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'))}}""")
                pg.close()
            m,pc=res[390],res[1280]
            R[11]=pc['h1']==1; R[12]=m['skip']; R[13]=m['noalt']==0; R[14]=len(m['dup'])==0
            R[15]=len(errs)==0; R[16]=len(set(bad))==0; R[17]=m['sw']<=m['w']; R[18]=pc['sw']<=pc['w']; R[19]=m['tiny']==0
            miss=[]; dd=os.path.dirname(os.path.join(repo,f))
            for h in set(m['links']):
                if re.match(r'^(https?:|mailto:|tel:|#|javascript:|data:|blob:|//|sms:)',h or ''): continue
                pth=h.split('#')[0].split('?')[0]
                if not pth: continue
                fp=os.path.normpath(os.path.join(repo,pth.lstrip('/')) if pth.startswith('/') else os.path.join(dd,pth))
                if not (os.path.exists(fp) or os.path.exists(fp+'.html') or os.path.exists(os.path.join(fp,'index.html'))): miss.append(h)
            R[20]=not miss
            R[21]=len(m['fam'])>=24
            R[22]=not m['http']
            R[23]=m['gmh']; R[24]=m['fb'] in (24,FAMN,FAMN-1); R[25]=m['g2c']>=2; R[26]=m['csd']
            R[27]=not m['sup']; R[28]=(key not in FIN) or m['disc']; R[29]=m['op']
            rb=os.path.join(repo,'robots.txt'); sm=os.path.join(repo,'sitemap.xml')
            loc=CANON[key].rstrip('/')
            R[30]=os.path.exists(rb) and 'sitemap' in open(rb).read().lower() and os.path.exists(sm) and (loc in open(sm).read() or loc+'/' in open(sm).read())
            fails={n:{1:t,2:(d.group(1)[:20] if d else None),11:pc['h1'],13:m['noalt'],14:m['dup'],15:errs[:2],16:sorted(set(bad))[:3],17:m['sw'],18:pc['sw'],19:m['tl'],20:miss[:4],21:len(m['fam']),22:m['http'],24:m['fb'],27:m['sup'],5:(c.group(1) if c else None)}.get(n,'') for n,v in R.items() if not v}
            out[key]={'pass':sum(R.values()),'fails':fails}
            print(f"{key:10} {sum(R.values())}/30", json.dumps(fails,ensure_ascii=False)[:300])
    finally:
        for q in ps:q.kill()
    json.dump({'criteria':CRIT,'result':out},open(os.environ.get('QA_OUT','qa30_result.json'),'w'),ensure_ascii=False,indent=1)
    tot=sum(v['pass'] for v in out.values()); print('TOTAL',tot,'/',30*len(out))
main()
