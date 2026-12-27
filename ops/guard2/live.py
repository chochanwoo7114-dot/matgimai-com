"""실제로 열리는지, 올린 파일과 같은지(변조), 인증서와 접수기까지 확인"""
import os,re,ssl,socket,time,json,subprocess,hashlib,threading,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote
from must import ROOT
LIVE='주소를 열면 바로 나온다|5초 안에 답한다|올린 파일과 실제 화면이 같다|보안 인증서가 20일 넘게 남았다|http로 들어와도 안전한 주소로 옮겨 준다|없는 주소에 안내 화면이 나온다|사이트 지도가 열린다|검색 안내 파일이 열린다|함께 쓰는 프로그램이 열린다|상담 접수기가 살아 있다|주소가 우리 저장소에 이어져 있다'.split('|')
UA={'User-Agent':'GIP-Health/1.0','Cache-Control':'no-cache'}
class NR(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a):return None
# 너무 빨리 열면 서버가 429(잠시 쉬라)로 답한다. 1초에 RPS 번만 열고, 429가 오면 모두 함께 쉬었다가 다시 연다. 끝까지 429면 그대로 문제로 적는다
RPS=float(os.environ.get('RPS','8'));LK=threading.Lock();NEXT=[0.0]
def slot():
    with LK:n=max(time.time(),NEXT[0]);NEXT[0]=n+1/RPS
    time.sleep(max(0,n-time.time()))
def get(u,follow=True,t=20):
    for k in range(6):
        slot();r=once(u,follow,t)
        if r[0]!=429:return r
        ra=next((v for a,v in r[2].items() if a.lower()=='retry-after'),'');w=min(int(ra) if ra.isdigit() else 30*(k+1),180)
        with LK:NEXT[0]=max(NEXT[0],time.time()+w)
    return r
def once(u,follow,t):
    q=urllib.request.Request(quote(u,safe=':/?=&%#'),headers=UA);o=urllib.request.build_opener() if follow else urllib.request.build_opener(NR);s=time.time()
    for i in range(2):
        try:
            with o.open(q,timeout=t) as r:return r.status,r.read(),dict(r.headers),time.time()-s
        except urllib.error.HTTPError as e:return e.code,e.read()[:3000],dict(e.headers),time.time()-s
        except Exception as e:er=str(e)[:60];time.sleep(2)
    return 0,er.encode(),{},time.time()-s
def run():
    F={};add=lambda u,k,d='':F.setdefault(u,[]).append([k,str(d)[:90]]);jobs=[];N=0
    for h,r in sorted(ROOT.items()):
        dom=open(r+'/CNAME').read().strip().lower()
        if dom!=h:continue
        root=f'https://{h}/';c,b,hd,t=get(root+'?h='+str(int(time.time())))
        if c!=200:add(root,201,c or b.decode())
        if t>5:add(root,202,round(t,1))
        if c==200 and b.replace(b'\r\n',b'\n')!=open(r+'/index.html','rb').read().replace(b'\r\n',b'\n'):jobs.append((root,r+'/index.html',r))
        try:
            with socket.create_connection((h,443),15) as s,ssl.create_default_context().wrap_socket(s,server_hostname=h) as w:left=(ssl.cert_time_to_seconds(w.getpeercert()['notAfter'])-time.time())/86400
            if left<20:add(root,204,f'{left:.0f}일 남음')
        except Exception as e:add(root,204,e)
        c,b,hd,_=get(f'http://{h}/',False)
        if not(c in(301,302,307,308) and hd.get('Location','').startswith('https://')):add(root,205,c)
        c,b,_,_=get(root+'no-such-page-gip')
        if c!=404:add(root,206,c)
        for f,k in(('sitemap.xml',207),('robots.txt',208)):
            if os.path.exists(r+'/'+f) and get(root+f)[0]!=200:add(root,k)
        if 'github' not in (get(root)[2].get('Server','')+get(root)[2].get('server','')).lower():add(root,211,'서버 이름이 다름')
        old=time.time()-int(subprocess.run(['git','-C',r,'log','-1','--format=%ct'],capture_output=True,text=True).stdout or 0)>900
        fs=[f for f in subprocess.run(['git','-C',r,'-c','core.quotepath=off','ls-files'],capture_output=True,text=True).stdout.split('\n') if re.search(r'\.(html|js)$',f) and not re.match(r'(ops|\.github|_build|pay/worker)/',f)]
        if old:jobs+=[(root+(f[:-10] if f.endswith('index.html') else f),r+'/'+f,r) for f in fs]
        N+=len(fs)
    def cmp(j):
        u,f,r=j;want=open(f,'rb').read().replace(b'\r\n',b'\n')
        for i in range(2):
            c,b,_,t=get(u+('?h=%d'%time.time() if i else ''))
            if c==200 and b.replace(b'\r\n',b'\n')==want:return None
            time.sleep(3)
        return u,(201 if c!=200 else 203),c if c!=200 else '파일이 다름'
    with ThreadPoolExecutor(8) as ex:
        bad=[(x,j) for x,j in zip(ex.map(cmp,jobs),jobs) if x]
    new={}   # 점검하는 사이 새 판이 올라간 곳은 가장 새 판과 한 번 더 견준다. 새 판과도 다르면 그대로 문제로 적는다
    def same(u,f,r):
            if r not in new:new[r]=subprocess.run(['git','-C',r,'fetch','-q','--depth','1','origin','main'],capture_output=True).returncode==0 and subprocess.run(['git','-C',r,'rev-parse','FETCH_HEAD'],capture_output=True,text=True).stdout.strip()
            w=subprocess.run(['git','-C',r,'show',f'{new[r]}:{os.path.relpath(f,r)}'],capture_output=True) if new[r] else None
            c,b,_,_=get(u+'?h=%d'%time.time())
            return bool(w and w.returncode==0) and c==200 and b.replace(b'\r\n',b'\n')==w.stdout.replace(b'\r\n',b'\n')
    left=[(x,j) for x,j in bad if x[1]!=203 or not same(*j)]
    if any(x[1]==203 for x,_ in left):   # 막 올린 판이 퍼지는 데 10분쯤 걸린다. 한 번 기다렸다가 가장 새 판과 다시 견준다
        time.sleep(720);new.clear();left=[(x,j) for x,j in left if x[1]!=203 or not same(*j)]
    for x,_ in left:add(x[0],x[1],x[2])
    for f in('gip-shared.js','gip-bug.js','gip-ai100.js','gip-intake.js'):
        if get('https://baroapp.kr/shared/'+f)[0]!=200:add('https://baroapp.kr/shared/'+f,209)
    m=re.search(r'https://script\.google\.com/macros/s/[\w-]+/exec',open(ROOT['baroapp.kr']+'/shared/gip-intake.js').read())
    c,b,_,_=get(m.group(0)) if m else (0,b'','',0)
    if b'"ok":true' not in b:add('상담 접수기',210,c)
    return F,N
