"""GIP 컨트롤 타워 잠금 도구. 열쇠는 파일에 적지 않고 환경 변수 TOWER_KEY(base64, 32바이트)로만 받는다.
  python3 tower.py open  tower.json out.json     잠긴 파일을 푼다
  python3 tower.py seal  in.json    tower.json   잠근다
  python3 tower.py add   mk.json    day.json     하루 기록을 더하고 mk.json 을 다시 잠근다
열쇠와 푼 내용은 이 저장소에 올리지 않는다. day.json = {"day":{d,sum,ch,run,ideas,note,next},"home":{코드:{v,u,f,s,d,span}},"orders":{코드:[주문 수, 매출 원]},"items":{상품 코드:[수량, 받은 돈]}(주문이 있으면 반드시 넣음. 합이 sum.sales 와 같아야 함),"b2b":[{"id":접수번호,"d":신청한 날,"seg":0~5,"pk":0~35(31~35 는 자치단체 100·200·300·400·500종),"st":0 신청/1 제안서 보냄/2 상담 중/3 계약/4 성사 안 됨,"won":계약 금액(부가세 뺀 원),"c":계약한 날}],"loc":{"경기도 가평군":[0 준비됨/1 보냄/2 답 받음/3 계약, 날짜]}}
  python3 tower.py prop  mk.json    prop.json    제안·계약 기록(deal, day)을 확인하고 mk.json 에 넣는다. prop.json = {"deal":[{"id","s":0~13,"n":기관,"ev":[{"t":0 준비/1 보냄/2 연락 옴/3 답 보냄/4 계약/5 성사 안 됨,"d":날짜,"m":내용,"w":계약 금액}]}],"day":[{"d","h","m"}]}
  python3 tower.py glob  mk.json    glob.json    24개국 값·파트너·판매를 확인하고 mk.json 에 넣는다. glob.json = {"price":gprice/cur 문서,"part":[{"id",...}],"sale":[{"id",...}]}
  python3 tower.py price glob.json  gipax-kr/ops/global/price.json   홈페이지 값 파일을 새로 쓴다. 같으면 '그대로'
  python3 tower.py id    분야번호    기관이름     그 기관의 기록 번호
  python3 tower.py split 통합mk.json 타워mk.json 번호   통합 기록에서 그 타워 몫과 전체 합계를 옮긴다"""
import sys,os,re,json,gzip,base64,secrets
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
b=lambda x:base64.b64encode(x).decode()
def key():return base64.b64decode(os.environ['TOWER_KEY'])
def seal(o):
    iv=secrets.token_bytes(12);return {'v':1,'iv':b(iv),'ct':b(AESGCM(key()).encrypt(iv,gzip.compress(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),9),None))}
def unseal(d):return json.loads(gzip.decompress(AESGCM(key()).decrypt(base64.b64decode(d['iv']),base64.b64decode(d['ct']),None)))
CODE=re.compile(r'H(0[1-9]|[1-4]\d|50)-(00[1-9]|0[1-9]\d|100)$')
def part(mk,p):
    """타워 p(0~4) 에 넣을 방문·주문·매출. 다섯 타워 합계(tot)는 모두에게 준다. tot = [하루 주문, 하루 매출, 누적 주문, 누적 매출]"""
    of=lambda k:(int(k[1:3])-1)//10;sd=mk.get('sd',[]);tot=[[0]*4 for _ in range(5)]
    for n,D in enumerate(sd):
        for k,(o,w) in D['h'].items():
            t=tot[of(k)];t[2]+=o;t[3]+=w
            if n==len(sd)-1:t[0]+=o;t[1]+=w
    return {'home':{k:v for k,v in mk['home'].items() if of(k)==p},'sd':[{'d':D['d'],'h':{k:v for k,v in D['h'].items() if of(k)==p}} for D in sd],'tot':tot,'last':mk['days'][-1]['d'] if mk['days'] else ''}
