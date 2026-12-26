# 200홈에서 찾는 상품과 열린 화면 목록을 만든다. 값은 모두 부가세를 더한 값
import json,re,os,subprocess
G='/home/claude/gipax-kr/';L=json.load(open('list.json'))
key=lambda u:re.sub(r'^https?://(www\.)?gipax\.kr','',u).split('#')[0].rstrip('/') or '/'
H={key(x['u']):x['i'] for x in L};H['/tax/pro']=H['/tax/shop']=H['/tax'];H['/hellawyer/store']=H['/hellawyer'];H['https://chochanwoo7114-dot.github.io/gip-reserve/?p=ALL-ACCESS']=1
J=json.loads(subprocess.run(['node','-e',f"global.window={{}};require('{G}pay/products.js');const P=window.GIPAX_PAY;console.log(JSON.stringify({{g:P.groups,on:!!(P.clientKey&&P.confirmUrl)}}))"],capture_output=True,text=True,check=True).stdout)
H['/lease']=160
P=[];miss=set()
def cut(s):
    s=re.sub(r'\s*·?\s*공급가 [\d,]+원 ?\+ ?부가세.*$','',s).replace(' — ',': ').replace('—',', ').strip(' ·');return s
for g in J['g']:
    h=H.get(key(g['home']))
    if not h: miss.add(g['home']);continue
    for i in g['items']: P.append([i['id'],i['name'].replace(' — ',': '),cut(i.get('desc','')),i['price'],h,'/pay/#'+i['id']])
UN={'univ':196,'sme':77,'teum':12,'relief':173}
for p,c,n,d,u,cat in json.load(open(G+'ops/low500/list.json')):
    P.append([c,n,d,p,UN.get(u.strip('/').split('/')[0],36),u])
ids={x[0] for x in P}
for h in json.load(open(G+'app/homes.json'))['homes']:
    i=H.get(key(h['u']));f=G+key(h['u']).strip('/')+'/index.html'
    if not i or '/pay/#' in str([p['u'] for p in h['ps'] if p.get('u')]) or not os.path.exists(f): continue
    if '부가세 별도' not in open(f).read(): continue
    for k,p in enumerate(h['ps']):
        m=re.fullmatch(r'([\d,]+)원',p['p'])
        if m: P.append([f"{key(h['u']).strip('/').upper()}-{k}",p['n'],'',round(int(m[1].replace(',',''))*1.1),i,key(p['u'])+'/'+('#'+p['u'].split('#')[1] if '#' in p['u'] else '')])
b=open(G+'biz/index.html').read();B=json.loads(re.search(r'const P=(\[\[.*?\]\]),S=',b,re.S)[1]);N={x['n']:x for x in L}
for k,x in enumerate(B):
    h=N.get(x[1]);P.append([f'BIZ-{k+1:02d}',x[1],', '.join(x[3])+f'. {x[5]} 기준 1년',round(x[4]*1.1),h['i'] if h and x[1]!='캠퍼스 서식방' else 114,key(h['u'])+'/' if h and x[1]!='캠퍼스 서식방' else f'/biz/#p{k+1}'])
P.append(['BOOK-100','창립 기념책 100쪽','글로 옮기기, 초안, 확인, 편집과 PDF 전자책. 녹음하는 분 5명 기준',21780000,200,'/historybook/'])
for n,p,d in (('작은 곳',4900000,'홈페이지 1곳, 500쪽까지, 한 달에 한 번'),('보통',9900000,'홈페이지 3곳, 모두 3,000쪽까지, 매주'),('큰 곳',19000000,'홈페이지 10곳, 모두 10,000쪽까지, 매주')):
    P.append(['CHECK-'+str(p//100000),'기관 홈페이지 정기 점검, '+n,d+', 1년',round(p*1.1),145,'/sitecheck/#price'])
assert len({x[0] for x in P})==len(P),'코드 겹침'
KW={H.get(key(h['u'])):h.get('kw','') for h in json.load(open(G+'app/homes.json'))['homes']}
A={}
for x in json.load(open(G+'ops/support/all.json'))['items']: A[x[0]]=[x[1],x[2]]
l=json.load(open(G+'homes/list.json'))
for x in l['r']:
    if x[2] and x[2] not in A: A[x[2]]=[x[0],l['h'][x[1]-1] if x[1]!=6 else '']
for x in L: A.pop(key(x['u'])+'/',0)
bad=[u for u in A if u[0]=='/' and not (os.path.exists(G+u.split('#')[0].strip('/')+'/index.html') or os.path.exists(G+u.split('#')[0].strip('/')+'.html') or os.path.exists(G+u.split('#')[0].strip('/')))]
for u in bad: A.pop(u)
A={u:v for u,v in A.items() if key(u) not in H}
if __name__=='__main__':
    print('상품',len(P),'화면',len(A),'없는 화면',bad[:5],len(bad),'홈 못 찾은 묶음',miss);print(P[0],P[460],P[-30]);print([x for x in P if x[4]==128])
    import collections;c=collections.Counter(x[4] for x in P);print('상품 있는 홈',len(c));print([x for x in P if '—' in x[1]+x[2]][:3])
