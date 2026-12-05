# -*- coding: utf-8 -*-
"""GIP 22개 홈페이지 명부 + 전담 에이전트 + 협의체 분과 + 유사 사이트 유형(강점 벤치마킹 대상).
repo/path: 수정·배포 가능한 GitHub 저장소(없으면 None = 외부 CMS, 점검만)."""

GH = 'chochanwoo7114-dot'
SITES = [
 # no, id, 이름, 주소, repo, 파일, 에이전트, 분과, 유사 사이트 유형, 벤치마킹 강점
 (1,'aitx','GIP-AITX 일터새단장','https://www.gipax.kr/','gipax-kr','index.html','에이전트 01 일터','기능·구성','중소기업 디지털 전환 지원 포털','업종 고르기→맞춤 프로그램 3개 추천, 도입 전후 시간 절감 계산기, 단계별 도입 로드맵'),
 (2,'crew','MONTHLY CREW 단골제작소','https://www.gipax.kr/crew','gipax-kr','crew.html','에이전트 02 단골','디자인·서체','월 정액 디자인 구독 서비스','요금제 3단 비교표, 요청→완료 흐름 그림, 작업 견본 갤러리'),
 (3,'vibe','VIBE BUILD 말로뚝딱','https://www.gipax.kr/vibe','gipax-kr','vibe.html','에이전트 03 뚝딱','기능·구성','노코드 앱 빌더','말로 적으면 화면이 그려지는 체험, 만든 견본 모음, 템플릿 고르기'),
 (4,'agentops','AGENT OPS 척척일꾼','https://www.gipax.kr/agentops','gipax-kr','agentops.html','에이전트 04 척척','신뢰·검색·전환','업무 자동화 운영 서비스','자동화 흐름도, 사람 승인 지점 표시, 절감 시간 계산'),
 (5,'d2c','D2C LAB 내상표가게','https://www.gipax.kr/d2c','gipax-kr','d2c.html','에이전트 05 상표','디자인·서체','자사몰 구축 플랫폼','시작 체크리스트, 상세페이지 전후 비교, 비용 시뮬레이터'),
 (6,'saas','MICRO SAAS 알짜앱가게','https://www.gipax.kr/saas','gipax-kr','saas.html','에이전트 06 알짜','기능·구성','소형 SaaS 마켓','문제-해결 카드, 월 구독 가격표, 무료 체험 흐름'),
 (7,'agentbuild','AGENT BUILD 밤낮상담원','https://www.gipax.kr/agentbuild','gipax-kr','agentbuild.html','에이전트 07 상담','신뢰·검색·전환','AI 상담 챗봇 구축','업종별 대화 견본, 응답률·예약 전환 데모, 도입 단계표'),
 (8,'creator','CREATOR SCHOOL 경력책방','https://www.gipax.kr/creator','gipax-kr','creator.html','에이전트 08 책방','편집·콘텐츠','온라인 강의·뉴스레터 플랫폼','커리큘럼 펼침표, 강사 소개, 첫 강의 미리보기'),
 (9,'niche','NICHE LAB 한우물기술소','https://www.gipax.kr/niche','gipax-kr','niche.html','에이전트 09 한우물','편집·콘텐츠','업종 특화 컨설팅','업종별 진단 질문지, 사례 요약 카드, 교육 일정'),
 (10,'lens','LENS AI 찰칵사진관','https://www.gipax.kr/lens','gipax-kr','lens.html','에이전트 10 찰칵','디자인·서체','AI 프로필 사진 서비스','전후 비교 슬라이더, 스타일 고르기, 촬영 가이드 3단계'),
 (11,'content','CONTENT FACTORY 콘텐츠방앗간','https://www.gipax.kr/content','gipax-kr','content.html','에이전트 11 방앗간','편집·콘텐츠','콘텐츠 대행 에이전시','월 패키지 비교, 제작 달력, 채널별 견본'),
 (12,'reserve','GIP 통합 사전 예약 센터','https://chochanwoo7114-dot.github.io/gip-reserve/','gip-reserve','index.html','에이전트 12 예약','신뢰·검색·전환','사전 예약·펀딩 페이지','남은 단계 표시, 예약 혜택 명확화, 1분 예약 양식'),
 (13,'matgim','맡김AI','https://matgimai.com/','matgimai-com','index.html','에이전트 13 맡김','기능·구성','AI 개인 비서 서비스','말 한마디 데모, 할 수 있는 일 목록, 승인 흐름'),
 (14,'bizauto','BIZAUTO 비즈오토','https://bizauto.co.kr/',None,None,'에이전트 14 비즈','기능·구성','중소기업 업무 자동화·M&A 중개','업무별 자동화 카탈로그, 수수료 계산기, 상담 예약'),
 (15,'intelcore','INTELCORE 인텔코어','https://intelcore.kr/',None,None,'에이전트 15 인텔','편집·콘텐츠','경제 인텔리전스 허브','오늘의 핵심 3줄, 주제별 아카이브, 뉴스레터 구독'),
 (16,'solo','SOLO AI 1인 창조기업','https://intelcore.kr/solo',None,None,'에이전트 16 솔로','신뢰·검색·전환','1인 창업 지원 포털','자격 진단 점수, 업종별 시작 키트, 회원 등급 안내'),
 (17,'kids','KidsMoney 용돈학교','https://kidsmoneyai.com/',None,None,'에이전트 17 용돈','디자인·서체','어린이 금융 교육','캐릭터 학습 경로, 부모용 안내, 퀴즈·배지'),
 (18,'policy','Policy Fund 정책자금','https://policyfund.co.kr/',None,None,'에이전트 18 정책','기능·구성','정책자금 안내 포털','부처·지역·자금 종류 필터, 자격 진단, 사업계획서 양식'),
 (19,'newsengine','NewsEngineAI 뉴스엔진','https://newsengineai.com/',None,None,'에이전트 19 뉴스','편집·콘텐츠','언론 홍보·IR 서비스','보도자료 견본, 배포 채널 안내, IR 일정표'),
 (20,'dailymoney','데일리머니','https://www.thedailymoney.com/',None,None,'에이전트 20 데일리','편집·콘텐츠','경제 전문 매체','오늘의 주요 기사, 기자 칼럼 묶음, 유료 분석 구독'),
 (21,'bojo24','보조24 BOJO24','https://bojo24.co.kr/','bojo24','index.html','에이전트 21 보조','기능·구성','정부 혜택 맞춤 안내','조건 입력 진단, 가족 대신 확인, 마감 알림'),
 (22,'stockdojo','주식도장 StockDojo','https://stockdojo.kr/','stockdojo','index.html','에이전트 22 도장','신뢰·검색·전환','투자 교육·연습 도구','손실 한도 계산기, 매매 일지, 30일 학습 경로'),
]