def add(mk,x):
    D=x['day'];N=len(mk['team']);err=[]
    for k in('span','views','users','kr','search','social','posts','reach','react','orders','sales'):
        if k not in D['sum']:err.append('sum.'+k)
    if len(D['run'])<10 or any(not(1<=r[0]<=100 and r[1] in(0,1,2,3) and r[2]) for r in D['run']):err.append('run')
    if sorted(r[0] for r in D['ideas'])!=list(range(1,N+1)):err.append('ideas: 팀마다 하나')
    if any(r[2] not in(0,1,2,3) or not r[1] or not r[3] for r in D['ideas']):err.append('ideas: 판정과 까닭')
    if sum(r[2] in(1,2) for r in D['ideas'])>12:err.append('ideas: 승인은 12개까지')
    old={r[1] for d in mk['days'][-14:] if d['d']!=D['d'] for r in d['ideas']};dup=[r[0] for r in D['ideas'] if r[1] in old]
    if dup:err.append(f'ideas: 지난 14일과 같은 아이디어 {dup}')
    H=x.get('orders',{});bad=[k for k,v in H.items() if not CODE.match(k) or len(v)!=2 or min(v)<0]
    if bad:err.append(f'orders: 홈 코드나 숫자 {bad[:5]}')
    if sum(v[0] for v in H.values())!=D['sum']['orders'] or sum(v[1] for v in H.values())!=D['sum']['sales']:err.append('orders: 홈마다 더한 값이 sum.orders, sum.sales 와 다름(어느 홈인지 모르는 주문은 H06-023(지팍스 오르빗 첫 화면)에 넣는다)')
    if [k for k in x.get('home',{}) if not CODE.match(k)]:err.append('home: 홈 코드')
    I=x.get('items',{});bad=[k for k,v in I.items() if not re.fullmatch(r'[A-Z0-9-]{3,40}',k) or len(v)!=2]
    if bad:err.append(f'items: 상품 코드와 [수량, 받은 돈] {bad[:5]}')
    if sum(v[1] for v in I.values())!=D['sum']['sales']:err.append('items: 상품 코드마다 적은 돈의 합이 sum.sales 와 다름(상품 관제가 이 값으로 순위를 매긴다)')
    B=x.get('b2b',[]);bad=[r.get('id') for r in B if set(r)-{'id','d','seg','pk','st','won','c'} or not re.fullmatch(r'B\d{6}-\d{4}-[A-Z0-9]{1,3}',str(r.get('id'))) or r.get('seg') not in range(6) or r.get('pk') not in range(36) or r.get('st') not in range(5) or not re.fullmatch(r'\d{4}-\d\d-\d\d',str(r.get('d'))) or (r.get('won') or 0)<0 or r['st']==3 and not(r.get('won') and r.get('c'))]
    if bad:err.append(f'b2b: 접수번호·구분·묶음·단계·계약 금액 {bad[:5]} (기관 이름과 연락처는 넣지 않는다)')
    N1={' '.join(q for q in y[:2] if q):y for y in mk.get('loc',[])};bad=[k for k,v in x.get('loc',{}).items() if k not in N1 or len(v)!=2 or v[0] not in range(4) or not re.fullmatch(r'\d{4}-\d\d-\d\d',str(v[1]))]
    if bad:err.append(f'loc: 자치단체 이름, 단계, 날짜 {bad[:5]}')
    if err:raise SystemExit('고칠 것: '+', '.join(err))
    q={r['id']:r for r in mk.get('b2b',[])};[q.setdefault(r['id'],{}).update(r) for r in B];mk['b2b']=sorted(q.values(),key=lambda r:(r['d'],r['id']));mk['b2bd']=D['d']
    for k,v in x.get('loc',{}).items():N1[k][3:]=v
    mk['days']=sorted([d for d in mk['days'] if d['d']!=D['d']]+[D],key=lambda d:d['d'])[-400:];mk['home'].update(x.get('home',{}))
    if I:mk['pd']=sorted([d for d in mk.get('pd',[]) if d['d']!=D['d']]+[{'d':D['d'],'i':I}],key=lambda d:d['d'])[-400:]
    mk['sd']=sorted([d for d in mk.get('sd',[]) if d['d']!=D['d']]+[{'d':D['d'],'h':H}],key=lambda d:d['d'])[-400:];return mk
def did(s,n):
    h=2166136261
    for c in ' '.join(n.split()):h=((h^ord(c))*16777619)&0xffffffff
    r=''
    while h:h,k=divmod(h,36);r='0123456789abcdefghijklmnopqrstuvwxyz'[k]+r
    return f'{s}-{r or 0}'
def prop(mk,x):
    err=[];dt=lambda d:re.fullmatch(r'\d{4}-\d\d-\d\d',str(d))
    for r in x['deal']:
        if r.get('s') not in range(14) or not r.get('n') or r['id']!=did(r['s'],r['n']) or not r.get('ev'):err.append(str(r.get('n')))
        for v in r.get('ev',[]):
            if v.get('t') not in range(6) or not dt(v.get('d')) or v['t']==4 and not v.get('w'):err.append(f"{r.get('n')} {v.get('d')}")
            if re.search(r'01\d[- .]?\d{3,4}[- .]?\d{4}|[\w.]+@[\w.]+|\d{6}-\d{7}',str(v.get('m',''))):err.append(f"{r.get('n')} 내용에 연락처")
    if any(not dt(d.get('d')) for d in x.get('day',[])):err.append('day')
    if err:raise SystemExit('고칠 것: '+', '.join(err[:8]))
    mk['prop']={'deal':[{k:r[k] for k in('id','s','n','ev')} for r in x['deal']],'day':sorted(x.get('day',[]),key=lambda d:d['d'],reverse=True)[:30]};return mk
