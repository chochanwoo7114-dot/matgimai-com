"""GIP 컨트롤 타워 잠금 도구. 열쇠는 파일에 적지 않고 환경 변수 TOWER_KEY(base64, 32바이트)로만 받는다.
  python3 tower.py open  tower.json out.json     잠긴 파일을 푼다
  python3 tower.py seal  in.json    tower.json   잠근다
  python3 tower.py add   mk.json    day.json     하루 기록을 더하고 mk.json 을 다시 잠근다
열쇠와 푼 내용은 이 저장소에 올리지 않는다. day.json = {"day":{d,sum,ch,run,ideas,note,next},"home":{코드:{v,u,f,s,d,span}},"orders":{코드:[주문 수, 매출 원]},"b2b":[{"id":접수번호,"d":신청한 날,"seg":0~5,"pk":0~35(31~35 는 자치단체 100·200·300·400·500종),"st":0 신청/1 제안서 보냄/2 상담 중/3 계약/4 성사 안 됨,"won":계약 금액(부가세 뺀 원),"c":계약한 날}],"loc":{"경기도 가평군":[0 준비됨/1 보냄/2 답 받음/3 계약, 날짜]}}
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
    if sum(v[0] for v in H.values())!=D['sum']['orders'] or sum(v[1] for v in H.values())!=D['sum']['sales']:err.append('orders: 홈마다 더한 값이 sum.orders, sum.sales 와 다름(어느 홈인지 모르는 주문은 H06-023(지팍스 첫 화면)에 넣는다)')
    if [k for k in x.get('home',{}) if not CODE.match(k)]:err.append('home: 홈 코드')
    B=x.get('b2b',[]);bad=[r.get('id') for r in B if set(r)-{'id','d','seg','pk','st','won','c'} or not re.fullmatch(r'B\d{6}-\d{4}-[A-Z0-9]{1,3}',str(r.get('id'))) or r.get('seg') not in range(6) or r.get('pk') not in range(36) or r.get('st') not in range(5) or not re.fullmatch(r'\d{4}-\d\d-\d\d',str(r.get('d'))) or (r.get('won') or 0)<0 or r['st']==3 and not(r.get('won') and r.get('c'))]
    if bad:err.append(f'b2b: 접수번호·구분·묶음·단계·계약 금액 {bad[:5]} (기관 이름과 연락처는 넣지 않는다)')
    N1={' '.join(q for q in y[:2] if q):y for y in mk.get('loc',[])};bad=[k for k,v in x.get('loc',{}).items() if k not in N1 or len(v)!=2 or v[0] not in range(4) or not re.fullmatch(r'\d{4}-\d\d-\d\d',str(v[1]))]
    if bad:err.append(f'loc: 자치단체 이름, 단계, 날짜 {bad[:5]}')
    if err:raise SystemExit('고칠 것: '+', '.join(err))
    q={r['id']:r for r in mk.get('b2b',[])};[q.setdefault(r['id'],{}).update(r) for r in B];mk['b2b']=sorted(q.values(),key=lambda r:(r['d'],r['id']));mk['b2bd']=D['d']
    for k,v in x.get('loc',{}).items():N1[k][3:]=v
    mk['days']=sorted([d for d in mk['days'] if d['d']!=D['d']]+[D],key=lambda d:d['d'])[-400:];mk['home'].update(x.get('home',{}))
    mk['sd']=sorted([d for d in mk.get('sd',[]) if d['d']!=D['d']]+[{'d':D['d'],'h':H}],key=lambda d:d['d'])[-400:];return mk
if __name__=='__main__':
    if sys.argv[1]=='split':   # python3 tower.py split 통합mk.json 타워mk.json 1~5   (TOWER_KEY=통합 열쇠, TOWER_KEY2=그 타워 열쇠)
        a,c,n=sys.argv[2:5];M=unseal(json.load(open(a,encoding='utf8')));os.environ['TOWER_KEY']=os.environ['TOWER_KEY2'];X=unseal(json.load(open(c,encoding='utf8')));X.update(part(M,int(n)-1));json.dump(seal(X),open(c,'w',encoding='utf8'),separators=(',',':'));print('타워',n,'홈',len(X['home']),'날',len(X['sd']));raise SystemExit
    m,i,o=sys.argv[1:4];d=json.load(open(i,encoding='utf8'))
    if m=='add':
        r=add(unseal(d),json.load(open(o,encoding='utf8')));json.dump(seal(r),open(i,'w',encoding='utf8'),separators=(',',':'));print('기록한 날',len(r['days']));raise SystemExit
    json.dump(seal(d) if m=='seal' else unseal(d),open(o,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
