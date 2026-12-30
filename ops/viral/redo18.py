#!/usr/bin/env python3
"""12월에 못 올라간 카드형 영상을 실제 화면과 목소리로 다시 만든 것(2026-12-30 대표 승인). python3 redo18.py → plans/*.json
남은 것: content creator meditour matgim guard webstudio / 슈퍼앱 day money card voice due new12 sub install"""
import json,os
C='js document.documentElement.style.scrollBehavior="auto";document.head.insertAdjacentHTML("beforeend","<style>header,nav,.fb,.skip{display:none!important}*{animation:none!important;transition:none!important}%s</style>");document.querySelectorAll("body *").forEach(e=>{if(getComputedStyle(e).position=="fixed")e.remove()})'
at=lambda s,dy=-14:f'js window.scrollTo(0,document.querySelector(`{s}`).getBoundingClientRect().top+scrollY+({dy}))'
def v(s,x):return f'js (e=>{{e.value=`{x}`;e.dispatchEvent(new Event("input",{{bubbles:true}}));e.dispatchEvent(new Event("change",{{bubbles:true}}))}})(document.querySelector(`{s}`))'
ck=lambda *a:'js '+';'.join(f'document.querySelector(`{s}`).click()' for s in a)
def P(id,home,css,title,desc,tags,col,th,sc,end,src,vw=(300,330),url=None):
    S=[]
    for n,(cap,say,do,*rd) in enumerate(sc):
        d=dict(cap=cap,say=say,do=([f'goto /{home}',C%css] if n==0 else [])+do)
        if n==0:d['view']=list(vw)
        if rd:d['read']=rd[0]
        S.append(d)
    S.append(dict(end=1,cap=end[0],url=url or 'gipax.kr/'+id.rsplit('-',1)[0],say=end[1]))
    json.dump(dict(id=id,trim=1,title=title,desc=desc,tags=tags,color=col[0],ink=col[1],accent=col[2],thumb=th,sources=[src],scenes=S),open(os.path.join(os.path.dirname(os.path.abspath(__file__)),f'plans/{id}.json'),'w'),ensure_ascii=False,indent=1)
