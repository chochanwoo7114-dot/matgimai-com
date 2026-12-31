import json,os
G='/home/claude/gipax-kr/';BA='/home/claude/chochanwoo7114-dot/baroapp-kr/'
A=[x for x in json.load(open('/home/claude/bnr/all2.json')) if x['n']!='핀게임']
for x in A:
    s=x.pop('src'); x['src']=s if s.startswith('/home/claude/ch') or s.startswith('/home/claude/bnr') else os.path.normpath(G+s)
fix={'남는장사':G+'margin/mark-240.webp','함께사요':G+'together/mark-240.webp','보조24':BA+'brand/family/bojo24.webp'}
D={'창업 도전실':'모두의 창업 자격 진단과 신청서 연습','빚 길잡이':'공공 채무조정 제도 무료 안내','사회보장 다풀어':'실업급여부터 육아휴직까지 제도 44가지','AI로 배우는 생활 안내':'생활 문제 100가지 주제 안내','지원금 정산 달력':'정산 마감일을 거꾸로 세는 준비 달력','100년 브랜드 공방':'중소기업 브랜드 진단과 키우는 법','경력 이음':'시니어 경험을 중소기업에 잇기','다시 일터':'실업급여부터 다음 일까지 30일 길잡이','공공 AI 이음':'작은 공공기관의 AI 도입 준비','발주 타이밍':'주문할 날과 주문할 양 계산','서류 보관 기한':'이 서류를 버려도 되는지 확인','단골 다시 부르기':'쉬는 단골을 부르는 문자 만들기','노쇼 막는 예약문자':'예약 확인 문자와 예약금 안내 만들기','AI 기업 캠페인 고르는 법':'캠페인별 실제 받을 돈 비교','회사 소개 한 벌':'한 번 적어 영상, 페이지, 대본까지','한 장 회사 소개서':'거래처에 보낼 한 장 소개서','콘텐츠 수익':'어느 채널이 먼저 돈이 되나 진단','기준지킴':'지원 받는 기관의 기준 점검과 환수 예방','근로계약서 바로쓰기':'꼭 적을 항목이 담긴 계약서 초안','임금명세서 3분':'공제액까지 담은 임금명세서 만들기','연차 계산소':'남은 연차와 다음 연차 날짜 계산','최저임금 안심 확인':'2027년 최저임금을 넘는지 확인','주 52시간 지킴표':'연장근로와 남은 시간 계산','퇴직금 미리보기':'퇴직금과 주어야 할 날짜 계산','개인정보 위탁 점검':'위탁 계약 점검과 안내 글 만들기','하도급 계약 안심표':'하도급 계약서 초안과 대금 받을 날','신입 30일 정착표':'첫날부터 30일까지 정착 계획표','디자이너 급여 계산':'매출 배분 급여와 가게 몫 계산','통신판매업 신고 길잡이':'신고가 필요한지 무료 진단','반품·환불 기한 계산':'청약철회와 환불 마지막 날 계산','광고 문구 점검소':'증거가 필요한 위험한 말 찾기','원산지 표시판 만들기':'벽에 붙일 원산지 표시판 인쇄','잠든 땅 연금':'놀리는 땅을 쓰는 10가지 길','부실채권 바로 알기':'NPL의 진실과 안전한 길','경공매 최저가 내비':'공매와 경매 물건 찾는 7단계','땅 개발 소식 확인소':'정부 개발 발표 모음과 검증 점검','빈집 이음':'빈집을 팔지, 고칠지 갈 길 진단','상가 공실 해소':'공실 비용 계산과 임차인 모집','부모님 안심':'떨어져 사는 부모님 안부 챙기기','시니어 친구 찾기':'취미 친구, 말벗 모임, 재혼 준비','일하며 돌봄':'부모 돌보는 직원을 지키는 회사 제도','돌봄센터 도우미':'방문요양센터 운영 점검과 구인 공고','시니어 배움터':'또래 선생님에게 배우는 스마트폰과 취미','수입차 할인 달력':'이달 수입차 할인 조건 정리','업종별 AI 에이전트 스튜디오':'업종별로 고르는 24시간 AI 상담원','GIP 모멘텀':'중소기업 지원 백화점과 성장 로드맵','서식 + 양식 백화점':'계약서부터 장부까지 양식 610종','캠퍼스 서식방':'리포트와 연구 보고서 서식 자동 맞춤','GIP 지주':'GIP 패밀리 홈의 관문','GIP 파트너 크리에이터':'무료 도구를 소개하는 파트너 프로그램','유니콘패스':'예비 유니콘 준비도 무료 진단','신차 재고·빠른 출고 찾기':'원하는 사양 재고와 출고일 비교','돌봄 가족 지원':'돌보는 가족의 안부와 놓친 지원 찾기','시니어 이음':'요양원과 장례식장을 스스로 고르기','입주 점검 도우미':'새 집 하자 목록을 직접 만들기','13주 자금표':'돈이 바닥나는 주를 미리 보기','AI 신차 흥정':'딜러 견적을 최종 총액으로 비교','신차 흥정 대행(전문가)':'전문가가 신차 협상과 인도 동행','버그 퇴치 프로그램':'홈페이지 오류 33가지 찾기','버그 파멸':'PC와 휴대폰 문제를 증상으로 해결','공공 쇼츠 광고 대행':'자치단체와 기관 쇼츠 광고','GIP 자료실':'무료 서식과 편집기, 계약서 세트','집 고쳐 살기':'부모님이 오래, 안전하게 지내도록','GIP 스토리랩':'조찬우의 전쟁 서재, AI 역사 소설','마무리 준비 창구':'장례, 상속, 유품 정리 미리 준비','한류지금':'K-팝 소식과 한국어 이름 만들기','뷰티수출관':'K-뷰티 해외 수출 대행','전문직 숏폼 대행':'변호사, 의사 1분 쇼츠 제작','빈집 이음':'빈집을 팔지, 고칠지 갈 길 진단','사장님 하루':'장부, 월급, 서류, 신고일을 한 앱에서','사업자 신용 키우기':'금리를 올리는 습관을 90일 순서로','금리 갈아타기 도움':'대출을 갈아탈 때와 수수료 계산','매출 연동 자금':'계약 전에 실제 비용 계산','견적서 해부기':'신차 견적서 속 숨은 비용 찾기'}
for x in A:
    x['d']=D.get(x['n'],x['d']).replace('—','·'); x['src']=fix.get(x['n'],x['src'])
