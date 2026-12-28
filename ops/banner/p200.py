# gipax.kr/200: python3 build.py → python3 p200.py
import json,html,re,os
from PIL import Image
from link import X,G,WHO,DEP,IND
from prod import P as PR,A,KW,J,L,key
D='/home/claude/gipax-kr/200/';e=html.escape;n=len(L);assert n==200
by={x['i']:x for x in L};won=lambda v:f'{v:,}원'
Image.open('sprite.webp').resize((1440,1440),Image.LANCZOS).save(D+'marks.webp',quality=84,method=6)
low={};cnt={}
for p in PR: low[p[4]]=min(low.get(p[4],9e9),p[3]);cnt[p[4]]=cnt.get(p[4],0)+1
OPEN=len(A)+n;PN=len(PR);BOOK=len(json.loads(re.search(r'const BOOKS=(\[.*?\]\]);',open('/home/claude/gipax-kr/reserve.html').read(),re.S)[1]))
json.dump({'p':PR,'a':[[v[0],v[1],u] for u,v in A.items()]},open(D+'find.json','w'),ensure_ascii=False,separators=(',',':'))
Q={'돈이 급히 필요해요':'4 3 32 10 41 13 16 14','직원을 뽑았어요':'128 129 131 132 130 123 152 136','못 받은 돈이 있어요':'5 150 135 26 121','손님을 늘리고 싶어요':'103 97 104 91 111 112 37','부모님이 걱정돼요':'185 165 167 170 187 166 175','집이나 가게를 계약해요':'162 163 160 159 161','서류를 만들어야 해요':'127 126 78 83 107 151 148','창업하려고 해요':'7 45 44 138 56 52','차를 바꾸려고 해요':'17 19 39 38 22 40','회사에 AI를 들이고 싶어요':'61 81 197 60 73 198','민원을 줄이고 싶어요':'184 174 173 142 186 145','협회 회원을 돕고 싶어요':'151 152 42 34 117 77'}
CO={'돈과 지원금':('#0F2A6B','#dfe6f6'),'장사와 창업':('#8a3b00','#fbe6d3'),'배움과 AI':('#5B3A8E','#ebe3f6'),'사무 일':('#1b5e72','#d9ecf1'),'손님과 홍보':('#a01c46','#fadfe7'),'해외와 외국인':('#145ea8','#d8e8f8'),'직원':('#1d6a3c','#dbefe1'),'지킬 것':('#3d4450','#e4e7eb'),'서식과 단체':('#7a5a00','#f8ecc4'),'기관과 학교':('#0d6660','#d5eeeb'),'가족과 생활':('#b0213a','#fde2e2'),'집과 자동차':('#4d5a14','#ebefd2')}
SEC=list(dict.fromkeys(x[0] for x in X))
# 십자 40개를 빈틈없이 끼워 맞춘 자리 (x+3y 가 5의 배수인 칸이 가운데)
pos=[]
for y in range(20):
    c=[x for x in range(10) if (x+3*y)%5==0];pos+= [(x,y) for x in (c if y%2==0 else c[::-1])]
assert len(pos)==40
bg=lambda i:f'--x:{(i-1)%15};--y:{(i-1)//15}'
board=''
for k,((s,t,c,u,l,r,d),(x,y)) in enumerate(zip(X,pos)):
    dk,lt=CO[s];cells=''
    for cl,i,dx,dy in(('u',u,0,-1),('l',l,-1,0),('m',c,0,0),('r',r,1,0),('d',d,0,1)):
        h=by[i];cells+=f'<a class="{cl}" href="{e(h["u"])}" data-i="{i}" style="grid-column:{x+dx+2};grid-row:{y+dy+2}"><i style="{bg(i)}"></i><b>{e(h["n"])}</b></a>'
    board+=f'<section class="x" data-s="{SEC.index(s)}" style="--k:{dk};--l:{lt}"><h3 style="grid-column:{x+2};grid-row:{y+2}">{e(t)}</h3>{cells}</section>'