my=lambda h:dict(value='화면 속 예시 계산',source=f'gipax.kr/{h} 화면',date='2026-12-30')
BIG='.tool *{font-size:18px!important}.tool .out b{font-size:26px!important}.tool h3{font-size:22px!important}.kick,.tool>p{display:none!important}.rc,.rc *{font:700 17.5px/1.85 sans-serif!important;white-space:nowrap;letter-spacing:-.07em}.rc div:first-child{display:none!important}.tool .out,.tool .out small{font-size:21.5px!important;line-height:1.6!important;font-weight:700!important}'
if __name__=='__main__':
    P('kbeauty-1','kbeauty.html',BIG,'22달러에 판 화장품, 내 손에 얼마 남을까요?','원가와 판매가, 무게를 넣으면 수수료와 배송비를 뺀 남는 돈을 어림합니다. 환율 1,400원, 판매 수수료 15%, 광고 10%, 반품 3%, 대행 수수료 10% 등 화면에 적힌 가정으로 셈한 예시이며 실제와 다를 수 있습니다.',['화장품수출','K뷰티','아마존','온라인판매','중소기업'],('#fde4ee','#33101f','#a3124f'),['22달러 팔면','얼마 남을까?'],[
      (['22달러에 팔면','얼마가 남을까요?'],'이십이 달러짜리 화장품, 얼마가 남을까요?',[at('#t-rev')]),
      (['수수료, 광고비','배송비를 빼면'],'먼저 수수료와 배송비를 계산합니다.',[at('#rc-o',-8)]),
      (['남는 돈','4달러 15센트'],'이 예시에서 남는 돈은 사 달러 십오 센트입니다.',[at('#rc-o .tot',-250)]),
      (['값을 바꾸면','바로 다시 셉니다'],'삼십 달러로 바꾸면 결과도 바뀝니다.',[v('#rc-p',30),at('#rc-o .tot',-250)])],
      (['무료로','팔기 전에 계산'],'지금 무료로 계산해 보세요. 지팍스 뷰티수출관.'),my('kbeauty'))
    P('dub-1','dub.html',BIG,'외국어 자막, 너무 빨리 지나가지 않나요?','자막 문장과 화면에 떠 있는 시간을 넣으면 초당 몇 글자인지 세어 읽을 수 있는 속도인지 알려 줍니다. 기준은 바꿀 수 있는 참고값입니다. 화면 속 문장은 예시입니다.',['자막','유튜브자막','영상편집','크리에이터','해외진출'],('#fff0b8','#14142b','#3a2fb0'),['이 자막','읽을 수 있나?'],[
      (['외국어 자막','너무 빠르지 않나요?'],'외국어 자막, 너무 빨리 지나가지 않나요?',[at('#d-cps')]),
      (['초당 20자','너무 빠릅니다'],'일 초에 스무 글자, 읽기에는 너무 빠릅니다.',[at('#c-o',-90)]),
      (['4초로 늘리면','읽을 만합니다'],'보여 주는 시간을 사 초로 늘리면 달라집니다.',[v('#c-s',4),at('#c-o',-90)]),
      (['더빙하면 안 되는','영상도 걸러 줍니다'],'더빙하면 안 되는 영상인지도 먼저 걸러 줍니다.',[at('#d-no')])],
      (['무료로','올리기 전에'],'올리기 전에 무료로 확인하세요. 지팍스 다국어 영상.'),my('dub'))
    f='#p-notice [name=%s]'
    P('hellawyer-1','hellawyer/index.html','.doc,.doc *{font-size:17px!important;font-weight:600!important}.panel *{font-size:18px!important}','빌려준 돈 돌려 달라는 글, 어떻게 쓰나요?','받는 사람, 있었던 일, 요청할 것을 적으면 내용증명 표준 양식의 빈칸이 채워집니다. 내 사정에 맞는지는 살펴 주지 않으니 중요한 문서는 변호사 확인을 받으세요. 상담은 대한법률구조공단 132. 화면 속 이름과 금액은 예시입니다.',['내용증명','내용증명양식','빌려준돈','사장님','서식'],('#fbe9d6','#14213d','#a8380b'),['돌려 달라는 글','어떻게 쓰지?'],[
      (['돌려 달라는 글','어떻게 쓰나요?'],'빌려준 돈 돌려 달라는 글, 어떻게 쓰나요?',[v(f%'from','김하늘'),v(f%'to','박바다'),v(f%'title','빌려준 돈 반환 요청'),v(f%'facts','2026. 3. 1. 귀하에게 300만 원을 빌려주었고, 갚기로 한 날은 2026. 9. 30.입니다.'),v(f%'ask','300만 원을 아래 계좌로 돌려주시기 바랍니다.'),at(f%'title',-44)]),
      (['있었던 일을','날짜 순서로'],'있었던 일은 날짜 순서대로 사실만 적습니다.',[at(f%'facts',-60)]),
      (['요청할 것','한 문장으로'],'요청할 것은 한 문장이면 됩니다.',['js document.querySelectorAll(`#p-notice [type=date]`).forEach((e,i)=>{e.type=`text`;e.value=[`2027. 1. 20.`,`2027. 1. 4.`][i]})',at(f%'ask',-60)]),
      (['표준 양식에','채워집니다'],'누르면 표준 양식의 빈칸이 채워집니다.',['js document.querySelectorAll(`#p-notice [name=due],#p-notice [name=date]`).forEach((e,i)=>{e.type=`date`;e.value=[`2027-01-20`,`2027-01-04`][i]})',ck('#make'),'wait 300',at('#out',-10)])],
      (['무료로','먼저 써 보세요'],'중요한 일은 변호사 확인도 받으세요. 지팍스 헬로법.'),my('hellawyer'))
    q=lambda i,x:f'#dxf [name=q{i}][value="{x}"]'
    P('unicorn-1','unicorn/index.html','#dxf *{font-size:18px!important}.res p{font-size:19px!important;font-weight:700!important}.sc{color:#ffd24a!important;-webkit-text-fill-color:#ffd24a!important;background:none!important}.res small,.res>div:first-child{font-size:16px!important}','크게 자란 회사의 공통점, 우리는 몇 가지일까요?','열 가지 질문에 예와 아니오로 답하면 크게 자란 회사들의 공통점 가운데 몇 가지를 갖췄는지 보여 줍니다. 답은 저장하지 않습니다. 참고용 자가 점검이며 투자 유치나 지원 사업 선정을 뜻하지 않습니다.',['스타트업','창업','사장님','중소기업','자가진단'],('#e6dcff','#1a1238','#5a1fb0'),['우리 회사는','몇 가지일까?'],[
      (['크게 자란 회사의','공통점, 몇 가지?'],'크게 자란 회사의 공통점, 우리는 몇 가지일까요?',[at('#dxf')]),
      (['예, 아니오만','누르면 됩니다'],'예, 아니오만 누르면 됩니다.',[ck(q(0,1),q(1,1),q(2,0)),at('#dxf .q:nth-child(2)',-8)]),
      (['매주 숫자를','보고 있나요?'],'마지막 질문은 매주 숫자를 보고 있느냐입니다.',[ck(q(3,0),q(4,0),q(5,1),q(6,1),q(7,0),q(8,0),q(9,1)),at('#dxf .q:nth-child(9)',-8)]),
      (['열 가지 중','다섯 가지'],'이 예시는 열 가지 가운데 다섯 가지를 갖췄습니다.',[at('.res',-8)])],
      (['무료로','2분이면 됩니다'],'무료로 이 분이면 됩니다. 지팍스 유니콘 준비 진단.'),my('unicorn'))
