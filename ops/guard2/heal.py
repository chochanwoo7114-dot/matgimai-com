"""자동 복구. 저장소마다 돌아간다.  python3 heal.py push|check   (현재 폴더 = 고칠 저장소, BASE = 함께 받은 저장소들)
급한 문제(프로그램 오류, 낯선 프로그램, 숨긴 코드, 글 끼워 넣기 등)가 있는 화면만 본다.
마지막 정상본(gip-good 표시)으로 되돌려 보고, 되돌려서 실제로 나을 때만 저장한다. 나아지지 않으면 손대지 않고 보고만 한다."""
import asyncio,json,os,re,subprocess,sys,time,urllib.request
import must
HARD={101,102,103,104,109,113,115};R=os.path.realpath(os.getcwd());REP=os.environ['GITHUB_REPOSITORY'].split('/')[-1]
g=lambda *a,ck=True:subprocess.run(['git','-c','core.quotepath=off',*a],capture_output=True,text=True,check=ck).stdout.strip()
host=open('CNAME').read().strip().lower() if os.path.exists('CNAME') else ''
if not host:print('주소가 없는 저장소라 건너뜀');sys.exit()
for h in(host,host[4:] if host.startswith('www.') else 'www.'+host):must.ROOT[h]=R
def url(f):return f'https://{host}/'+(f[:-10] if f.endswith('index.html') else f)
def path(u):
    p=u.split('/',3)[3].split('?')[0];f=p+'index.html' if p=='' or p.endswith('/') else p
    return f if os.path.isfile(f) else (p+'/index.html' if os.path.isdir(p) else p+'.html')
async def test(U):
    out={};q=list(U)
    async with must.async_playwright() as pw:
        b=await pw.chromium.launch()
        async def w():
            c=await b.new_context(viewport={'width':1280,'height':900},locale='ko-KR',service_workers='block')
            while q:u=q.pop(0);out[u]=[x for x in await must.one(c,u,{u}) if x[0] in HARD]
        await asyncio.gather(*[w() for _ in range(8)]);await b.close()
    return {u:v for u,v in out.items() if v}
T=lambda U:asyncio.run(test(U))
good=bool(g('tag','-l','gip-good'));now=g('rev-parse','HEAD')
diff=[f for f in g('diff','--name-only','gip-good','HEAD').split('\n') if f] if good else []
def back(f):   # 지금 것으로 되돌린다. 지금은 없는 파일이면 꺼내 본 것을 다시 지운다(2027-01-02)
    if g('ls-tree','HEAD','--',f):g('checkout','HEAD','--',f)
    else:g('rm','-qf','--',f)
def slash(u):   # 실제 서버는 폴더 주소 끝에 빗금을 붙여 연다. 붙이지 않으면 곁의 파일을 못 찾아 멀쩡한 화면이 고장으로 나온다
    p=u.split('/',3)[3];return u+'/' if p and not p.endswith('/') and os.path.isdir(p) else u
pages=lambda L:[f for f in L if f.endswith('.html') and os.path.isfile(f) and not re.match(r'(ops|_build|pay/worker)/|404|google|naver',f)]
if sys.argv[1]=='push':U=[url(f) for f in pages(diff)][:3000]
else:
    try:J=json.loads(urllib.request.urlopen('https://raw.githubusercontent.com/chochanwoo7114-dot/matgimai-com/health/health.json',timeout=30).read())
    except Exception as e:print('보고서를 아직 읽지 못함',e);sys.exit()
    U=[u for u,v in J['fail'].items() if u.split('/')[2:3] and u.split('/')[2] in(host,'www.'+host,host.replace('www.','',1)) and any(x[1] in HARD for x in v) and os.path.isfile(path(u))]
js=[f for f in diff if re.search(r'\.(js|css|json)$',f) and not f.startswith(('ops/','.github/'))]
if sys.argv[1]=='push' and js:   # 함께 쓰는 파일이 바뀌면 그 저장소의 대표 화면도 본다
    U+=[slash(u) for u in sorted(must.HOMES) if u.startswith(f'https://{host}/')][::max(1,len(must.HOMES)//600)][:60]
U=list(dict.fromkeys(U));bad=T(U) if U else {};bad=T(bad) if bad else {}   # 두 번 걸린 것만 진짜
print('본 화면',len(U),'급한 문제',len(bad));fixed=[]
for u,v in list(bad.items())[:30]:print('급한 문제',u,v)
if good and len(diff)>300 and time.time()-int(g('log','-1','--format=%ct','gip-good'))>3*86400:good=False;print('정상본과 지금이 너무 멀어 되돌리지 않고 알리기만 함',len(diff))   # 사흘 넘고 300개 넘게 바뀌었으면 옛 값과 옛 판매자 글이 되살아날 수 있다
if bad and good:
    for u in list(bad):
        f=path(u)
        if f not in diff or not g('ls-tree','gip-good','--',f):continue
        g('checkout','gip-good','--',f)
        if T([u]):back(f)
        else:fixed.append(f);bad.pop(u)
    if bad and js:                # 화면이 아니라 함께 쓰는 파일 탓인지 본다
        old=[f for f in js if g('ls-tree','gip-good','--',f)]
        for f in old:
            g('checkout','gip-good','--',f);still=T(bad)
            if len(still)<len(bad):fixed.append(f);bad=still
            else:back(f)
            if not bad:break
if fixed:
    g('config','user.name','GIP-복구');g('config','user.email','news@dailypress.co.kr');g('add','--',*fixed);g('commit','-qm',f'자동 복구 {len(fixed)}개: 마지막 정상본으로 되돌림\n\n'+'\n'.join(fixed[:40]))
    for i in range(3):
        if subprocess.run('git pull -q --rebase && git push -q',shell=True).returncode==0:break
    print('되돌린 파일',fixed[:20])
if not bad and sys.argv[1]=='push':g('tag','-f','gip-good');subprocess.run(['git','push','-qf','origin','gip-good']);print('정상본 표시를 옮김')
for u,v in list(bad.items())[:30]:print('::warning::되돌려도 낫지 않음',u,v)