u='https://www.gipax.kr/'
M,S,AI,K,L,LA,F,E=['돈·지원금','창업·성장','AI·업무 자동화','마케팅·판로·수출','법·세무·노무·안전','부동산·땅','시니어·가족','경제·책·배움']
X=[(AI,'GIP-슈퍼 앱','SUPER HOME','앱과 안내를 한 집에 모은 곳','homes/','homes/icon-512.png'),
(AI,'GIP 슈퍼앱','SUPER APP','필요한 지원을 한 앱에서 찾기','app/','app/mark-512.png'),
(AI,'앱 인 지팍스 오르빗','APP IN GIPAX ORBIT','설치 없이 쓰는 생활 앱 모음','in/','in/icon-512.png'),
(F,'우리 동네 앱','CITY APPS','동네를 고르면 열리는 주민 앱','city/','city/icon.svg'),
(E,'도서관 앱 100','LIBRARY APPS','이용자 50개, 사서 50개','libapp/','libapp/icon.svg'),
(E,'대학 앱','UNIV APPS','학생과 대학 행정이 쓰는 앱','univ/','univ/icon.svg'),
(AI,'중소기업 앱','SME APPS','업종과 고민별 오늘 할 일','sme/','sme/icon.svg'),
(K,'GIPAX ORBIT 24개국','GIPAX ORBIT 24','나라 말로 보는 상품과 파트너 모집','global/','global/mark.svg'),
(E,'마침표','DONE CLASS','부서별 AI 실무 영상 강의 168강','doneclass/','doneclass/mark.svg'),
(E,'AI 솔루션 체크','AI SOLUTION CHECK','AI가 준 답을 확인하는 교육','solutioncheck/','solutioncheck/mark.png'),
(M,'답모아','DAPMOA','회원사가 묻는 지원금, 바로 보내는 답','dapmoa/','dapmoa/mark.png'),
(K,'기관 편집국','NEWSROOM','자료와 녹음으로 만드는 소식지와 기념책','newsroom/','newsroom/mark.svg'),
(F,'어르신 놀이판','NORI','돌봄 시설 큰 화면 놀이 세 가지','nori/','nori/mark.svg'),
(L,'기관 홈페이지 점검','SITE CHECK','끊긴 링크와 드러난 개인정보 찾기','sitecheck/','sitecheck/mark.svg'),
(AI,'PDF를 엑셀로','PDF TO EXCEL','양식과 표를 칸 그대로 바꾸기','pdfxl/','pdfxl/mark.svg'),
(AI,'다음방문','NEXT VISIT','작업확인서와 다시 연락할 날','visit/','visit/mark.png'),
(F,'복지한칸','PERKS DRAWER','직원이 힘든 날 여는 서랍 24칸','perks/','perks/mark.png'),
(AI,'담당자책상','WORK DESK','담당자의 이번 주 할 일과 보고 글','desk/','desk/mark.png'),
(AI,'회사 AI 키트','AI KIT','12개 부서가 쓰는 AI 지시문','aikit/','aikit/mark.png'),
(AI,'무료 계산 도구 10','AI TOOLS','AI 비서에 연결하는 계산 도구','aitools/','aitools/mark.svg'),
(AI,'말로 적기','SAY','말하면 일지와 회의 정리로','say/','say/mark.png'),
(AI,'지난 견적 찾기','PAST QUOTE','닮은 견적으로 단가 확인','pastquote/','pastquote/mark.png'),
(AI,'틀린곳','PROOF','보내기 전 틀린 셈과 빠진 칸 찾기','proof/','proof/mark.png'),
(AI,'번거로운 일 덜기','EASE','전화, 일지, 견적까지 10가지','ease/','ease/mark.png'),
(AI,'끝난 일만큼 내는 AI','DONE WORK 10','끝난 일만큼 맡기는 서비스 10가지','ten/','ten/mark.png'),
(AI,'근무표 도우미','SHIFT','교대 근무표 4주치 자동으로 짜기','shift/','shift/mark-512.png'),
(L,'급여 미리 받기 도움','EWA','일한 만큼 먼저 주는 회사 제도','ewa/','ewa/mark-512.png'),
(L,'외국인 고용 도움','FOREIGN HIRE','체류, 보험, 신고 기한을 한 표로','foreign/','foreign/mark-512.png'),
(M,'보험금 다시 묻기','CLAIM ASK','거절 이유를 묻고 재심사를 청하는 글','claimask/','claimask/mark.png'),
(F,'진료 전 한 장','CLINIC NOTE','의사에게 보여 줄 증상 정리','clinicnote/','clinicnote/mark.png'),
(M,'천 원 상품','COIN SHOP','1,000원부터 5,000원까지 500가지','coin/','coin/mark.png'),
(M,'무료 쿠폰','MEMBER COUPON','사면 받는 무료 서식 쿠폰','member/','member/mark.png'),
(K,'정기 손님 만들기','MONTHLY','몇 명이면 고정비가 채워지나','monthly/','monthly/mark.png'),
(K,'우리 가게 체험 만들기','ONE DAY CLASS','요금 계산과 모집 글, 모집 카드','oneday/','oneday/mark.png'),
(K,'이 상품에 걸어도 될까','ONE GOODS','들여올 물량과 근거 점검','onegoods/','onegoods/mark.png'),
(K,'기관 공급 묶음','BIZ SUPPLY','우리 기관 이름으로 나가는 서식 30종','biz/','biz/mark.svg'),
(K,'기관 구매 안내','BUY GUIDE','견적, 결재 서류, 시범 운영','buy/','buy/mark.svg'),
(K,'기관별 새 제안','IDEAS 42','자치단체, 도서관, 대학, 조합 제안','ideas/','ideas/mark.svg'),
(K,'우리 조합 소식지','BRIEF','베끼지 않고 소식 세 개를 10분에','brief/','brief/mark.svg'),
(K,'지역 본부장 안내','BRANCH','보증금 없이 소개부터 시작','branch/','branch/mark.svg'),
(K,'본부장 지원실','PARTNER ROOM','소개 글과 견적 도구 20가지','partner/','partner/mark.svg'),
(F,'집안일·식비 100','SALIM 100','빨래, 장보기, 보관, 청소 도구','salim/','salim/mark.svg'),
(F,'집·이웃 100','JIP 100','요금, 난방, 층간 소음, 고장 도구','jip/','jip/mark.svg'),
(F,'나라별 불편 해소 앱','LOCAL 95','한국어로 읽고 그 나라 말로 보내기','local/','local/mark.svg'),
(F,'조용한 재즈','GIPAX MUSIC','일하고 책 읽을 때 듣는 AI 음원','music/','music/mark.svg'),
(F,'삶의 신호','LIFE SIGNAL','AI 사주, 운세, 타로','lifesignal/','lifesignal/mark.png'),
(E,'인생 한 권','ONE LIFE BOOK','질문에 답하면 완성되는 맞춤 책','onelifebook.html','olb-mark-512.png'),
(M,'신차 부대비용 계산','NEW CAR COST','취득세와 보험까지 실제 총액','car7/','car7/mark-512.png'),
(M,'구매 방식·보조금 비교','BUY WAY COMPARE','일시불, 할부, 리스, 렌트 총비용','car8/','car8/mark-512.png'),
(M,'사업자·법인 차량 도우미','BIZ CAR HELPER','비용처리 한도와 여러 대 견적','car9/','car9/mark-512.png')]
C14=dict(supplier=L,staffguide=F,townguide=F,safepack=L,historybook=E,subpack=L,parentcare=F,shopaid=M,newcomer=F,elderguide=F,leasecheck=LA,memberforms=L,memberhr=L,memberaid=M)
import sys;sys.path.insert(0,G+'ops/home14')
import importlib.util as _u
_s=_u.spec_from_file_location('h14',G+'ops/home14/data.py');_m=_u.module_from_spec(_s);_s.loader.exec_module(_m)
Z=[(C14[h['s']],h['n'],h['e'],h['d'],h['s']+'/',h['s']+'/mark.svg') for h in _m.H]+[(AI,'지팍스 오르빗 200홈','GIPAX ORBIT 200','200곳을 한 화면에서 찾는 홈','200/','200/mark.svg')]
for c,n,e,d,p,s in X+Z: A.append(dict(c=c,n=n,e=e,d=d,u=u+p,src=s if s.startswith('draw') else G+s,new=int((c,n,e,d,p,s) in Z)))
for x in A:
    x['e']=x['e'].upper()
assert len({x['u'] for x in A})==len(A)==len({x['n'] for x in A}),len(A)
for x in A:
    if 'gipax.kr/' in x['u']:
        p=x['u'].split('gipax.kr/')[1].split('#')[0]
        assert os.path.exists(G+p+'/index.html') or os.path.exists(G+p+'.html') or os.path.exists(G+(p if p.endswith('.html') else p+'index.html')),x
    if not x['src'].startswith('draw'): assert os.path.exists(x['src']),x
O=[M,S,AI,K,L,LA,F,E]
A.sort(key=lambda x:(O.index(x['c']),x.get('new',0)))
print(len(A),[(x['n'],len(x['d'])) for x in A if len(x['d'])>22])
