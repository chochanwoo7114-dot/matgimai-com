import re,json,sys,html
sys.path.insert(0,'/home/claude/syn')
import merge
from playwright.sync_api import sync_playwright
mp=json.load(open('/home/claude/syn/map.json'))
FORB=['수익을 보장합니다','원금 보장','원금보장','반드시 오릅','매수 추천','100% 수익']
INV={'intel','qlens','radar','dojo','mega','allacc','plus','morning','five','fin','kids'}
NAMES=["문서 형식(doctype)","제목(title)","검색 설명(description)","모바일 화면 설정(viewport)","한국어 표시(lang=ko)","스크립트 오류 0건","휴대폰 가로 넘침 없음","PC 가로 넘침 없음","하단 패밀리 링크 24개","패밀리 표기 'GIP FAMILY 24'","패밀리 줄 하단 배치","시너지 목록 24개","'39개 홈페이지' 옛 문구 없음","배너 24개·통합된 곳 없음","통합 탭 1개씩 표시","통합 안내 띠(통합된 곳만)","패밀리 줄에 통합된 사이트 없음","이미지 대체 글(alt)","로컬 경로(file:///) 없음","보안 안 된 http 리소스 없음","대제목(h1) 있음","패밀리 링크 터치 크기 24px 이상","중복 id 없음","투자 사이트 '투자 권유 아님' 고지","과장·보장 표현 없음","대표 전화 02-783-3114 일치","마크·브랜드 간격 40px","휴대폰 배너 4개 묶음","상단 후킹 바(대표 사이트)","HTML 4MB 이하"]
def run(page,s,key,absorbed):
    r={}
    r[1]=s.lstrip()[:15].lower().startswith('<!doctype html')
    r[2]=bool(re.search(r'<title>[^<]{3,}</title>',s))
    r[3]='name="description"' in s
    r[4]='name="viewport"' in s
    r[5]=bool(re.search(r'<html[^>]*lang="ko',s))
    return r
res={}
with sync_playwright() as p:
    b=p.chromium.launch()
    for row in mp:
        k=row['key']; f='/home/claude/syn/'+row['out']; s=open(f).read(); ab=k in merge.MERGE
        r=run(None,s,k,ab); errs=[]
        pg=b.new_page(viewport={'width':390,'height':800}); pg.on('pageerror',lambda e:errs.append(str(e)[:100]))
        pg.goto('file://'+f); pg.wait_for_timeout(500)
        J=pg.evaluate("""()=>{const st=document.getElementById('gip-top39');const t=st.getBoundingClientRect().top+scrollY;
        const ids={};let dup=0;document.querySelectorAll('[id]').forEach(e=>{if(ids[e.id])dup++;ids[e.id]=1});
        const imgs=[...document.querySelectorAll('img')].filter(i=>!i.hasAttribute('alt')).length;
        const tap=[...st.querySelectorAll('a')].every(a=>a.getBoundingClientRect().height>=24);
        const mg=document.getElementById('gip-merged');let mgok=true;if(mg){const bs=[...mg.querySelectorAll('.mg-tabs button')];mgok=[...mg.querySelectorAll('.mg-p')].filter(x=>!x.hidden).length===1;if(bs[1]){bs[1].click();mgok=mgok&&!mg.querySelectorAll('.mg-p')[1].hidden}}
        return {sw:document.documentElement.scrollWidth,n:st.querySelectorAll('a').length,lab:st.querySelector('strong').textContent,pos:t/document.body.scrollHeight,
        syn:document.querySelectorAll('#gip-syn39 details li').length,txt:document.body.innerText,imgs,dup,tap,mgok,h1:document.querySelectorAll('h1').length,
        stripHrefs:[...st.querySelectorAll('a')].map(a=>a.href),banH:[...document.querySelectorAll('section.gbw li a')].map(a=>a.getAttribute('href')),m4:document.querySelectorAll('section[id^=gip-banners-m]').length,nb:document.querySelectorAll('section.gbw li:not(:has(.ko:empty))').length}}""")
        pg.close()
        pg2=b.new_page(viewport={'width':1280,'height':900}); pg2.goto('file://'+f); pg2.wait_for_timeout(300); sw2=pg2.evaluate('document.documentElement.scrollWidth'); pg2.close()
        drop=[x.rstrip('/') for x in merge.DROP]
        absorbed_urls=[merge.K0[a][5] for a in merge.MERGE]
        r[6]=len(errs)==0
        r[7]=J['sw']<=391; r[8]=sw2<=1281; r[9]=J['n']==24; r[10]=J['lab']=='GIP FAMILY 24'; r[11]=J['pos']>0.6
        r[12]=J['syn']==24; r[13]='39개 홈페이지' not in J['txt']; r[14]=(not any((h or '').rstrip('/') in drop for h in J['banH'])) and J['nb']==24
        r[15]=J['mgok']; r[16]=(('gip-merge-note' in s)==ab); r[17]=not any(u in absorbed_urls for u in [html.unescape(x) for x in re.findall(r'href="([^"]+)"',re.search(r'<nav id="gip-top39".*?</nav>',s,re.S).group(0))])
        r[18]=J['imgs']==0; r[19]='file:///' not in s; r[20]=not re.search(r'(src|href)="http://',s); r[21]=J['h1']>=1; r[22]=J['tap']; r[23]=J['dup']==0
        r[24]=(k not in INV) or ('투자 권유' in J['txt']); r[25]=not any(w in J['txt'] for w in FORB)
        phones=set(re.findall(r'0\d{1,2}-\d{3,4}-\d{4}',J['txt'])); r[26]=phones<= {'02-783-3114'}
        r[27]='gip-gap-style' in s; r[28]=J['m4']>0 if 'gip-banners-1' in s else True; r[29]=ab or ('gip-hook39' in s); r[30]=len(s.encode())<4*1024*1024
        res[k]={'r':r,'errs':errs[:2],'phones':sorted(phones),'dup':J['dup'],'imgs':J['imgs'],'h1':J['h1']}
    b.close()
json.dump(res,open('/home/claude/qa/qa30_result.json','w'),ensure_ascii=False,indent=1)
fails={}
for k,v in res.items():
    f=[i for i,ok in v['r'].items() if not ok]
    if f: fails[k]=f
print('sites',len(res),'fail sites',len(fails))
from collections import Counter
c=Counter(i for f in fails.values() for i in f)
for i,n in sorted(c.items()): print(i,NAMES[i-1],n, [k for k,f in fails.items() if i in f][:8])