COUNCIL = {
 '의장': '클로드 (품질·마케팅 본부장)',
 '분과': {
  '기능·구성': '도구·검색·메뉴·정보 구조 (A·B 영역)',
  '디자인·서체': '색·여백·카드·서체 (C·E 영역)',
  '편집·콘텐츠': '쉬운 말·출처·최신화·FAQ (D 영역)',
  '성능·접근성': '속도·흔들림·키보드·대비 (F·G 영역) — 전 에이전트 겸임',
  '신뢰·검색·전환': '준법·검색·공유·예약 전환 (H·I·J 영역)',
 },
}

# 저장소가 없는 사이트의 claude.ai 아티팩트 원본(점검·수정은 get_artifact → read_file → edit_version)
ARTIFACTS = {
 'bizauto': '7ba39810-7e33-4c9d-97d9-060c04e0f694', 'intelcore': 'ab7db4d2-5058-49d8-82c2-839573b571dd',
 'solo': '87dce161-efb9-4fe9-8a1f-d13f19051e19', 'kids': '58ea3d1f-b6e0-41d2-ab7d-670f9ba73c46',
 'policy': '13304cee-7362-4662-8519-130766e7f8fd', 'newsengine': '136da75c-297c-429e-8553-704d12bdbe2e',
}

def as_dicts():
    keys = ['no','id','name','url','repo','path','agent','division','peer_type','peer_strengths']
    return [dict(zip(keys, s), artifact=ARTIFACTS.get(s[1])) for s in SITES]

assert len(SITES) == 22
