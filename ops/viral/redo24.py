#!/usr/bin/env python3
"""12월 18~22일에 못 올라간 24편 가운데 쓸 만한 아홉 편을 실제 화면과 목소리로 다시 만든 것(2026-12-31 00:10 대표 지시). python3 redo24.py → plans/*.json
버린 것: 최저임금(이미 새로 만듦), 통합 구독, 32개 홈, 책, 바로앱, 연말 5가지, 서식 990원(값 광고), 인텔코어와 큐렌즈(투자), 뉴스엔진, 핀게임, 일터새단장, 밤낮상담원(바로 보여 줄 도구 없음), 토정비결"""
from redo18 import P,at,v,ck,my
DT='js document.querySelectorAll("input[type=date]").forEach(e=>{const a=e.value.split("-").map(Number);if(a.length==3){e.type="text";e.value=a[0]+". "+a[1]+". "+a[2]+"."}})'
law=lambda t,u:dict(value=t,source=u,date='2026-12-31')
if __name__=='__main__':
    T='#t-vat *{font-size:18px!important;font-weight:700!important}#t-vat .d{display:none!important}#t-vat h3{font-size:22px!important}'
    P('tax-1','tax/index.html',T,'1월 25일 부가세 신고, 카드 매출만 적으셨나요?','카드, 현금영수증, 세금계산서, 계좌로 받은 돈을 나눠 적고 장부 합계와 맞춰 빠진 돈이 있는지 찾습니다. 2기 확정 신고 기한은 1월 25일입니다. 세액은 계산하지 않으며 신고는 홈택스에서 직접 하세요. 화면 속 금액은 예시입니다.',['부가세','부가가치세신고','개인사업자','사장님','홈택스'],('#fbe6c8','#13233a','#a3340a'),['부가세 신고','빠진 돈 없나?'],[
      (['1월 25일 부가세','빠진 돈 없나요?'],'일월 이십오일 부가세 신고, 빠뜨린 돈은 없나요?',[at('#t-vat')]),
      (['받은 돈을','나눠 적으면'],'카드와 현금영수증, 계산서를 나눠 적습니다.',[v('#va-card','12,000,000'),v('#va-cash','1,500,000'),v('#va-bill','5,500,000'),v('#va-book','20,000,000'),at('#va-cash',-120)]),
      (['장부와 견줘','차이를 찾습니다'],'장부 합계와 견주면 차이가 바로 보입니다.',[ck('#va-go'),'js window.scrollTo(0,document.querySelector("#va-out").getBoundingClientRect().bottom+scrollY-318)']),
      (['계좌로 받은 돈도','신고 대상입니다'],'계좌로 받은 물건값도 신고할 매출입니다.',[at('#va-etc',-60)])],
      (['무료로','신고 전에 확인'],'신고 전에 무료로 맞춰 보세요. 지팍스 세무도움.'),law('2기 확정 신고 기한 1월 25일(부가가치세법 제49조)','https://www.law.go.kr/법령/부가가치세법'))
    B='.clockbox *{font-size:18px!important}.clockbox .dday{font-size:64px!important}.clockbox .bar-l,.clockbox .bar{display:none!important}'
    P('baddon-1','baddon/index.html',B,'3년 지난 외상값, 못 받을 수도 있습니다','돈의 종류와 받기로 한 날을 고르면 받을 권리가 언제까지 이어지는지 세어 줍니다. 상인이 판 물건값의 소멸시효는 3년입니다(민법 제163조). 일부를 갚거나 빚을 인정하면 다시 셉니다. 사정에 따라 다르니 중요한 일은 전문가에게 확인하세요. 화면 속 날짜는 예시입니다.',['외상값','미수금','소멸시효','사장님','거래처'],('#ffe2b0','#101c33','#a3340a'),['그 외상값','아직 받을까?'],[
      (['밀린 외상값','아직 받을 수 있나?'],'오래 밀린 외상값, 아직 받을 수 있을까요?',[DT,at('.clockbox',-6)]),
      (['물건값은','3년입니다'],'상인이 판 물건값은 받을 권리가 삼 년입니다.',[at('#c-d',-40)]),
      (['밥값은','1년뿐입니다'],'음식값은 더 짧아서 일 년뿐입니다.',['js (e=>{e.type="date";e.value="2026-04-30"})(document.querySelector("#c-due"))',v('#c-kind','1'),DT,at('#c-d',-40)]),
      (['일부라도 갚으면','다시 셉니다'],'일부라도 갚거나 빚을 인정하면 다시 셉니다.',['js (e=>{e.type="date";e.value="2024-10-31"})(document.querySelector("#c-due"))',v('#c-kind','3'),at('#c-tip',-110)])],
      (['무료로','날짜만 넣으세요'],'무료입니다. 날짜만 넣어 보세요. 지팍스 받을돈 지킴이.'),law('상인이 판 물건값 3년, 음식값 1년(민법 제163조, 제164조)','https://www.law.go.kr/법령/민법'))
    N='입찰공고 제2027-15호\\n공고명: 2027년 시정 소식지 디자인 및 인쇄 용역\\n기초금액: 48,000,000원\\n추정가격: 43,636,364원\\n입찰서 제출 마감일시: 2027. 1. 22. 10:00\\n개찰일시: 2027. 1. 22. 11:00\\n낙찰하한율: 87.745%\\n지역제한: 경기도\\n입찰참가자격: 소기업 또는 소상공인\\n공동수급: 불허'
    J='.px-tabs{display:none!important}#z1 label{font-size:19px!important;font-weight:700!important}#an-o *{font-size:19px!important;font-weight:700!important}#an-in{font-size:19px!important;line-height:1.7!important;font-weight:700!important}'
    P('jodal-1','jodal/index.html',J,'긴 입찰 공고문, 무엇부터 봐야 할까요?','공고문을 붙여 넣으면 마감일, 금액, 하한율, 참가 제한을 표로 뽑아 줍니다. 공고문은 화면에서만 읽고 저장하지 않습니다. 뽑은 내용은 원문과 꼭 견주세요. 낙찰을 약속하지 않습니다. 화면 속 공고는 지어낸 예시입니다.',['나라장터','입찰','공공조달','중소기업','사장님'],('#dbe7fb','#0f1b33','#12448a'),['입찰 공고문','뭐부터 보나?'],[
      (['긴 입찰 공고문','뭐부터 볼까요?'],'긴 입찰 공고문, 무엇부터 봐야 할까요?',[v('#an-in',N),at('#an-in',-50)]),
      (['붙여 넣고','한 번 누르면'],'그대로 붙여 넣고 한 번 누르면,',[at('#an-go',-200)]),
      (['금액과 마감이','표로 나옵니다'],'금액과 마감 날짜가 표로 나옵니다.',[ck('#an-go'),'wait 300',at('#an-o',-14)]),
      (['우리가 들어갈','수 있는지도'],'지역과 회사 크기 제한도 함께 보여 줍니다.',[at('#an-o',400)])],
      (['무료로','공고부터 읽기'],'무료로 공고부터 읽어 보세요. 지팍스 조달도움.'),my('jodal'))
    M='.gpan *{font-size:18.5px!important}.gpan .gp-q{font-size:22px!important}.gp-pl{display:none!important}'
    P('mureum-1','mureum/index.html',M,'보증금 못 받고 이사, 짐 빼기 전에 할 일은?','보증금을 돌려받지 못한 채 이사해야 할 때 무엇을 먼저 할지 문제로 풀어 봅니다. 임차권등기가 끝난 것을 확인하고 옮겨야 권리를 지킬 수 있습니다(주택임대차보호법 제3조의3). 일반 안내이며 내 사정은 대한법률구조공단 132에 확인하세요.',['보증금','임차권등기','전세','월세','이사'],('#dcebee','#10232b','#0b5563'),['보증금 못 받고','이사 간다면?'],[
      (['보증금 못 받고','이사 가도 되나요?'],'보증금을 못 받았는데, 그냥 이사 가도 될까요?',['js [...document.querySelectorAll("#pan .gp-pr button")][2].click()','wait 300',at('.gp-q',-24)]),
      (['열쇠부터 줄까?','전입신고부터?'],'열쇠부터 줄까요, 전입신고부터 할까요?',[at('.gp-ch',-30)]),
      (['답은','임차권등기'],'답은 임차권등기를 먼저 마치는 것입니다.',['js [...document.querySelectorAll("#pan .gp-ch button")].find(b=>b.textContent.includes("임차권등기")).click()','wait 400',at('.gp-ch',-30)]),
      (['등기된 것을 보고','짐을 옮기세요'],'등기된 것을 확인한 다음 짐을 옮기세요.',[at('.gp-an',-60)])],
      (['무료로','상황 열 가지'],'급한 상황 열 가지를 무료로 풀어 보세요. 지팍스 물음길.'),law('임차권등기명령(주택임대차보호법 제3조의3)','https://www.law.go.kr/법령/주택임대차보호법'))
    O='#diag *{font-size:18px!important;font-weight:600}#diag h2{font-size:23px!important}#diag .sub{display:none!important}'
    P('bojo-1','index.html',O,'우리 집이 받을 지원금, 몇 가지나 될까요?','가구원 수와 월 소득, 우리 집 상황을 고르면 살펴볼 만한 지원 제도를 모아 보여 줍니다. 입력한 내용은 저장하지 않습니다. 실제 선정과 금액은 각 기관이 심사해 정하니 신청 전에 공식 안내를 확인하세요. 화면 속 가구는 예시입니다.',['정부지원금','지원금조회','육아','월세지원','생활정보'],('#dff1e3','#12281b','#17603a'),['우리 집 지원금','몇 가지일까?'],[
      (['우리 집 지원금','몇 가지일까요?'],'우리 집이 받을 만한 지원금, 몇 가지일까요?',[at('#hh',-50)]),
      (['가족 수와 소득','두 칸이면 됩니다'],'가족 수와 한 달 소득, 두 칸이면 됩니다.',[v('#inc',2400000),v('#age',36),at('#inc',-50)]),
      (['우리 집 상황도','눌러 주세요'],'아이가 있는지, 월세인지도 눌러 주세요.',[ck('#c_kid9','#c_rent'),at('#c_kid9',-120)]),
      (['살펴볼 제도가','모여 나옵니다'],'살펴볼 만한 제도가 한꺼번에 나옵니다.',[ck('#run'),'wait 500',at('#result',-10)])],
      (['무료로','3분이면 됩니다'],'무료로 삼 분이면 됩니다. 보조 이십사.'),dict(value='화면 속 예시 진단',source='bojo24.co.kr 화면',date='2026-12-31'),url='bojo24.co.kr')
    F='#compass svg{display:none!important}#compass dl dd,#compass dl dt{font-size:19px!important;font-weight:700!important}#compass select{font-size:19px!important;font-weight:700!important}#compass label{font-size:19px!important;font-weight:700!important}#compass h3{font-size:30px!important}#compass .sub2,#compass .verdict .mono{font-size:20px!important;font-weight:700!important}.caveat,.sec-head{display:none!important}'
    P('policyfund-1','index.html',F,'정책자금, 우리 회사는 어느 쪽일까요?','업력, 업종, 지역, 자금 목적 네 가지를 고르면 먼저 살펴볼 자금 종류와 담당 기관을 알려 줍니다. 금리, 한도, 마감일은 해당 공고에서 확인하세요. 선정을 약속하지 않으며 대신 신청해 드리지 않습니다.',['정책자금','중소기업','창업자금','운전자금','사장님'],('#e2defb','#14143a','#4527a0'),['정책자금','우리는 어디로?'],[
      (['정책자금','어디로 가야 할까요?'],'정책자금, 우리 회사는 어디로 가야 할까요?',[at('#cAge',-46)]),
      (['네 가지만','고르면 됩니다'],'업력과 업종, 지역, 쓸 곳만 고르면 됩니다.',[at('#cReg',-46)]),
      (['운영비라면','운전자금 먼저'],'운영비가 급하면 운전자금부터 봅니다.',[at('#vType',-50)]),
      (['설비를 사면','방향이 바뀝니다'],'설비를 살 돈이라면 방향이 바뀝니다.',[v('#cPur','facility'),'wait 900',at('#vType',-50)])],
      (['무료로','방향부터 찾기'],'무료로 방향부터 찾아보세요. 정책자금.'),dict(value='화면 속 예시 진단',source='policyfund.co.kr 화면',date='2026-12-31'),url='policyfund.co.kr')
    K='#journey *{font-size:19.5px!important;font-weight:700!important}#journey .jar b{font-size:27px!important}#journey .jar span{font-size:18px!important;font-weight:700!important}#journey svg{display:none!important}#coach{font-weight:600}'
    P('kidsmoney-1','index.html',K,'아이 용돈, 어떻게 나누라고 알려 줄까요?','한 주 용돈을 쓰기, 모으기, 나누기 세 칸에 나누고 한 주씩 지나 보며 목표까지 가는 놀이입니다. 교육용이며 이자나 투자 수익을 계산하지 않습니다. 보호자와 함께 써 보세요. 화면 속 금액은 예시입니다.',['용돈교육','어린이경제교육','육아','초등학생','저금통'],('#fff0c2','#2b1d0a','#9a4a00'),['아이 첫 용돈','어떻게 나눌까?'],[
      (['아이 첫 용돈','어떻게 나눌까요?'],'아이에게 처음 주는 용돈, 어떻게 나눌까요?',[at('#allowSeg',-60)]),
      (['쓰기, 모으기','나누기 세 칸'],'쓸 돈과 모을 돈, 나눌 돈으로 나눕니다.',[at('#rSpend',-120)]),
      (['한 주가 지나면','1,500원이 쌓여요'],'일주일 뒤에는 천오백 원이 모입니다.',[ck('#weekBtn'),'wait 900',at('.jar.save',-110)]),
      (['여섯 주면','줄넘기를 삽니다'],'여섯 주를 모으면 줄넘기를 살 수 있습니다.',[ck('#weekBtn'),'wait 700',ck('#weekBtn'),'wait 700',ck('#weekBtn'),'wait 700',ck('#weekBtn'),'wait 700',ck('#weekBtn'),'wait 900',at('.jar.save',-110)])],
      (['무료로','아이와 함께'],'아이와 함께 무료로 해 보세요. 용돈학교.'),dict(value='화면 속 예시 계산',source='kidsmoneyai.com 화면',date='2026-12-31'),url='kidsmoneyai.com')
    S='#check *{font-size:18px!important}#check .sec-head{display:none!important}'
    P('solo-1','solo/index.html',S,'혼자 창업해도 될까요? 열 가지만 답해 보세요','풀어 줄 문제, 버틸 생활비, 쓸 수 있는 시간 같은 열 가지를 답하면 준비 정도를 점수로 보여 줍니다. 참고용 자가 점검이며 창업의 성공이나 매출을 뜻하지 않습니다.',['1인창업','1인기업','퇴사','부업','창업준비'],('#fcdcd6','#2b0d0a','#a3241a'),['혼자 창업','해도 될까?'],[
      (['혼자 창업','해도 될까요?'],'회사 그만두고 혼자 창업, 해도 될까요?',[at('#chkForm fieldset:nth-of-type(1)',-8)]),
      (['버틸 생활비','여섯 달 치 있나요?'],'먼저, 여섯 달을 버틸 생활비가 있나요?',[ck('#c0a','#c1a','#c2b'),at('#chkForm fieldset:nth-of-type(3)',-8)]),
      (['첫 상품과 값을','정해 봤나요?'],'첫 상품과 값은 정해 봤나요?',[ck('#c3a','#c4a','#c5c'),at('#chkForm fieldset:nth-of-type(6)',-8)]),
      (['열 가지를 답하면','점수가 나옵니다'],'열 가지를 답하면 준비 점수가 나옵니다.',[ck('#c6a','#c7b','#c8b','#c9a'),'wait 400','js window.scrollTo(0,document.querySelector("#chkForm").getBoundingClientRect().bottom+scrollY+4)'])],
      (['무료로','2분이면 됩니다'],'무료로 이 분이면 됩니다. 나홀로 사장.'),dict(value='화면 속 예시 점수',source='intelcore.kr/solo 화면',date='2026-12-31'),url='intelcore.kr/solo')
    Z='#pipeline *{font-size:17.5px!important}#pipeline .flow li:before,#pipeline .flow .t,#pipeline .who{color:#0b1220!important}#pipeline .flow li:before{font-size:18px!important;font-weight:700!important}#pipeline .flow li,#pipeline .flow span{font-weight:700!important}#pipeline .sec-head,#pipeline svg,#pipeline .mono{display:none!important}#pipeline .save-big{font-size:58px!important}'
    P('bizauto-1','index.html',Z,'문의 하나 접수하는 데 23분, 어디서 새나요?','접수, 분류, 작성, 승인, 보고 가운데 하나를 누르면 손으로 할 때와 자동으로 할 때의 차이를 나란히 보여 줍니다. 모든 시간은 이해를 돕기 위한 예시 가정이며 실제 실적이 아닙니다.',['업무자동화','사장님','중소기업','엑셀','일잘러'],('#dff3e4','#10261a','#176b3a'),['접수 한 건에','23분?'],[
      (['접수 한 건','몇 분 걸리나요?'],'문의 하나 접수하는 데 몇 분이나 걸리나요?',[at('.pipe-stages',-8)]),
      (['옮겨 적고','또 확인하면'],'대장에 옮겨 적고 또 확인하면 예시로 이십삼 분.',[at('#flowBefore',-60)]),
      (['한 곳에 모으면','4분'],'한곳에 모아 자동으로 적으면 사 분입니다.',[at('#flowAfter',-60)]),
      (['다른 업무도','눌러 보세요'],'보고서 쓰는 일도 눌러서 견줘 보세요.',['js document.querySelector("[data-stage=\\"4\\"]").click()','wait 300',at('#flowBefore',-60)])],
      (['무료로','어디서 새는지'],'어디서 시간이 새는지 무료로 보세요. 비즈오토.'),dict(value='화면 속 예시 가정',source='bizauto.co.kr 화면',date='2026-12-31'),url='bizauto.co.kr')
