import asyncio,json,re,os,sys,time,collections
from urllib.parse import urlsplit,unquote
from playwright.async_api import async_playwright
from must import ROOT
MT={'html':'text/html','js':'text/javascript','css':'text/css','json':'application/json','webmanifest':'application/manifest+json','png':'image/png','svg':'image/svg+xml','jpg':'image/jpeg','jpeg':'image/jpeg','webp':'image/webp','mp4':'video/mp4','xml':'text/xml','txt':'text/plain','ico':'image/x-icon','woff2':'font/woff2','mp3':'audio/mpeg','pdf':'application/pdf'}
def local(u):
    s=urlsplit(u);r=ROOT.get(s.netloc)
    if not r:return None
    p=r+unquote(s.path)
    if p.endswith('/'):p+='index.html'
    elif os.path.isdir(p):p+='/index.html'
    elif not os.path.exists(p) and os.path.exists(p+'.html'):p+='.html'
    return p if os.path.isfile(p) else ''
MAPS=''.join(open(r+'/sitemap.xml',encoding='utf8').read() for r in set(ROOT.values()) if os.path.exists(r+'/sitemap.xml'))
INFO=r'''()=>{const o={},F=(k,c,d)=>{if(!c)o[k]=String(d??'').slice(0,90)},vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>1&&r.height>1&&s.visibility!='hidden'&&s.display!='none'&&+s.opacity>.05},A=s=>[...document.querySelectorAll(s)];
const m=n=>document.querySelector(`meta[name="${n}"],meta[property="${n}"]`)?.content||'',T=document.title.trim(),D=m('description'),tx=document.body.innerText;
F(2,T);F(3,T.length<=60,T.length);F(4,D);F(5,D.length<=160,D.length);F(7,D!=T);F(8,document.querySelector('link[rel=canonical]')||m('og:url'));F(9,m('og:title'));
F(11,(document.documentElement.lang||'').startsWith('ko'));F(12,!/\uFFFD/.test(tx));const bad=tx.replace(/https?:\/\/\S+|[\w.-]+\.kr\/\S*/g,'').match(/lorem ipsum|\bTODO\b|undefined|\bNaN\b|\[object Object\]|\bnull\b/i);F(13,!bad,bad);F(14,tx.replace(/\s/g,'').length>=100,tx.length);
const sz={};let sm='';const w=document.createTreeWalker(document.body,4);let n,ct=[],sent={};const lum=c=>{const v=c.map(x=>{x/=255;return x<=.03928?x/12.92:((x+.055)/1.055)**2.4});return .2126*v[0]+.7152*v[1]+.0722*v[2]},px=s=>{const q=s.match(/[\d.]+/g)?.map(Number)||[0,0,0,0];return s.startsWith('color(')?[q[0]*255,q[1]*255,q[2]*255,q[3]??1]:q.length<4?[...q.slice(0,3),1]:q};
const bg=e=>{for(;e;e=e.parentElement){const s=getComputedStyle(e);if(s.backgroundImage!='none'||e.tagName=='VIDEO')return null;const c=px(s.backgroundColor);if(c[3]>.95)return c;if(c[3]>.02)return null;if(s.position=='absolute'||s.position=='fixed'){if(s.position=='absolute')return null}}return[255,255,255]};
let lowT='',lowB='';while(n=w.nextNode()){const t=n.data.trim();if(!t)continue;const e=n.parentElement;if(/SCRIPT|STYLE|NOSCRIPT|TEMPLATE|OPTION/.test(e.tagName)||e.closest('svg,[aria-hidden=true]')||!vis(e))continue;const s=getComputedStyle(e),f=parseFloat(s.fontSize);if(!e.closest('footer,nav,header,aside,[id^=gip-],[id^=gbr],[class*=gip-],[class*=gd-]'))sz[f]=(sz[f]||0)+t.length;if(f<12&&t.length>1)sm=sm||t+' '+f;if(t.length>24&&e.tagName!='SUMMARY'&&!e.closest('details:not([open])')&&!e.closest('[class*=mq],[class*=marq],[class*=track],[class*=tick]')&&!document.getAnimations().some(a=>a.effect?.target?.contains(e)))sent[t]=(sent[t]||0)+1;
const b=bg(e.closest('caption')?.closest('table')?.parentElement||e),c=px(s.color);if(b&&c[3]>.9&&!e.closest('[disabled]')){const x=lum(c),y=lum(b),r=(Math.max(x,y)+.05)/(Math.min(x,y)+.05),need=f>=24||f>=18.6&&+s.fontWeight>=700?3:4.5;if(r<need-.05){const z=t.slice(0,30)+' '+r.toFixed(2);if(e.closest('button,.btn,[role=button]'))lowB=lowB||z;else lowT=lowT||z}}}
F(15,!sm,sm);const big=Object.entries(sz).sort((a,b)=>b[1]-a[1])[0];const tot=Object.values(sz).reduce((a,b)=>a+b,0),ok=Object.entries(sz).filter(x=>+x[0]>=14.9).reduce((a,x)=>a+x[1],0);F(16,!tot||ok/tot>=.5,(ok/tot).toFixed(2));F(66,!lowT,lowT);F(67,!lowB,lowB);
F(17,!A('h1,h2,h3').some(h=>vis(h)&&!h.innerText.trim()&&!h.querySelector('img,svg')));const h1=A('h1').filter(vis);F(18,h1.length==1,h1.length);const rp=Object.entries(sent).find(x=>x[1]>4);F(19,!rp,rp);
F(23,/width=device-width/.test(m('viewport')));F(24,!/user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0*)?\s*(,|$)/.test(m('viewport')),m('viewport'));
const B=A('button,[role=button],input[type=submit]').filter(vis);let q=B.find(b=>b.getBoundingClientRect().height<23.5);F(22,!q,q&&(q.innerText||q.textContent||q.getAttribute('href')||'').trim().slice(0,40)+' '+q.getBoundingClientRect().height);
q=A('input:not([type=checkbox]):not([type=radio]):not([type=range]):not([type=file]):not([type=hidden]):not([type=color]),textarea,select').filter(vis).find(i=>parseFloat(getComputedStyle(i).fontSize)<15.9);F(25,!q,q&&(q.id||q.name||q.placeholder)+getComputedStyle(q).fontSize);
q=B.find(b=>getComputedStyle(b).overflow!='visible'&&b.scrollWidth>b.clientWidth+2&&getComputedStyle(b).textOverflow!='ellipsis'&&(b.innerText||'').trim());F(26,!q,q&&q.innerText);
q=A('*').find(e=>getComputedStyle(e).position=='fixed'&&vis(e)&&(r=>r.width*r.height>innerWidth*innerHeight*.5)(e.getBoundingClientRect())&&getComputedStyle(e).pointerEvents!='none');F(27,!q,q&&(q.id||q.className));
const top1=A('h1,h2').some(h=>vis(h)&&h.innerText.trim()&&parseFloat(getComputedStyle(h).fontSize)>=26&&!h.closest('dialog,[role=dialog],nav,aside,#gip-desk')&&(r=>r.top>=0&&r.bottom<=innerHeight)(h.getBoundingClientRect()));   // 큰 제목은 h1 이 아니어도 26px 이상으로 첫 화면에 온전히 보이면 된다
F(28,h1[0]&&h1[0].getBoundingClientRect().top<innerHeight||h1[0]&&top1,h1[0]?.getBoundingClientRect().top);
q=A('img,video,canvas').filter(vis).find(e=>{const r=e.getBoundingClientRect();if(r.right<=innerWidth+2)return 0;for(let p=e.parentElement;p;p=p.parentElement)if(getComputedStyle(p).overflowX!='visible')return 0;return 1});F(29,!q,q?.src);
q=A('img').find(i=>i.complete&&!i.naturalWidth&&i.getAttribute('src')&&vis(i)&&/gipax|baroapp|matgimai/.test(i.src));F(34,!q,q?.src);q=A('img').filter(vis).find(i=>i.naturalWidth&&getComputedStyle(i).objectFit=='fill'&&(()=>{const c=getComputedStyle(i),w=i.clientWidth-parseFloat(c.paddingLeft)-parseFloat(c.paddingRight),h=i.clientHeight-parseFloat(c.paddingTop)-parseFloat(c.paddingBottom);return Math.abs(w/h/(i.naturalWidth/i.naturalHeight)-1)>.06&&h>8})());F(35,!q,q?.src);
F(36,/sans-serif|serif|system-ui|monospace/.test(getComputedStyle(document.body).fontFamily),getComputedStyle(document.body).fontFamily);F(40,document.body.scrollHeight>=300,document.body.scrollHeight);
const LK=A('a[href]');F(41,B.length+LK.filter(vis).length>0);F(42,B.length||A('input,select,textarea').length||LK.length);F(59,A('*').length<=5000,A('*').length);
q=A('img').find(i=>!i.hasAttribute('alt'));F(61,!q,q?.src);const nm=e=>(e.getAttribute('aria-label')||e.getAttribute('aria-labelledby')||e.title||'').trim();
q=A('input:not([type=hidden]):not([type=submit]):not([type=button]),select,textarea').filter(vis).find(i=>!(nm(i)||i.labels?.length||i.placeholder));F(62,!q,q?.outerHTML);q=B.find(b=>!((b.innerText||b.textContent||'').trim()||nm(b)||b.value||b.querySelector('img[alt]:not([alt=""]),svg[aria-label],svg title')));F(63,!q,q?.outerHTML);q=LK.filter(vis).find(b=>!((b.innerText||b.textContent||'').trim()||nm(b)||b.querySelector('img[alt]:not([alt=""]),svg[aria-label],svg title')));F(64,!q,q?.outerHTML);
const id={};q='';A('[id]').forEach(e=>{if(id[e.id])q=q||e.id;id[e.id]=1});F(65,!q,q);
const hr=LK.map(a=>a.getAttribute('href'));q=LK.filter(vis).find(a=>['','#','javascript:void(0)','javascript:;'].includes(a.getAttribute('href').trim())&&!a.onclick);F(72,!q,q?.innerText);
q=LK.find(a=>{const h=a.getAttribute('href');return h.length>1&&h[0]=='#'&&!/[=/!]/.test(h)&&!document.getElementById(decodeURIComponent(h.slice(1)))&&!document.getElementsByName(h.slice(1)).length&&!a.onclick&&!a.dataset.gtl});F(73,!q,q?.getAttribute('href'));
q=hr.find(h=>/^http:\/\//.test(h));F(74,!q,q);q=LK.find(a=>a.target=='_blank'&&a.host!=location.host&&!/noopener|noreferrer/.test(a.rel)&&!/gipax|baroapp|matgimai/.test(a.host));F(75,!q,q?.href);
const lp=location.pathname,oth=LK.filter(a=>a.host&&(a.host!=location.host||a.pathname!=lp)&&/^http/.test(a.protocol));F(76,oth.length,'');const top=lp.split('/')[1];F(77,LK.some(a=>/^(www\.)?(gipax\.kr|baroapp\.kr|matgimai\.com)$/.test(a.host)&&(a.pathname=='/'||a.pathname=='/index.html'||a.pathname=='/app/'||a.pathname=='/'+top+'/'))||lp=='/'||lp=='/'+top+'/','');
q=hr.find(h=>/^tel:/.test(h)&&!/^tel:\+?[\d-]{3,15}$/.test(h));F(78,!q,q);q=hr.find(h=>/^mailto:/.test(h)&&!/^mailto:[^@\s]+@[^@\s]+/.test(h));F(79,!q,q);
q=A('input:not([type=checkbox]):not([type=radio])').find(i=>/주민(등록)?번호|카드 ?번호|계좌 ?비밀/.test((i.placeholder||'')+(i.labels?.[0]?.innerText||'')+nm(i)));F(82,!q,q?.outerHTML);q=A('form[action]').find(f=>/^http/.test(f.getAttribute('action'))&&f.getAttribute('action').length);F(83,!q,q?.action);
F(84,/국회일보사|지팍스|GIPAX|GIP/.test(tx));F(85,/02-783-3114/.test(tx+hr.join(' '))||/tel:027833114|tel:\+8227833114/.test(hr.join(' ')));
o.links=[...new Set(LK.map(a=>String(a.href?.baseVal??a.href).split('#')[0]).filter(h=>/^https:\/\/(www\.)?(gipax\.kr|baroapp\.kr|matgimai\.com)\//.test(h)))];o.og=m('og:image');o.T=T;o.mf=document.querySelector('link[rel~=manifest]')?.href||'';o.tc=m('theme-color');o.rb=m('robots')+m('googlebot');o.ld=A('script[type="application/ld+json"]').map(s=>s.textContent);o.tx=tx.slice(0,60000);o.anim=document.getAnimations().filter(a=>a.effect?.getComputedTiming().iterations==Infinity).length;return o}'''
# 화면이 나타나는 짧은 효과(0.45초)가 끝난 뒤에 잰다. 끝나지 않는 효과는 기다리지 않는다
from must import SETTLE,NOSW
OVER='()=>document.documentElement.scrollWidth-innerWidth'
HYPE=re.compile(r'업계 최초|국내 최초|세계 최초|국내 최고|업계 최고|세계 최고|국내 유일|업계 유일|(?:업계|국내|판매) ?1위|무조건 (?:성공|승인|합격)|100% (?:보장|성공|승인|환급|합격)|(?:합격|승인|수익|성공)(?:을|률)? ?보장(?!하지|되지|은 없|이 아|·투자 권유 같은|’|을 (?:약속|말)하지| ?(?:금지|아님|없))')
INV=re.compile(r'지금 (?:사세요|매수)|매수하세요|추천 ?종목|종목 추천|몰빵');PRO=re.compile(r'수익(?:을)? ?보장(?!하지|은 없|이 아|되지|을 하지|,|·| 금지)|원금 ?보장(?!하지|되지|은 없|이 아|되는|형)')
LOG=re.compile(r'무엇이 바뀌었나|전수 점검 결과|시험 실행 결과|보완점과 조치|업그레이드 내역');OLD=re.compile(r'버그 지킴이|헬로이어|HELLAWYER|말바꿈|무료 미끼|투자금융신문 홈');HOLD=re.compile(r'lifesignal|fingame')
KEY=re.compile(r'sk-[A-Za-z0-9_-]{20,}|AIza[0-9A-Za-z_-]{35}|ghp_[A-Za-z0-9]{30,}|live_sk_\w+|test_sk_\w+|xox[bp]-\w+|-----BEGIN|password\s*[:=]\s*["\'][^"\']{4,}')
NEG=re.compile(r'확인 불가|피하|주의|금지|않|무관|없|아니|아닙|주장|의심|못 |떠도는|라고 한다|말하|표현|걸러 ?내|사기 신호')
SEEN={'agm/':{18},'adproof/':{20},'agency/semas-2/':{20},'bugcatch/':{13,45,46},'200/':{66}}  # 문맥을 읽고 허용: 점검할 광고 예문, 사기 신호 목록, 고장 예시 화면, 화면 안에 미리 보여 주는 인쇄용 서류의 제목(agm), 남색 칸 위에 겹쳐 놓은 흰 글자(눈으로 확인)
def bad(p,t):
    for m in p.finditer(t):
        if not NEG.search(t[max(0,m.start()-25):m.end()+45]):return m.group(0)