def rows(lst,kind,key_):
    o=''
    for c,name in lst:
        ids=[i for i in range(1,201) if c in G[i][key_]]
        first=sorted(ids,key=lambda i:(len(G[i][key_]),len(G[i][0]),i))[:12]
        o+=f'<tr><th scope="row"><button type="button" data-f="{kind}:{c}">{e(name)}<span>{len(ids)}곳</span></button></th><td>'+''.join(f'<a href="{e(by[i]["u"])}">{e(by[i]["n"])}</a>' for i in first)+(f'<button type="button" class="mo" data-f="{kind}:{c}">{len(ids)-12}곳 더</button>' if len(ids)>12 else '')+'</td></tr>'
    return f'<table><tbody>{o}</tbody></table>'
secrow=''
for k,s in enumerate(SEC):
    ids=[i for x in X if x[0]==s for i in x[2:]]
    secrow+=f'<tr><th scope="row"><button type="button" data-f="s:{k}">{e(s)}<span>{len(ids)}곳</span></button></th><td>'+''.join(f'<a href="{e(by[i]["u"])}">{e(by[i]["n"])}</a>' for i in ids[:12])+(f'<button type="button" class="mo" data-f="s:{k}">{len(ids)-12}곳 더</button>' if len(ids)>12 else '')+'</td></tr>'
