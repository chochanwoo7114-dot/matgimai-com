"""모든 홈과 앱 정상 가동 100가지. python3 health100.py 결과폴더 [--no-live] [--part i/n]"""
import asyncio,json,os,sys,time,subprocess,re,collections
import must,screen,live
from checks import L as CL
SC=[2,6,8,10,12,13,14,15,18,20,21,22,23,24,25,26,27,28,29,30,31,34,35,36,37,38,40,43,44,45,46,47,48,49,50,52,53,54,55,57,59,62,63,65,66,67,68,71,72,73,78,87,94,95,96]
NAME={}
for i,k in enumerate(SC):NAME[300+k]=CL[(k-1)//10][(k-1)%10]
for i,x in enumerate(must.MUST):NAME[i+1]=x
for i,x in enumerate(must.SAFE):
    if i!=13:NAME[101+i]=x
for i,x in enumerate(live.LIVE):NAME[201+i]=x
assert len(NAME)==100,len(NAME)
ORDER=sorted(NAME,key=lambda k:(k//100)!=2 and (k//100)!=3 and k or k);NO={k:i+1 for i,k in enumerate([*range(201,212),*[300+k for k in SC],*range(1,21),*[101+i for i in range(15) if i!=13]])}
HARD={115,101,102,103,104,109,113,201,203,343,344,348,350,353}  # 바로 되돌릴 만큼 급한 것
if __name__=='__main__':
    out=sys.argv[1];os.makedirs(out,exist_ok=True);t=time.time()
    if '--list' in sys.argv:
        for k,n in sorted(NO.items(),key=lambda x:x[1]):print(n,NAME[k]);
        sys.exit()
    H=[u for u in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'homes.json'))) if screen.local(u)];F=collections.defaultdict(list)
    asyncio.run(screen.main(H,out+'/screen.json'))
    for u,r in json.load(open(out+'/screen.json')).items():
        for k,v in r.items():
            if k.isdigit() and int(k) in SC:F[u].append([300+int(k),v])
            elif k=='1':F[u].append([115,v])
    sys.argv=['must',out+'/must.json'];asyncio.run(must.main())
    M=json.load(open(out+'/must.json'))
    for u,v in M['fail'].items():F[u]+=v
    n=0
    if os.environ.get('LIVE','1')=='1':
        X,n=live.run()
        for u,v in X.items():F[u]+=v
    sha={os.path.basename(r):subprocess.run(['git','-C',r,'rev-parse','HEAD'],capture_output=True,text=True).stdout.strip() for r in set(must.ROOT.values())}
    fail={u:[[NO.get(k,0),k,NAME.get(k,''),str(d)[:90]] for k,d in v] for u,v in F.items() if v}
    c=collections.Counter(x[0] for v in fail.values() for x in v)
    rep={'at':time.strftime('%Y-%m-%d %H:%M',time.gmtime(time.time()+32400)),'homes':len(H),'screens':M['n'],'files':n,'min':round((time.time()-t)/60),'fail':fail,'sha':sha,'hard':sum(any(x[1] in HARD for x in v) for v in fail.values())}
    json.dump(rep,open(out+'/health.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
    print(f"정상 가동 100: 홈·앱 {len(H)}곳, 화면 {M['n']}개, 파일 {n}개 / 문제 있는 곳 {len(fail)}, 급한 곳 {rep['hard']} / {rep['min']}분")
    for k,m in c.most_common(30):print(k,next(x[2] for v in fail.values() for x in v if x[0]==k),m,[u.split('//')[-1] for u,v in fail.items() if any(x[0]==k for x in v)][:3],next(x[3] for v in fail.values() for x in v if x[0]==k))