async def one(ctx,u):
    R={};p=await ctx.new_page();err=[];con=[];nf=[];size=[0,0,0];big=[]
    p.on('pageerror',lambda e:NOSW in str(e) or err.append((str(e)+' '+(e.stack or '')[-160:])[:260]))
    p.on('console',lambda m:con.append(m.text[:90]) if m.type=='error' and not re.search('ERR_FAILED|Failed to load resource|net::',m.text) else None)
    p.on('dialog',lambda d:asyncio.ensure_future(d.dismiss()))
    async def rt(r):
        q=r.request.url
        f=local(q)
        if f is None:
            return await r.abort() if q.startswith('http') else await r.continue_()
        if f=='' :
            if 'favicon.ico' not in q:nf.append(q[:120])
            return await r.fulfill(status=404,body='')
        b=open(f,'rb').read();size[0]+=len(b);size[1]+=1
        if f.rsplit('.',1)[-1] in('png','jpg','jpeg','webp') and len(b)>1048576:big.append(f)
        await r.fulfill(status=200,body=b,content_type=MT.get(f.rsplit('.',1)[-1],'application/octet-stream')+('; charset=utf-8' if f.rsplit('.',1)[-1] in('html','js','css','json') else ''),headers={'access-control-allow-origin':'*'})
    await p.route('**/*',rt)
    f=local(u);src=open(f,encoding='utf8',errors='replace').read() if f else ''
    F=lambda k,c,d='':R.__setitem__(k,str(d)[:90]) if not c else None
    try:
        await p.set_viewport_size({'width':390,'height':844});t0=time.time()
        await p.goto(u,wait_until='load',timeout=20000);tl=time.time()-t0;await p.wait_for_timeout(250 if re.search('teum|relief',u) else 1000);await p.evaluate(SETTLE)
        o=await p.evaluate(INFO)
        if '66' in o or '67' in o:   # 글자 색을 저절로 맞추는 프로그램이 끝난 뒤의 색으로 다시 잰다
            await p.wait_for_timeout(2500);o=await p.evaluate(INFO)
        links,og,T,mf,tc,rb,ld,tx,anim=[o.pop(k) for k in('links','og','T','mf','tc','rb','ld','tx','anim')]
        for k,v in o.items():R[int(k)]=v
        F(1,bool(f) and tx.strip());v=await p.evaluate(OVER);F(21,v<=1,v)
        n1=size[1];F(54,len(src.encode())<=512000,len(src));F(55,size[0]<=3145728,size[0]);F(56,n1<=40,n1);F(57,tl<=3,round(tl,1));F(58,not big,big)
        F(10,og and local(og.split('?')[0]),og)
        F(20,not bad(HYPE,tx),bad(HYPE,tx));F(86,not bad(INV,tx),bad(INV,tx));F(87,not bad(PRO,tx),bad(PRO,tx));F(88,not LOG.search(tx),LOG.search(tx));F(90,not OLD.search(tx+T),OLD.search(tx+T))
        F(89,not any(HOLD.search(x) for x in links),[x for x in links if HOLD.search(x)]);F(81,not KEY.search(src),'key')
        d=[x for x in links if local(x)==''];F(71,not d,d[:2]);F(80,u in MAPS or u.replace('www.','') in MAPS or u.rstrip('/') in MAPS,u)
        F(91,bool(mf));M={}
        if mf and local(mf.split('?')[0]):
            try:M=json.load(open(local(mf.split('?')[0]),encoding='utf8'))
            except Exception:pass
        F(92,bool(M));F(93,M.get('name') or M.get('short_name'));from urllib.parse import urljoin
        ic=[urljoin(mf,i['src']).split('?')[0] for i in M.get('icons',[]) if not i['src'].startswith('data:')];F(94,M.get('icons') and all(local(i) for i in ic),ic[:1]);s=urljoin(mf,M.get('start_url','.')) if M else '';F(95,s and local(s.split('?')[0].split('#')[0]),s);F(96,M.get('display') in('standalone','fullscreen','minimal-ui'),M.get('display'));F(97,tc or M.get('theme_color'));F(98,'noindex' not in rb,rb)
        try:[json.loads(x) for x in ld]
        except Exception as e:F(99,0,e)
        # 폭 바꿔 보기
        for w,k in((320,30),(640,39),(768,37),(1920,38),(1280,31)):
            await p.set_viewport_size({'width':w,'height':900});await p.wait_for_timeout(60);v=await p.evaluate(OVER);F(k,v<=1,v)
        x=await p.evaluate("()=>{const V=e=>e.getClientRects().length,h=[...document.querySelectorAll('h1')].find(V),q=[...document.querySelectorAll('p,li')].filter(V).find(e=>{if(e.children.length>3||e.innerText.length<150)return 0;const s=getComputedStyle(e);return e.clientWidth/parseFloat(s.fontSize)>75});return[h?h.getBoundingClientRect().top:9999,q?q.innerText.slice(0,40)+' '+q.clientWidth:'']}")
        F(32,x[0]<900,x[0]);F(33,not x[1],x[1])
        # 키보드
        await p.evaluate("()=>{scrollTo(0,0);document.activeElement?.blur()}");foc=False;ring=True;tot=await p.evaluate("()=>document.querySelectorAll('a[href],button,input,select,textarea').length")
        for _ in range(4):
            await p.keyboard.press('Tab')
            z=await p.evaluate("()=>{const e=document.activeElement;if(!e||e==document.body)return null;const g=()=>{const s=getComputedStyle(e);return s.outlineStyle+s.outlineWidth+s.boxShadow+s.borderColor+s.backgroundColor+s.textDecorationLine};const a=g(),o=getComputedStyle(e);const has=o.outlineStyle!='none'&&parseFloat(o.outlineWidth)>0;if(has)return 1;const m=e.matches(':focus-visible');e.blur();const b=g();e.focus();return a!=b?1:0}")
            if z is not None:foc=True;ring=ring and bool(z)
        F(68,foc or not tot);F(69,ring)
        await p.emulate_media(reduced_motion='reduce');await p.wait_for_timeout(50);a=await p.evaluate("()=>document.getAnimations().filter(a=>a.effect?.getComputedTiming().iterations==Infinity&&a.effect.getComputedTiming().duration>50).length");F(70,a==0,a)
        F(51,not err,err[:1]);F(52,not con,con[:1]);F(53,not nf,nf[:1]);e0=len(err)
        # 도구
        await p.set_viewport_size({'width':390,'height':844})
        SNAP="()=>document.body.innerText.length+'|'+document.body.innerHTML.length+'|'+[...document.querySelectorAll('input,textarea,select')].map(i=>i.value+i.checked).join()+[...document.querySelectorAll('[aria-expanded],[aria-pressed],[class]')].length"
        FILL="v=>{let n=0;for(const i of document.querySelectorAll('input,textarea,select')){if(!i.getClientRects().length||i.readOnly||i.disabled)continue;const t=i.type;if(['file','hidden','submit','button','range','color'].includes(t))continue;n++;if(t=='checkbox'||t=='radio'){if(v)i.click();continue}if(i.tagName=='SELECT'){i.selectedIndex=v&&i.options.length>1?i.options.length-1:0}else{const x=v==''?'':t=='date'?'2027-03-12':t=='month'?'2027-03':t=='time'?'09:30':t=='number'?(v=='글'?'3':v):t=='tel'?'02-783-3114':t=='email'?'a@b.kr':v;const P=i.tagName=='TEXTAREA'?HTMLTextAreaElement:HTMLInputElement;Object.getOwnPropertyDescriptor(P.prototype,'value').set.call(i,x)}i.dispatchEvent(new Event('input',{bubbles:true}));i.dispatchEvent(new Event('change',{bubbles:true}))}return n}"
        n=0;a=a1='';e3=len(err)
        try:
            a=await p.evaluate(SNAP);n=await p.evaluate(FILL,'글');await p.wait_for_timeout(80);a1=await p.evaluate(SNAP);F(44,len(err)==e0,err[-1:]);e1=len(err)
            n2=await p.evaluate(FILL,'999999999999');await p.wait_for_timeout(80);t=await p.evaluate("()=>document.body.innerText");mm=re.search(r'\bNaN\b|Infinity|undefined|\[object',t);F(45,not mm and len(err)==e1,mm or err[-1:]);e2=len(err)
            await p.evaluate(FILL,'');await p.wait_for_timeout(60);t=await p.evaluate("()=>document.body.innerText");mm=re.search(r'\bNaN\b|undefined|\[object',t);F(46,len(err)==e2 and not mm,mm or err[-1:]);e3=len(err)
        except Exception as x:   # 고르자마자 다른 화면으로 넘어가는 홈
            if not re.search('navigation|null',str(x)):raise
            await p.goto(u,wait_until='load',timeout=20000);await p.wait_for_timeout(800);a='이동';a1='바뀜';n=1;e3=len(err)
        CL="()=>{window.print=()=>{};window.open=()=>null;let n=0;const B=[...document.querySelectorAll('button,[role=button],summary')].filter(b=>b.getClientRects().length&&!b.disabled).slice(0,40);for(const b of B){try{b.click();n++}catch(e){}}return n}"
        try:c=await p.evaluate(CL);await p.wait_for_timeout(150);b=await p.evaluate(SNAP)
        except Exception:c=1;b='moved'
        F(43,len(err)==e3,err[-1:]);F(47,a!=b or a!=a1 or n+c==0)
        e4=len(err);await p.goto(u,wait_until='load',timeout=20000);await p.wait_for_timeout(150);F(48,len(err)==e4,err[-1:])
        e5=len(err);await p.goto('about:blank');await p.go_back(wait_until='load',timeout=15000);tx2=await p.evaluate("()=>document.body.innerText.length");F(49,tx2>50 and len(err)==e5,tx2)
        await p.evaluate("()=>{try{localStorage.clear();sessionStorage.clear()}catch(e){}}")   # 앞 홈에서 눌러 둔 펼침 기록이 다음 홈에 남지 않게
        e6=len(err);await p.add_init_script("for(const k of['localStorage','sessionStorage'])Object.defineProperty(window,k,{get(){throw new DOMException('x','SecurityError')}})")
        await p.goto(u,wait_until='load',timeout=20000);await p.wait_for_timeout(150);tx2=await p.evaluate("()=>document.body.innerText.length");F(50,len(err)==e6 and tx2>min(100,len(tx)*.5),err[-1:] or tx2)
        R['T']=T
        for k in SEEN.get(u.split('/',3)[-1],()):R.pop(k,None)
    except Exception as e:
        if not re.search('interrupted by|go_back|Timeout',str(e)):R[1]='검사 멈춤 '+str(e)[:120]
    await p.close();return R
