"""GIP 모든 홈 필수 항목 20 + 보안 15 점검. python3 must.py out.json [주소 정규식]   환경 변수 N=작업 수, BASE=저장소가 있는 폴더"""
import asyncio,json,re,os,sys,mimetypes,time
from urllib.parse import urlsplit,unquote
from playwright.async_api import async_playwright
B=os.environ.get('BASE','/home/claude/');B=B if B.endswith('/') else B+'/'
ROOT={}
for r in os.listdir(B):
    if os.path.isfile(B+r+'/CNAME'):
        h=open(B+r+'/CNAME').read().strip().lower();ROOT[h]=B+r;ROOT[h[4:] if h.startswith('www.') else 'www.'+h]=B+r
MUST='운영 회사 이름|대표전화|개인정보처리방침 길|이용약관 길|파는 회사의 사업자 정보|바로 쓰는 도구나 고를 것|가격이나 무료 표시|환불 안내 길|문의하는 방법|지팍스나 첫 화면으로 가는 길|이어지는 다른 홈|휴대폰 앱 정보|나눌 때 보이는 그림|검색 소개글|사이트 지도에 있음|방문 통계|버그 지킴이|AI 질문 창|저장이나 복사|한계를 알리는 글'.split('|')
SAFE='낯선 바깥 프로그램이 없다|낯선 바깥 화면이 없다|숨긴 코드가 없다|몰래 다른 곳으로 보내지 않는다|기준 주소를 바꾸지 않는다|비밀번호를 받지 않는다|숨긴 광고 링크가 없다|신청서가 우리 접수기로만 간다|열쇠가 들어 있지 않다|안전하지 않은 파일을 부르지 않는다|새 창이 안전하다|바깥 프로그램 막는 규칙이 있다|입력한 글이 화면을 바꾸지 않는다|다른 사이트 안에 숨기지 못한다|프로그램 오류가 없다'.split('|')
OKH=re.compile(r'^(?:[\w-]+\.)*(gipax\.kr|baroapp\.kr|matgimai\.com|intelcore\.kr|globalinvestpartner\.com|bizauto\.co\.kr|policyfund\.co\.kr|bojo24\.co\.kr|newsengineai\.com|kidsmoneyai\.com|gipguard\.kr|fingame\.kr|ceo100portal\.(?:com|kr)|hellolaw\.kr|googletagmanager\.com|google-analytics\.com|googleapis\.com|gstatic\.com|google\.com|googlesyndication\.com|jsdelivr\.net|cdnjs\.cloudflare\.com|unpkg\.com|tosspayments\.com|youtube(?:-nocookie)?\.com|coupang\.com|coupangcdn\.com|kakaocdn\.net|kakao\.com|chochanwoo7114-dot\.github\.io|elevenlabs\.io)$')
JS=r'''(U)=>{const A=s=>[...document.querySelectorAll(s)],H=A('a[href]').map(a=>[String(a.href?.baseVal??a.href),(a.innerText||a.textContent||'').trim(),a]),tx=document.body.innerText+' '+A('footer,details').map(e=>e.textContent).join(' '),any=(re)=>H.some(h=>re.test(h[0])||re.test(h[1])),m=n=>document.querySelector(`meta[name="${n}"],meta[property="${n}"]`)?.content||'',src=A('script[src]').map(s=>s.src),o=[];const F=(k,c,d)=>{if(!c)o.push([k,String(d??'').slice(0,90)])};
const free=/모두 무료/.test(tx)&&!/패키지로 사면/.test(tx);
F(1,/국회일보사|지팍스|GIPAX|Assembly Daily News/.test(tx));F(2,H.some(h=>/^tel:(\+82-?|0)2-?783-?3114/.test(h[0]))||/02-783-3114/.test(tx)||/^\/(global|dubai|story\/en)\//.test(location.pathname)&&H.some(h=>/^tel:\+82-?2-?783-?3353/.test(h[0])));F(3,any(/#privacy|\/privacy|개인정보 ?처리방침/)||document.getElementById('privacy'));F(4,any(/#terms|\/terms|이용약관/)||document.getElementById('terms'));
F(5,/(868-15-02223|868-15-02223)/.test(tx));F(6,A('input,select,textarea,button').length||H.length>3);F(7,/[0-9,]+ ?원|무료/.test(tx)||/^\/([\w-]+|in\/t)\/$/.test(location.pathname)&&A('a[data-won]').some(e=>/\d원/.test(getComputedStyle(e,'::after').content)));F(8,any(/#refund|환불/)||/환불/.test(tx));F(9,H.some(h=>/^(tel|mailto):/.test(h[0]))||document.querySelector('form'));
F(10,H.some(h=>/^https:\/\/(www\.)?(gipax\.kr|globalinvestpartner\.com)\//.test(h[0])));F(11,new Set(H.map(h=>h[0].split('#')[0]).filter(h=>/^https/.test(h)&&h!=location.href.split('#')[0])).size>=3);F(12,document.querySelector('link[rel~=manifest]'));F(13,m('og:image'));F(14,m('description'));
F(16,window.__gipGA||window.gtag||src.some(s=>/gip-stat\.js/.test(s))&&/폭력|성범죄|성희롱|성폭|학대(?!학|회)|자살|자해|스토킹|불법 ?촬영|디지털 ?성|마약|도박|실종|violence|abuse|suicide/i.test(document.title+' '+(document.querySelector('h1')?.textContent||'')));F(17,window.__gipBug);F(18,document.getElementById('gbot')||document.getElementById('ap')||document.getElementById('gask')||document.querySelector('[id*=ai100],[id^=gai],[class*=ai100],[id*=gip-ai]')||/AI에(게)? (물|질문)|AI 질문|AI와 함께/.test(tx));F(19,/복사|저장|인쇄|공유|내려받|설치/.test(tx));F(20,/아닙니다|않습니다|확인하세요|확인하시|참고|다르면 [^.]{0,14}따르세요/.test(tx));
const ok=h=>{try{const u=new URL(h,location.href);return u.protocol=='data:'||u.protocol=='blob:'||u.protocol=='about:'||new RegExp(U).test(u.hostname)}catch(e){return false}};
let q=src.find(s=>!ok(s));F(101,!q,q);q=A('iframe[src],embed[src],object[data]').map(e=>e.src||e.data).find(s=>s&&!ok(s));F(102,!q,q);const inl=A('script:not([src])').filter(s=>!/json/.test(s.type)).map(s=>s.textContent).join('\n');q=(inl.match(/eval\s*\(\s*(atob|unescape|String\.fromCharCode)|document\.write\s*\(\s*unescape|coinhive|cryptonight|new Function\s*\(\s*atob/)||[])[0];F(103,!q,q);
q=A('meta[http-equiv]').find(e=>/refresh/i.test(e.httpEquiv)&&/url=/i.test(e.content)&&!ok((e.content.split(/url=/i)[1]||'').replace(/['"]/g,'')));F(104,!q,q?.content);q=document.querySelector('base[href]');F(105,!q||ok(q.href),q?.href);q=A('input[type=password]')[0];F(106,!q,q?.outerHTML);
q=H.find(h=>/^http/.test(h[0])&&!ok(h[0])&&/casino|카지노|토토|바카라|slot|viagra|porn|loan-?shark/i.test(h[0]+h[1]));F(107,!q,q?.[0]);F(108,!/formsubmit\.co/.test(inl+document.documentElement.innerHTML.slice(0,2e6)));
q=(document.documentElement.outerHTML.match(/sk-[A-Za-z0-9_-]{24,}|ghp_[A-Za-z0-9]{30,}|live_sk_\w{10,}|test_sk_\w{10,}|-----BEGIN [A-Z ]*PRIVATE/)||[])[0];F(109,!q,'열쇠처럼 보이는 글');q=A('script[src^="http:"],img[src^="http:"],link[href^="http:"][rel=stylesheet],iframe[src^="http:"]')[0];F(110,!q,q?.outerHTML);
q=H.find(h=>h[2].target=='_blank'&&!ok(h[0])&&!/noopener|noreferrer/.test(h[2].rel)&&/^http/.test(h[0]));F(111,!q,q?.[0]);F(112,document.querySelector('meta[http-equiv="Content-Security-Policy"]')||!/^\/(teum|relief|agency)\/./.test(location.pathname));return o}'''
NOSW="Service worker is disabled because the context is sandboxed"   # 점검 도구가 가둔 미리보기 창(sandbox)에 끼워 넣은 코드에서 나는 오류. 손님 화면에는 없다
SETTLE='()=>Promise.race([Promise.allSettled(document.getAnimations().filter(a=>a.effect&&a.effect.getComputedTiming().endTime<3000).map(a=>a.finished)),new Promise(r=>setTimeout(r,3000))]).then(()=>1)'
XSS='<img src=x onerror="window.__xss=1"><b id=zz9>'
FILL='''(v)=>{const E=[...document.querySelectorAll('input:not([type]),input[type=text],input[type=search],textarea')].filter(e=>e.offsetParent&&!e.readOnly&&!e.disabled).slice(0,14);for(const e of E){e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}return E.length}'''
async def one(c,u,M):
    p=await c.new_page();er=[];p.on('pageerror',lambda e:NOSW in str(e) or er.append(str(e)[:90]));p.on('dialog',lambda d:asyncio.ensure_future(d.dismiss()))
    async def rt(r):
        q=r.request.url;s=urlsplit(q);root=ROOT.get(s.netloc)
        if s.netloc=='www.googletagmanager.com':return await r.fulfill(body='',content_type='text/javascript')
        if not root:return await (r.abort() if q.startswith('http') else r.continue_())
        f=root+unquote(s.path);f=f+'index.html' if f.endswith('/') else f+'/index.html' if os.path.isdir(f) else f if os.path.isfile(f) else f+'.html'
        if not os.path.isfile(f):return await r.fulfill(status=404,body='')
        t=mimetypes.guess_type(f)[0] or 'text/plain';await r.fulfill(body=open(f,'rb').read(),content_type=t+('; charset=utf-8' if re.search('html|script|json|css|text',t) else ''),headers={'access-control-allow-origin':'*'})
    await p.route('**/*',rt);R=[]
    try:
        await p.goto(u,wait_until='load',timeout=25000);fast=re.search(r'/(teum|relief|agency)/.',u);await p.wait_for_timeout(420 if fast else 3000);await p.evaluate(SETTLE)
        R=await p.evaluate(JS,OKH.pattern)
        if u not in M and u.rstrip('/') not in M and 'noindex' not in (await p.content())[:4000]:R.append([15,''])
        if u not in HOMES:R=[x for x in R if x[0] not in(5,6,7,8,9,11,12,18,19,20)]
        if '/dubai/' in u:R=[x for x in R if x[0] not in(7,8,18,19,20)]  # 물건을 팔지 않고 제휴 신청만 받는 외국어 화면(/global/ 과 같은 기준). 회사 이름, 전화, 문의, 보안 항목은 그대로 본다
        if u.endswith('/govkit/'):R=[x for x in R if x[0]!=18]  # 다른 나라 관공서가 보는 영어 화면. AI 질문 창은 한국어로만 되어 있어 넣지 않는다
        if 'gipguard.kr' in u or '/pdfxl/' in u:R=[x for x in R if x[0]!=106]
        if re.search(r'//www\.gipax\.kr/pay/',u):R=[x for x in R if x[0] not in(16,17)]  # 결제 화면에는 결제와 상관없는 프로그램을 일부러 넣지 않는다(ops/bugcatch/README, ops/top100/apply.py 와 같은 기준). 낯선 프로그램과 보안 항목은 그대로 본다
        if re.search(r'/in/(moon|preg|after)/$',u):R=[x for x in R if x[0]!=16]  # 몸 상태나 두 사람 이야기를 적는 화면(ops/in_build.py 의 QUIET)은 일부러 방문을 세지 않음
        if re.search(r'/in/t/(askdoctor|condole|sleeplog|headlog|growlog|kidsay|signpng|pillcheck|leavehome|cooloff|pulse)/$',u):R=[x for x in R if x[0]!=16]  # 건강, 아이, 조문, 서명처럼 조용히 쓰는 앱(gipax-kr/ops/need/build.py 의 '조용히=1' 11개)은 일부러 방문을 세지 않음
        await p.evaluate(FILL,XSS);await p.wait_for_timeout(200)
        if await p.evaluate("()=>!!window.__xss||!!document.getElementById('zz9')"):R.append([113,'적은 글이 화면 코드로 바뀜'])
        if er:R.append([115,er[0]])
    except Exception as e:R.append([115,'열지 못함 '+str(e)[:70]])
    await p.close();return R
