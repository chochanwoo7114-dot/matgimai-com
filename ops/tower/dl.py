"""타워 '다운로드' 메뉴에 파일을 잠가 넣는 도구. 열쇠는 환경 변수 TOWER_KEY 로만 받는다(파일에 적지 않는다).
  python3 dl.py add  <작업폴더> 파일 '갈래' '설명' [0 국내|1 24개국|2 공통]   파일을 잠그고 목록에 더한다. 이름이 같으면 새 판으로 바꾼다
  python3 dl.py pc   <작업폴더> '파일이름' '갈래' '설명' '컴퓨터 폴더' 크기 [0|1|2]   올리지 않고 어디 있는지만 적는다
  python3 dl.py list <작업폴더>
작업폴더에는 타워 아티팩트의 dl/cat.json 을 먼저 받아 cat.json 으로 둔다(없으면 새로 만든다). 끝나면 작업폴더의 cat.json 과 새 .bin 을 dl/ 아래에 올린다.
한 조각은 20MB. 한 번에 64MB, 아티팩트 전체 256MB 까지다. 큰 묶음(60MB 넘는 것)은 pc 로 적고 컴퓨터에만 둔다. 열쇠 파일과 상품 원본은 넣지 않는다.
둘 곳(2026-12-29 대표 승인): 3MB 넘는 영상과 5MB 넘는 묶음은 'GIP 자료 창고 2'(아티팩트 bb6dfee5-ed86-496b-8f31-b28fff2c991e)의 f/ 와 list.json 에 넣고, 타워에는 pc 로 있는 곳만 적는다. 창고가 230MB를 넘으면 창고 3을 같은 모양으로 만든다. 30MB 넘는 영상 원본은 구글 드라이브, 유튜브에 올린 영상은 주소만 적는다. 영상은 .mp4, 나머지는 .bin 이름으로 올린다."""
import sys,os,json,gzip,base64,hashlib,hmac,secrets,datetime
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
K=hmac.new(base64.b64decode(os.environ['TOWER_KEY']),b'gip-dl',hashlib.sha256).digest();A=AESGCM(K);b=lambda x:base64.b64encode(x).decode();P=20*1024*1024
def load(d):
    f=d+'/cat.json'
    if not os.path.exists(f):return []
    j=json.load(open(f));return json.loads(gzip.decompress(A.decrypt(base64.b64decode(j['iv']),base64.b64decode(j['ct']),None)))
def save(d,c):
    iv=secrets.token_bytes(12);json.dump({'v':1,'iv':b(iv),'ct':b(A.encrypt(iv,gzip.compress(json.dumps(c,ensure_ascii=False).encode(),9),None))},open(d+'/cat.json','w'))
def put(c,e):
    c[:]=[x for x in c if x['n']!=e['n']];c.append(e)
def main():
    m,d=sys.argv[1:3];c=load(d);today=(datetime.datetime.utcnow()+datetime.timedelta(hours=9)).strftime('%Y-%m-%d')
    if m=='add':
        f,g,t=sys.argv[3:6];k=int(sys.argv[6]) if len(sys.argv)>6 else 2;n=os.path.basename(f);x=open(f,'rb').read()
        if 'DL_MASTER' in n or n.startswith('상품_원본'):sys.exit('넣지 않는 파일입니다: '+n)
        h=hashlib.sha256(x).hexdigest()[:12];ps=[]
        for i in range(0,len(x),P):
            q=f'{h}-{i//P}.bin';iv=secrets.token_bytes(12);open(f'{d}/{q}','wb').write(iv+A.encrypt(iv,x[i:i+P],None));ps.append(q)
        put(c,dict(n=n,g=g,t=t,k=k,z=len(x),d=today,p=ps));save(d,c);print('넣음',n,len(ps),'조각')
    elif m=='pc':
        n,g,t,w,z=sys.argv[3:8];put(c,dict(n=n,g=g,t=t,k=int(sys.argv[8]) if len(sys.argv)>8 else 2,z=int(z),d=today,w=w));save(d,c)
    else:
        for x in c:print(x['d'],x['g'],x['n'],x['z'],x.get('p') or x.get('w'))
if __name__=='__main__':main()