async def main(us,out):
    res={};q=asyncio.Queue();[q.put_nowait(u) for u in us]
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        async def wk():
            while not q.empty():
                ctx=await b.new_context(service_workers='block',permissions=['clipboard-read','clipboard-write'])
                for _ in range(25):
                    if q.empty():break
                    u=q.get_nowait()
                    try:res[u]=await asyncio.wait_for(one(ctx,u),90)
                    except Exception as e:res[u]={1:'시간 넘김 '+str(e)}
                await ctx.close();json.dump(res,open(out,'w'),ensure_ascii=False)
        await asyncio.gather(*[wk() for _ in range(int(os.environ.get('N','4')))]);await b.close()
    ti=collections.Counter(r.get('T') for r in res.values() if r.get('T'))
    for r in res.values():
        if r.get('T') and ti[r['T']]>1:r[6]=r['T'][:60]
    json.dump(res,open(out,'w'),ensure_ascii=False)
if __name__=='__main__':
    D=json.load(open('data.json'))['rows'];us=[r[5].replace('~','https://www.gipax.kr/') for r in D if r[2]==0]
    us=[u for u in us if local(u) is not None];
    if len(sys.argv)>2:us=us[::int(sys.argv[2])]
    if len(sys.argv)>3:us=[u for u in us if re.search(sys.argv[3],u)]
    t=time.time();asyncio.run(main(us,sys.argv[1]));print(len(us),round(time.time()-t),'초')
    from checks import L
    res=json.load(open(sys.argv[1]));c=collections.defaultdict(list)
    for u,r in res.items():
        for k,v in r.items():
            if k.isdigit():c[int(k)].append((u.split('/',3)[-1],v))
    print('통과',sum(1 for r in res.values() if not [k for k in r if k.isdigit()]))
    for k in sorted(c):print(k,L[(k-1)//10][(k-1)%10],len(c[k]),c[k][:3])