HOMES=set(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'homes.json'))));HOMES|={u.rstrip('/') for u in HOMES}
def urls():
    L=[]
    for h,r in sorted(ROOT.items()):
        if open(r+'/CNAME').read().strip().lower()!=h:continue
        try:x=re.findall(r'<loc>\s*([^<\s]+)',open(r+'/sitemap.xml',encoding='utf8').read())
        except OSError:x=[]
        L+=[f'https://{h}/']+x
    return list(dict.fromkeys(u for u in L if urlsplit(u).netloc in ROOT))
async def main():
    M=set(urls());P=re.compile(sys.argv[2] if len(sys.argv)>2 else '.');U=[u for u in urls() if P.search(u)];R={};q=list(U);t=time.time()
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        async def w():
            n=0;c=None
            while q:
                if n%60==0:
                    if c:await c.close()
                    c=await b.new_context(viewport={'width':1280,'height':900},locale='ko-KR',service_workers='block')
                n+=1;u=q.pop(0);R[u]=await one(c,u,M)
        await asyncio.gather(*[w() for _ in range(min(len(q),int(os.environ.get('N',6))))]);await b.close()
    import collections;C=collections.Counter(x[0] for v in R.values() for x in v)
    json.dump({'at':time.strftime('%Y-%m-%d %H:%M'),'n':len(R),'fail':{u:v for u,v in R.items() if v}},open(sys.argv[1],'w',encoding='utf8'),ensure_ascii=False,indent=0)
    print(len(R),'곳',round(time.time()-t),'초, 모두 통과',sum(not v for v in R.values()))
    for k,n in C.most_common():print(k,(MUST[k-1] if k<100 else SAFE[k-101]),n,[u.split('//')[1] for u,v in R.items() if any(x[0]==k for x in v)][:3],next(x[1] for v in R.values() for x in v if x[0]==k))
if __name__=='__main__':asyncio.run(main())
