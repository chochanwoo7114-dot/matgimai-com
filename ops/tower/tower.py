"""GIP 컨트롤 타워 잠금 도구. 열쇠는 파일에 적지 않고 환경 변수 TOWER_KEY(base64, 32바이트)로만 받는다.
  python3 tower.py open  tower.json out.json     잠긴 파일을 푼다
  python3 tower.py seal  in.json    tower.json   잠근다
  python3 tower.py add   mk.json    day.json     하루 기록을 더하고 mk.json 을 다시 잠근다
열쇠와 푼 내용은 이 저장소에 올리지 않는다. day.json = {"day":{d,sum,ch,run,ideas,note,next},"home":{코드:{v,u,f,s,d,span}}}"""
import sys,os,json,gzip,base64,secrets
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
b=lambda x:base64.b64encode(x).decode()
def key():return base64.b64decode(os.environ['TOWER_KEY'])
def seal(o):
    iv=secrets.token_bytes(12);return {'v':1,'iv':b(iv),'ct':b(AESGCM(key()).encrypt(iv,gzip.compress(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),9),None))}
def unseal(d):return json.loads(gzip.decompress(AESGCM(key()).decrypt(base64.b64decode(d['iv']),base64.b64decode(d['ct']),None)))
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
    if err:raise SystemExit('고칠 것: '+', '.join(err))
    mk['days']=sorted([d for d in mk['days'] if d['d']!=D['d']]+[D],key=lambda d:d['d'])[-400:];mk['home'].update(x.get('home',{}));return mk
if __name__=='__main__':
    m,i,o=sys.argv[1:4];d=json.load(open(i,encoding='utf8'))
    if m=='add':
        r=add(unseal(d),json.load(open(o,encoding='utf8')));json.dump(seal(r),open(i,'w',encoding='utf8'),separators=(',',':'));print('기록한 날',len(r['days']));raise SystemExit
    json.dump(seal(d) if m=='seal' else unseal(d),open(o,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