def globc(x):
    err=[];dt=lambda d:re.fullmatch(r'\d{4}-\d\d-\d\d',str(d));P=x.get('price');ids={r['id'] for r in x['part']}
    if P and (len(P['pk'])!=5 or P['pk']!=sorted(set(P['pk'])) or not P['pk'][0]<=P['y2']<=P['pk'][4] or not 0<P['app'][0]<=P['app'][1]<P['pk'][0] or not 0<P['fee'][0]<=P['fee'][1] or not 0<P['quota'][0]<P['quota'][1] or any(not 0<=s<=100 for s in P['share']) or any(not P['pk'][0]<v<P['pk'][4] for v in P.get('pk2',[])) or any(len(f)!=2 or not 0<f[0]<=f[1] for f in P.get('cof',{}).values()) or not 0<P.get('free',20)<100-P['share'][0] or not 0<P.get('dn',40)<100):err.append('price')
    for r in x['part']:
        if not re.fullmatch(r'[A-Z]{2}-(\d{3}|F\d{2,3})',r['id']) or bool(r.get('fr'))!=(r['id'][3]=='F') or r['id'][:2].lower()!=r['c'] or not dt(r['d']) or r['st'] not in(1,2):err.append(r['id'])
    for r in x['sale']:
        if not dt(r['d']) or not r['w']>0 or r['t'] not in('판매','환불') or r['st'] not in(0,1,2) or r['p'] and r['p'] not in ids or not 0<=r['sh']<=100:err.append(r['id'])
    if err:raise SystemExit('고칠 것: '+', '.join(err[:8]))
    return x
if __name__=='__main__':
    if sys.argv[1]=='glob':
        M=unseal(json.load(open(sys.argv[2],encoding='utf8')));M['glob']=globc(json.load(open(sys.argv[3],encoding='utf8')));json.dump(seal(M),open(sys.argv[2],'w',encoding='utf8'),separators=(',',':'));print('파트너',len(M['glob']['part']),'판매',len(M['glob']['sale']));raise SystemExit
    if sys.argv[1]=='price':
        x=globc(json.load(open(sys.argv[2],encoding='utf8')));o=json.load(open(sys.argv[3],encoding='utf8'));n=dict(o,**{k:x['price'][k] for k in('pk','pk2','y2','app','fee','quota','share','cof','free','dn','mo') if k in x['price']},co=x['price'].get('co',{})) if x.get('price') else dict(o)
        n['sold']={};[n['sold'].__setitem__(r['c'],n['sold'].get(r['c'],0)+1) for r in x['part'] if not r.get('fr')]
        if n==o:print('그대로');raise SystemExit
        import datetime;n['v']=str((datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=9)).date());json.dump(n,open(sys.argv[3],'w',encoding='utf8'),ensure_ascii=False,indent=1);print('바뀜');raise SystemExit
    if sys.argv[1]=='id':print(did(int(sys.argv[2]),sys.argv[3]));raise SystemExit
    if sys.argv[1]=='prop':
        M=prop(unseal(json.load(open(sys.argv[2],encoding='utf8'))),json.load(open(sys.argv[3],encoding='utf8')));json.dump(seal(M),open(sys.argv[2],'w',encoding='utf8'),separators=(',',':'));print('기관',len(M['prop']['deal']));raise SystemExit
    if sys.argv[1]=='split':   # python3 tower.py split 통합mk.json 타워mk.json 1~5   (TOWER_KEY=통합 열쇠, TOWER_KEY2=그 타워 열쇠)
        a,c,n=sys.argv[2:5];M=unseal(json.load(open(a,encoding='utf8')));os.environ['TOWER_KEY']=os.environ['TOWER_KEY2'];X=unseal(json.load(open(c,encoding='utf8')));X.update(part(M,int(n)-1));json.dump(seal(X),open(c,'w',encoding='utf8'),separators=(',',':'));print('타워',n,'홈',len(X['home']),'날',len(X['sd']));raise SystemExit
    m,i,o=sys.argv[1:4];d=json.load(open(i,encoding='utf8'))
    if m=='add':
        r=add(unseal(d),json.load(open(o,encoding='utf8')));json.dump(seal(r),open(i,'w',encoding='utf8'),separators=(',',':'));print('기록한 날',len(r['days']));raise SystemExit
    json.dump(seal(d) if m=='seal' else unseal(d),open(o,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