S={i:SEC.index(x[0]) for x in X for i in x[2:]}
extra={8:'대량 구매',15:'신용등급',66:'민원 AI 도입',68:'홈페이지 오류',116:'민원 제안',145:'민원 개인정보 접근성',179:'층간소음 누수 곰팡이 고장 이사',15:'신용등급',3:'보조금',4:'대출 융자',5:'미수금 외상 떼인 돈',11:'실업급여 육아휴직',35:'보험 거절',117:'협회 조합 소식지',121:'변호사 소송 계약서',127:'서식 양식 엑셀',128:'알바 채용',129:'급여 월급',133:'퇴사',142:'민원 공공기관',162:'월세 임대차',164:'아이 어린이 자녀',167:'요양원 요양병원',170:'치매',173:'민원 불편 층간소음 누수',174:'민원 주민 구청 시청',184:'민원 주민센터',190:'책 전자책',191:'책 자서전',192:'소설 책',197:'AI 교육 강의',198:'AI 교육',49:'교육',45:'교육',81:'AI 교육 부서',61:'AI 교육 전환',199:'책 자서전'}
data=json.dumps([[h['n'],h['e'],h['d'],h['u'],S[i],''.join(sorted(G[i][0])),' '.join(sorted(G[i][1]|G[i][2])),(KW.get(i,'')+' '+extra.get(i,'')).strip(),low.get(i,0),cnt.get(i,0)] for i,h in ((i,by[i]) for i in range(1,201))],ensure_ascii=False).replace('<','\\u003c')
XJ=json.dumps([[x[1]]+list(x[2:]) for x in X],ensure_ascii=False)
LB=json.dumps({**{'w:'+c:v for c,v in WHO},**{'d:'+c:v for c,v in DEP},**{'i:'+c:v for c,v in IND},**{f's:{k}':s for k,s in enumerate(SEC)}},ensure_ascii=False)
t='지팍스 200홈: 생활과 회사 일에 필요한 앱을 한곳에서 찾기';de=f'지금 생긴 일이나 필요한 상품을 적으면 홈과 상품을 함께 찾아 드립니다. 개인, 가게, 회사 부서, 협회, 자치단체가 쓰는 홈 200곳과 열린 화면 {OPEN:,}곳을 모았습니다.'
CSS=open('p200.css').read();JS=open('p200.js').read()
import hashlib;VV=hashlib.md5(open(D+'find.json','rb').read()).hexdigest()[:8]
ld=json.dumps({'@context':'https://schema.org','@type':'CollectionPage','name':'지팍스 200홈','url':'https://www.gipax.kr/200/','description':de,'mainEntity':{'@type':'ItemList','numberOfItems':n,'itemListElement':[{'@type':'ListItem','position':i,'name':by[i]['n'],'url':by[i]['u']} for i in range(1,201)]}},ensure_ascii=False)
sit=''.join(f'<button type="button" data-q="{v.replace(" ",",")}">{e(k)}</button>' for k,v in Q.items())
who=''.join(f'<button type="button" data-f="w:{c}">{e(v)}</button>' for c,v in WHO)
open(D+'index.html','w').write(f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t} | 지팍스</title><meta name="description" content="{de}"><link rel="canonical" href="https://www.gipax.kr/200/"><meta property="og:type" content="website"><meta property="og:title" content="지팍스 200홈"><meta property="og:description" content="{de}"><meta property="og:url" content="https://www.gipax.kr/200/"><meta property="og:image" content="https://www.gipax.kr/200/og.png"><meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#0F2A6B"><link rel="icon" href="mark.svg" type="image/svg+xml"><link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin><link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css"><script type="application/ld+json">{ld}</script><style>{CSS}</style></head><body><header class="w top"><a href="./"><img src="mark.svg" alt="" width="42" height="42">지팍스 200홈</a><nav aria-label="메뉴"><a href="#group">묶음으로 찾기</a><a href="#map">연동표</a><a href="/all/">긴 배너로 보기</a></nav></header>
<main><div class="hero"><div class="w"><h1>온 국민 생활에 필요한 앱, 여기 다 모읍니다</h1><p>AI 교육부터 자치단체 민원 개선, 협회와 회사 부서가 쓰는 전용 앱까지. 하고 싶은 일을 그대로 적어 보세요.</p><form id="sf" role="search"><input id="s" type="search" autocomplete="off" placeholder="예: 퇴직금 계산, 부모님 요양원, 민원 줄이기" aria-label="필요한 일이나 상품 찾기"><button>찾기</button></form><div class="who" role="group" aria-label="누가 쓰나요">{who}</div><p class="cnt">지금 열린 홈과 앱 {OPEN:,}곳, 상품 {PN:,}가지, 예약받는 책 {BOOK}종. 홈 5,000곳, 앱 5,000개, 책 1,000권까지 계속 넓혀 갑니다.</p></div></div>
<div class="w"><section id="res" hidden aria-label="찾은 것"><div class="rh"><h2 id="rt" tabindex="-1"></h2><button type="button" id="cl">처음으로</button></div><div class="two"><div><h3 id="hh"></h3><ul id="hl"></ul><button type="button" class="more" id="hm"></button></div><div><h3 id="ph"></h3><p class="pn">카드 결제는 준비 중입니다. 담아서 주문 요청을 보내 주세요.</p><div class="pf" id="pf" role="group" aria-label="값으로 좁히기"><button type="button" data-m="0" aria-pressed="true">모든 값</button><button type="button" data-m="11000">1만 원대까지</button><button type="button" data-m="100000">10만 원까지</button><button type="button" data-m="-1">10만 원 넘는 것</button></div><ul id="pl"></ul><button type="button" class="more" id="pm"></button></div></div><div id="ab"><h3 id="ah"></h3><ul id="al"></ul><button type="button" class="more" id="am"></button></div></section>
<section id="sit"><h2>지금 이런 일이 있으세요?</h2><div class="si">{sit}</div></section>
<section id="group"><h2>묶음으로 찾기</h2><div class="tabs" role="tablist" aria-label="묶는 방법"><button role="tab" id="t0" aria-controls="g0" aria-selected="true">쓰는 곳</button><button role="tab" id="t1" aria-controls="g1" aria-selected="false" tabindex="-1">업종</button><button role="tab" id="t2" aria-controls="g2" aria-selected="false" tabindex="-1">회사 부서</button><button role="tab" id="t3" aria-controls="g3" aria-selected="false" tabindex="-1">하는 일</button></div><div role="tabpanel" id="g0" aria-labelledby="t0">{rows(WHO,'w',0)}</div><div role="tabpanel" id="g1" aria-labelledby="t1" hidden>{rows(IND,'i',2)}</div><div role="tabpanel" id="g2" aria-labelledby="t2" hidden>{rows(DEP,'d',1)}</div><div role="tabpanel" id="g3" aria-labelledby="t3" hidden><table><tbody>{secrow}</tbody></table></div></section>
<section id="map"><h2>홈에서 홈으로, 십자 연동표</h2><p>십자 하나가 함께 쓰면 일이 끝나는 홈 다섯 곳입니다. 칸을 누르면 그 홈의 위, 아래, 왼쪽, 오른쪽 홈과 상품이 열립니다.</p><p class="sw">옆으로 밀면 다음 십자가 나옵니다.</p><div class="bw"><div id="bd">{board}</div></div></section></div></main>
<div id="bar" hidden><div class="w"><span id="bt" role="status"></span><button type="button" id="bo">담은 상품 보기</button></div></div>
<dialog id="hd" aria-labelledby="hn"><button type="button" class="cx" data-x>닫기</button><div class="hc"><div id="cr"></div><div><p class="gt" id="hg"></p><h2 id="hn" tabindex="-1"></h2><p id="hdsc"></p><a class="b" id="hu">이 홈 열기</a><h3 id="hq"></h3><ul id="hp"></ul></div></div></dialog>
<dialog id="od" aria-labelledby="ot"><button type="button" class="cx" data-x>닫기</button><h2 id="ot" tabindex="-1">담은 상품</h2><ul id="ol"></ul><p class="sum" id="os"></p><p>카드 결제는 아직 열리지 않았습니다. 주문 요청을 보내시면 담당자가 결제와 받는 방법을 메일로 알려 드립니다. 지금은 돈이 나가지 않고, 요청했다고 꼭 사야 하는 것도 아닙니다.</p><form id="of" novalidate><label>이름<input id="on" maxlength="30" autocomplete="name"></label><label>이메일<input id="oe" type="email" maxlength="80" autocomplete="email"></label><label class="f">회사나 기관 이름(없으면 비워 두세요)<input id="oo" maxlength="60" autocomplete="organization"></label><label class="f">물어볼 것<textarea id="om" maxlength="1000"></textarea></label><label class="ck f"><input type="checkbox" id="oa"><span>[필수] 주문 안내를 보내기 위해 이름, 이메일, 회사나 기관 이름, 적은 내용과 고른 상품을 받습니다. 안내가 끝난 뒤 1년 보관하고 지웁니다. 접수함과 메일함은 GIP 구글 계정(국외 서버)에 있습니다.</span></label><div class="r f"><button class="b" id="ob">주문 요청 보내기</button><button type="button" class="b o" id="oc">글로 복사하기</button></div><p class="f" id="ox" role="status"></p></form></dialog>
<footer><div class="w"><p>판매·운영 지팍스(GIPAX), 대표 조광진, 사업자등록번호 882-01-04477. 통신판매업 신고번호 제2026-서울강남-07366호. 서울 강남구 봉은사로 317, 2층 2426호(논현동, 아모제논현빌딩). <a href="tel:027833114">02-783-3114</a><a href="mailto:news@dailypress.co.kr">news@dailypress.co.kr</a></p><p>적은 값은 부가세를 더한 값입니다. 값은 각 홈에 적힌 것과 같고, 인원이나 곳 수에 따라 달라지는 상품은 견적서로 정합니다.</p><p><a href="/">지팍스</a><a href="/homes/">GIP 슈퍼 홈</a><a href="/pay/#refund">환불 규정</a><a href="/#privacy">개인정보처리방침</a><a href="/#terms">이용약관</a></p></div></footer>
<script>var VV='{VV}',H={data},X={XJ},LB={LB},ON={'true' if J['on'] else 'false'};{JS}</script><script src="https://baroapp.kr/shared/gip-stat.js?v=1" defer></script><script src="https://baroapp.kr/shared/gip-bug.js?v=6" data-gip-bug="lite" data-gip-set="guard" defer></script></body></html>''')
print(n,OPEN,PN,BOOK,os.path.getsize(D+'find.json')//1024,'KB',os.path.getsize(D+'index.html')//1024,'KB')
