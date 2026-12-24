# -*- coding: utf-8 -*-
"""24개 상품 단점 → 강점 블록(gip-strength). 2026-12-11 판매 마스터 매뉴얼 '상품별 단점 보완' 24건.
사이트는 canonical 주소로 알아보고, 교차 추천 띠(gip-cross) 바로 위에 넣는다. 다시 실행해도 결과가 같다.
지킬 것: 지어낸 숫자·가격·기간·후기 금지, 투자 관련은 '투자 권유 아님', 해외 회사 이름 금지."""
import re, json

RES = 'https://chochanwoo7114-dot.github.io/gip-reserve/?p='
TEL = 'tel:027833114'

def R(p):
    return RES + p

# 블록 종류: cards [(제목, 설명)] · steps [(제목, 설명)] · faq [(질문, 답)] · quiz {qs, res[(최소점, 문장)]} · pick {label, opts[(선택지, 결과 문장)]} · calc
S = {
 'globalinvestpartner.com': [dict(
   id='finder', title='나에게 맞는 GIP 서비스 30초 길찾기',
   lead='24개 서비스를 다 둘러보지 않아도 됩니다. 지금 상황 하나만 고르면 먼저 볼 곳 세 군데를 알려 드립니다.',
   pick=dict(label='지금 가장 필요한 것', opts=[
     ('우리 가족이 받을 지원금', '보조24 → 용돈학교 → 핀게임 순서로 보세요.|https://bojo24.co.kr/'),
     ('회사 자금·지원사업', '정책자금 → 일터새단장(GIP-AITX) → 비즈오토 순서로 보세요.|https://policyfund.co.kr/'),
     ('반복 업무 줄이기', '비즈오토 → 맡김AI → GIP 보안관 순서로 보세요.|https://bizauto.co.kr/'),
     ('경제·투자 공부', '인텔코어 → 큐렌즈 → 마이이북스토어 순서로 보세요(투자 권유 아님).|https://intelcore.kr/'),
     ('해외 고객·수출', 'K-메디투어 → 뷰티수출관 → 다국어 영상 순서로 보세요.|https://www.gipax.kr/kbeauty'),
     ('홍보·콘텐츠', '뉴스엔진 → 콘텐츠방앗간 → 다국어 영상 순서로 보세요.|https://newsengineai.com/')]))],
 'intelcore.kr': [dict(
   id='free-plus', title='무료로 보는 것과 「직설 PLUS」에서 더 보는 것',
   lead='매일 칼럼의 핵심은 누구나 무료로 봅니다. 더 깊은 분석이 필요할 때만 유료 구독을 고르면 됩니다.',
   cards=[('무료', '매일 「조찬우의 직설」 칼럼 핵심 3줄, 경제 흐름 요약, 무료 학습 도구'),
          ('직설 PLUS(사전 예약)', '칼럼 전문과 심층 분석, 주제별 모아 보기 — 구성과 가격은 결제 개통 때 공지'),
          ('바쁠 때', '칼럼마다 맨 위 3줄만 읽고, 더 알고 싶을 때 전문으로 넘어가세요')],
   cta=('직설 PLUS 사전 예약', R('직설')), note='정보 제공·교육 목적이며 투자 권유가 아닙니다.')],
 'intelcore.kr/qlens': [dict(
   id='progress', title='큐렌즈 5단계 학습 지도',
   lead='어디까지 배웠는지 한눈에 보이도록 10대 통로를 5단계로 나눴습니다. 단계마다 스스로 점검하고 다음으로 넘어가세요.',
   steps=[('1단계 거시', '금리·환율·경기 지표가 시장에 주는 영향 읽기'),
          ('2단계 업종', '업종별 흐름과 강약 비교하기'),
          ('3단계 수급', '외국인·기관 매매 흐름 읽기'),
          ('4단계 공시·이슈', '공시와 뉴스가 숫자로 어떻게 이어지는지 보기'),
          ('5단계 종합', '10대 통로를 같은 기준표로 묶어 스스로 판단 연습하기')],
   note='교육 서비스이며 투자 자문·투자 권유가 아닙니다.')],
 'newsengineai.com': [dict(
   id='flow', title='기사가 나오기까지, 미리 보는 진행 순서',
   lead='무엇을 맡기면 무엇이 나오는지 먼저 보여 드립니다. 일정과 비용은 상담에서 확정하고 계약서에 적습니다.',
   steps=[('1. 자료 접수', '보도자료·공시·회사 소개 자료를 받습니다.'),
          ('2. 취재·작성', '기자 출신 편집진이 기사와 IR 문안을 씁니다.'),
          ('3. 고객 확인', '사실관계를 고객과 함께 확인합니다.'),
          ('4. 게재 검토', '데일리머니·경제투데이 게재는 편집 판단을 거칩니다.'),
          ('5. 결과 전달', '게재 주소와 IR 자료 파일을 드립니다.')],
   cta=('기사·IR 상담 신청', R('뉴스엔진')))],
 'baroapp.kr': [dict(
   id='home-add', title='자주 쓰는 앱은 휴대폰 홈 화면에 바로',
   lead='설치 없이 쓰는 웹 앱이라 홈 화면에 추가하면 앱처럼 한 번에 열립니다.',
   steps=[('아이폰', 'Safari에서 앱을 열고 공유 단추 → 홈 화면에 추가'),
          ('안드로이드', 'Chrome에서 앱을 열고 오른쪽 위 메뉴 → 홈 화면에 추가'),
          ('찾기 쉽게', '층별 안내(1F 금융·투자 / 2F AI·업무 / 3F 미디어·출판 / 4F 정책자금·비즈니스)로 고르세요')])],
 'fingame.kr': [dict(
   id='group', title='학교·학원·가정에서 함께 쓰는 핀게임',
   lead='혼자 노는 게임에서 끝나지 않도록 단체 이용과 부모 안내를 준비했습니다.',
   cards=[('학급·학원 단체 이용', '선생님 한 분이 신청하면 반 전체가 같은 단계로 함께 진행하는 방식(사전 예약)'),
          ('선생님용 해설', '게임마다 수업에서 쓸 질문과 정답 해설 제공 예정'),
          ('부모 안내', '아이가 어떤 금융 개념을 배웠는지 단계 이름으로 확인')],
   cta=('단체 이용 사전 예약', R('핀게임')))],
 'kidsmoneyai.com': [dict(
   id='two-way', title='부모님은 여기, 아이는 여기',
   lead='누가 보는 화면인지 헷갈리지 않게 나눴습니다.',
   cards=[('부모님', '용돈 규칙 정하기, 아이가 배운 단계 확인, 가족 지원금 조회(보조24)'),
          ('아이', '하루 한 번 돈 공부 놀이, 출석 도장, 칭찬 카드'),
          ('함께', '주말에 같이 해 보는 저축·비교 놀이')],
   cta=('가족 지원금 무료 조회', 'https://bojo24.co.kr/'))],
 'bojo24.co.kr': [dict(
   id='alert', title='조회로 끝내지 말고, 새 지원금 소식까지',
   lead='지원금은 공고가 수시로 바뀝니다. 조회 뒤 신청처를 확인하고, 새 소식은 알림으로 받으세요.',
   steps=[('1. 3분 조회', '나이·가구·지역으로 받을 수 있는 지원금 확인'),
          ('2. 신청처 확인', '주민센터·온라인 등 신청처와 준비 서류 확인(금액·자격은 공식 기관에서 최종 확인)'),
          ('3. 알림 신청', '새 지원금 소식을 이메일로 받기')],
   cta=('새 지원금 알림 신청', R('보조24 알림')))],
 'policyfund.co.kr': [dict(
   id='self', title='우리 회사, 정책자금 가능할까? 1분 자가 진단',
   lead='예·아니오 다섯 개로 먼저 가늠해 보세요. 결과는 참고용이며 실제 자격은 공고와 기관 심사로 정해집니다.',
   quiz=dict(qs=['사업자 등록을 한 지 1년이 넘었다', '최근 세금 체납이 없다', '올해 투자·채용·설비 계획이 있다',
                 '매출이나 계약 실적을 서류로 보여 줄 수 있다', '사업계획서를 써 본 적이 있다'],
             res=[(4, '준비가 잘된 편입니다. 맞춤 공고를 바로 찾아보세요.'),
                  (2, '일부 준비가 필요합니다. 부족한 서류부터 챙기면 선택지가 넓어집니다.'),
                  (0, '창업·초기 기업용 공고부터 보는 것이 좋습니다.')]),
   cta=('맞춤 공고 상담 신청', R('정책자금')))],
 'intelcore.kr/solo': [dict(
   id='challenge', title='30일 첫 매출 챌린지',
   lead='혼자 해도 되는지 고민되면 30일만 이 순서로 해 보세요.',
   steps=[('1주', '팔 것 하나와 살 사람 한 무리 정하기'),
          ('2주', '무료 도구로 소개 페이지와 문의 창 만들기'),
          ('3주', '아는 사람 10명에게 보여 주고 반응 듣기'),
          ('4주', '첫 판매 또는 첫 예약 받아 보기, 배운 점 적기')],
   cta=('1인 기업 자격 진단 받기', R('나홀로사장')))],
 'bizauto.co.kr': [dict(
   id='one-free', title='업무 1개 무료 자동화로 먼저 확인하세요',
   lead='무엇을 자동화할지 막막하면 반복 업무 하나만 알려 주세요. 자동화 전·후 흐름을 무료로 그려 드립니다.',
   steps=[('1. 업무 하나 고르기', '매일·매주 같은 방식으로 반복하는 일 하나'),
          ('2. 전·후 흐름도 받기', '지금 방식과 자동화 이후 방식을 나란히 비교'),
          ('3. 결정', '견적 계산기로 범위를 정하고, 사람 승인 단계는 그대로 유지')],
   cta=('무료 자동화 1건 신청', R('비즈오토'))),
  dict(id='webstudio', title='AI 웹스튜디오 — 제작 순서와 약속',
   lead='홈페이지·광고 제작은 시작 전에 범위·기간·수정 횟수를 계약서에 적고 시작합니다.',
   steps=[('1. 업종 견본 고르기', '업종에 맞는 견본 구성을 먼저 봅니다'),
          ('2. 범위 확정', '페이지 수·기능·수정 횟수를 견적서에 적습니다'),
          ('3. 제작·확인', '중간 확인 화면을 보고 고칠 점을 전달합니다'),
          ('4. 오픈', '도메인 연결과 검색 등록까지 함께 합니다')],
   cta=('제작 상담 신청', R('AI 웹스튜디오')))],
 'gipax.kr': [dict(
   id='selfpay', title='정부 지원을 받으면 자부담은 얼마? 바로 계산',
   lead='총 도입 비용과 지원 비율을 넣어 보세요. 지원 비율은 사업마다 다르니 공고에서 확인한 값을 넣습니다.',
   calc=True, cta=('지원사업 매칭 상담', 'https://policyfund.co.kr/'))],
 'gipax.kr/agentbuild': [dict(
   id='sample', title='도입 후 모습, 대화 견본으로 미리 보기',
   lead='엉뚱한 답이 걱정되시죠. 모르는 질문과 예약·결제·민원은 사람에게 넘기는 규칙이 기본입니다.',
   faq=[('식당: "오늘 저녁 4명 자리 있나요?"', 'AI 상담원: 원하시는 시간을 알려 주시면 예약 가능 여부를 확인해 담당자에게 넘겨 드리겠습니다.'),
        ('학원: "초등 3학년 수업 있어요?"', 'AI 상담원: 학년별 시간표를 안내하고, 상담 예약을 원하시면 연락처를 받아 담당 선생님께 전달합니다.'),
        ('사람에게 넘기는 경우', '모르는 질문, 결제·환불, 불만·민원, 개인정보가 필요한 요청은 바로 사람 담당자에게 넘깁니다.')],
   cta=('업종별 견본 요청', R('밤낮상담원')))],
 'gipax.kr/content': [dict(
   id='tone', title='우리 회사 말투로 만드는 콘텐츠',
   lead='결과물이 남의 말처럼 보일까 걱정되면 시작 전에 말투부터 맞춥니다.',
   steps=[('1. 말투 설문', '존댓말·반말, 짧게·자세히, 쓰지 않을 단어 세 가지 고르기'),
          ('2. 견본 1편', '블로그 또는 SNS 글 1편을 먼저 받아 확인'),
          ('3. 월 제작', '확정한 말투로 월 패키지 제작, 수정 횟수는 계약서에 명시')],
   cta=('견본 1편 신청', R('콘텐츠방앗간')))],
 'gipax.kr/creator': [dict(
   id='toc', title='내 경력도 책이 될까? 목차 초안 바로 만들기',
   lead='해 온 일 세 가지만 적으면 전자책 목차 뼈대를 만들어 드립니다. 결과는 출발점이며 실제 과정에서 함께 다듬습니다.',
   toc=True, cta=('4주 과정 사전 예약', R('경력 책방')))],
 'gipax.kr/meditour': [dict(
   id='lang', title='외국인 환자 문의, 4개 언어로 접수',
   lead='응대 부담은 줄이고 의료 판단은 의료진에게 남깁니다.',
   cards=[('언어', '한국어·영어·일본어·중국어 문의를 접수해 정리'),
          ('원칙', '진단·처방·효과 약속은 하지 않고 예약·안내만, 의료광고 규정 준수'),
          ('무료 시범', '피부과 의원 대상 무료 시범 운영 — 신청은 이메일 chochanwoo7114@gmail.com')],
   cta=('무료 시범 신청', 'mailto:chochanwoo7114@gmail.com?subject=K-메디투어 무료 시범 신청'))],
 'gipax.kr/kbeauty': [dict(
   id='ready', title='해외 판매 준비도 1분 진단',
   lead='예·아니오로 지금 단계를 확인하세요. 단계별 비용은 상담 후 견적서로 안내합니다.',
   quiz=dict(qs=['제품 성분표와 영문 라벨 자료가 있다', '수출용 제품 사진이 준비돼 있다', '월 단위 공급 가능 수량을 안다',
                 '해외 인증·등록 필요 여부를 확인했다', '수출바우처 등 지원사업을 알아봤다'],
             res=[(4, '바로 입점 준비 단계로 갈 수 있습니다.'),
                  (2, '서류와 사진을 보강하면 입점 준비가 빨라집니다.'),
                  (0, '수출 준비 상담부터 시작하는 것이 좋습니다.')]),
   cta=('수출 준비 상담 신청', R('뷰티수출관')))],
 'gipax.kr/dub': [dict(
   id='sample', title='먼저 1분 무료 샘플로 들어 보세요',
   lead='자연스러운지 직접 확인한 뒤 결정하세요.',
   steps=[('1. 영상 1분 보내기', '원하는 구간 1분과 바꿀 언어를 알려 주세요'),
          ('2. 샘플 받기', '원본과 더빙본을 나란히 비교해 들어 봅니다'),
          ('3. 결정', '마음에 들 때만 전체 작업을 견적 받습니다')],
   cta=('1분 무료 샘플 신청', R('다국어 영상')))],
 'matgimai.com': [dict(
   id='first3', title='업종별, 처음 맡길 일 3가지',
   lead='기능이 많아 막막하면 업종을 고르세요. 첫날 맡기기 좋은 일 세 가지를 알려 드립니다.',
   pick=dict(label='업종', opts=[
     ('식당·카페', '예약 문의 정리 · 재료 주문 목록 비교 · 리뷰 답글 초안|' + R('맡김AI')),
     ('학원·교육', '상담 예약 정리 · 출결 안내 문자 초안 · 수업 자료 정리|' + R('맡김AI')),
     ('쇼핑몰', '주문 문의 분류 · 상품 설명 초안 · 재고 알림 정리|' + R('맡김AI')),
     ('사무·서비스', '메일 정리·답장 초안 · 일정 조율 · 견적서 초안|' + R('맡김AI'))]),
   note='비밀번호와 카드는 기기 안 금고에 두고, 결제·제출·삭제는 사장님이 직접 승인합니다.')],
 'gipguard.kr': [dict(
   id='check', title='우리 회사 보안 10문항 무료 자가 점검',
   lead='예·아니오로 답하면 지금 보안 수준과 먼저 할 일을 알려 드립니다.',
   quiz=dict(qs=['홈페이지 주소가 https로 시작한다', '직원마다 계정이 따로 있다', '중요 계정에 2단계 인증을 쓴다',
                 '퇴사자 계정을 바로 막는다', '중요 자료를 따로 백업한다', '백업에서 복구해 본 적이 있다',
                 '회사 메일에 발신 위조 방지 설정을 했다', '컴퓨터 업데이트를 미루지 않는다',
                 '의심 메일을 신고하는 방법을 직원이 안다', '해킹 사고 때 연락할 곳을 정해 두었다'],
             res=[(8, '기본은 갖춰졌습니다. 정기 점검으로 유지하세요.'),
                  (5, '빈틈이 있습니다. 아니오로 답한 항목부터 막으세요.'),
                  (0, '기본 보안부터 시급합니다. 무료 상담으로 순서를 잡으세요.')]),
   cta=('무료 보안 상담 신청', R('GIP 보안관')))],
 'chochanwoo7114-dot.github.io/gip-reserve': [dict(
   id='three', title='많이 묻는 상품 3가지, 예약 전에 확인하세요',
   lead='결제 개통 전이라 지금은 사전 예약으로 받습니다. 구성과 가격은 개통 때 공지합니다.',
   faq=[('ALL-ACCESS 통합 구독에는 무엇이 들어 있나요?', '칼럼·브리핑·전자책·교육을 한 번에 이용하는 묶음 구독입니다. 포함 목록과 해지 방법은 결제 개통 때 상품 화면에 함께 공개합니다.'),
        ('마이이북스토어 책은 미리 볼 수 있나요?', '책마다 앞부분 미리보기를 제공할 예정이며, 사전 예약 독자에게 출간 소식을 먼저 알려 드립니다.'),
        ('삶의 신호 운세는 매일 볼 수 있나요?', '오늘의 운세는 무료로 매일 볼 수 있고, AI가 생성한 참고용 풀이입니다. 아침 알림은 사전 예약 때 이메일로 신청합니다.')])],
}

CSS = ('.gst{max-width:1100px;margin:0 auto;padding:28px 20px 8px;font-family:inherit;color:#111827}'
 '.gst h2{margin:0 0 6px;font-size:1.3rem;line-height:1.35}.gst>p{margin:0 0 14px;color:#4b5563;font-size:.97rem;line-height:1.6}'
 '.gst .g{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr));list-style:none;margin:0;padding:0}'
 '.gst .g li,.gst .bx{border:1px solid #dfe3ea;border-radius:14px;padding:14px 16px;background:#fff}'
 '.gst .g b{display:block;margin-bottom:4px}.gst .g span{color:#4b5563;font-size:.94rem;line-height:1.55}'
 '.gst ol.g{counter-reset:s}.gst details{border:1px solid #dfe3ea;border-radius:12px;padding:10px 14px;margin:0 0 8px;background:#fff}'
 '.gst summary{cursor:pointer;font-weight:700}.gst details p{margin:8px 0 0;color:#374151}'
 '.gst label{display:flex;gap:10px;align-items:center;padding:8px 0;border-bottom:1px solid #f0f2f5;cursor:pointer}'
 '.gst input[type=checkbox]{width:20px;height:20px;flex:none}.gst select,.gst input[type=number],.gst input[type=text]{font:inherit;min-height:44px;'
 'padding:8px 12px;border:1px solid #cfd6dd;border-radius:10px;background:#fff;max-width:100%}'
 '.gst .out{margin:12px 0 0;padding:12px 14px;border-radius:12px;background:#f3f7f6;font-weight:600}'
 '.gst .row{display:flex;flex-wrap:wrap;gap:10px;align-items:end}.gst .row label{border:0;display:grid;gap:4px;padding:0}'
 '.gst .cta{display:inline-flex;align-items:center;min-height:44px;margin-top:14px;padding:0 18px;border-radius:999px;'
 'background:var(--upg-accent,#0F7C7A);color:#fff;font-weight:700;text-decoration:none}'
 '.gst .nt{margin:10px 0 0;color:#6b7280;font-size:.88rem}'
 '.gst :focus-visible{outline:3px solid var(--upg-focus,#1D4ED8);outline-offset:2px}')

JS = r"""(function(){if(window.__gst)return;window.__gst=1;
function q(b){var n=0;b.querySelectorAll('input[type=checkbox]').forEach(function(c){if(c.checked)n++});var r=JSON.parse(b.getAttribute('data-res')),t='';
for(var i=0;i<r.length;i++){if(n>=r[i][0]){t=r[i][1];break}}b.querySelector('.out').textContent='예 '+n+'개 — '+t;}
document.addEventListener('change',function(e){var b=e.target.closest&&e.target.closest('.gst-q');if(b)q(b);
var p=e.target.closest&&e.target.closest('.gst-p');if(p){var v=e.target.value.split('|');var o=p.querySelector('.out');o.textContent=v[0];
var a=p.querySelector('.gst-go');if(a&&v[1]){a.href=v[1];a.hidden=false}}});
document.addEventListener('input',function(e){var c=e.target.closest&&e.target.closest('.gst-c');if(c){var t=+c.querySelector('[name=t]').value||0,r=+c.querySelector('[name=r]').value||0;
if(r>100)r=100;if(r<0)r=0;var s=Math.round(t*(100-r)/100);c.querySelector('.out').textContent='자부담 약 '+s.toLocaleString('ko-KR')+'원 (지원 '+(t-s).toLocaleString('ko-KR')+'원) — 예시 계산';}
var k=e.target.closest&&e.target.closest('.gst-t');if(k){var w=[].map.call(k.querySelectorAll('input[type=text]'),function(x){return x.value.trim()}).filter(Boolean);
var o=k.querySelector('.out');if(!w.length){o.textContent='해 온 일을 적으면 목차가 나타납니다.';return}
var L=['들어가며: 내가 이 일을 하게 된 이유'];w.forEach(function(x,i){L.push((i+1)+'장. '+x+' — 처음 배울 때 막혔던 것');L.push((i+1)+'장 부록. '+x+' — 현장에서 쓰는 체크리스트')});
L.push('마치며: 같은 길을 가려는 사람에게');o.textContent='';L.forEach(function(x){var d=document.createElement('div');d.textContent=x;o.appendChild(d)});}});
})();"""

def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

def part(d):
    h = f'<section class="gst" id="gst-{d["id"]}" aria-labelledby="gst-{d["id"]}-h"><h2 id="gst-{d["id"]}-h">{esc(d["title"])}</h2><p>{esc(d["lead"])}</p>'
    if 'cards' in d:
        h += '<ul class="g">' + ''.join(f'<li><b>{esc(a)}</b><span>{esc(b)}</span></li>' for a, b in d['cards']) + '</ul>'
    if 'steps' in d:
        h += '<ol class="g">' + ''.join(f'<li><b>{esc(a)}</b><span>{esc(b)}</span></li>' for a, b in d['steps']) + '</ol>'
    if 'faq' in d:
        h += ''.join(f'<details><summary>{esc(a)}</summary><p>{esc(b)}</p></details>' for a, b in d['faq'])
    if 'quiz' in d:
        z = d['quiz']
        h += (f'<div class="bx gst-q" data-res="{esc(json.dumps(z["res"], ensure_ascii=False))}">'
              + ''.join(f'<label><input type="checkbox"> {esc(x)}</label>' for x in z['qs'])
              + '<p class="out" aria-live="polite">해당하는 항목에 표시하면 결과가 나옵니다.</p></div>')
    if 'pick' in d:
        p = d['pick']
        h += (f'<div class="bx gst-p"><label>{esc(p["label"])}<select aria-label="{esc(p["label"])}"><option value="">고르세요</option>'
              + ''.join(f'<option value="{esc(v)}">{esc(k)}</option>' for k, v in p['opts'])
              + '</select></label><p class="out" aria-live="polite">고르면 추천이 나옵니다.</p><a class="cta gst-go" hidden href="#">추천 서비스로 가기</a></div>')
    if d.get('calc'):
        h += ('<div class="bx gst-c"><div class="row"><label>총 도입 비용(원)<input type="number" name="t" min="0" step="100000" inputmode="numeric" placeholder="예: 10000000"></label>'
              '<label>지원 비율(%)<input type="number" name="r" min="0" max="100" inputmode="numeric" placeholder="공고 확인 값"></label></div>'
              '<p class="out" aria-live="polite">두 칸을 넣으면 자부담이 계산됩니다.</p></div>')
    if d.get('toc'):
        h += ('<div class="bx gst-t"><div class="row">'
              + ''.join(f'<label>해 온 일 {i}<input type="text" maxlength="40" placeholder="예: 매장 운영 15년"></label>' for i in (1, 2, 3))
              + '</div><div class="out" aria-live="polite">해 온 일을 적으면 목차가 나타납니다.</div></div>')
    if 'cta' in d:
        h += f'<a class="cta" href="{esc(d["cta"][1])}">{esc(d["cta"][0])} →</a>'
    if 'note' in d:
        h += f'<p class="nt">{esc(d["note"])}</p>'
    return h + '</section>'

def key_of(s):
    m = re.search(r'<link rel="canonical" href="([^"]+)"', s)
    if not m:
        return None
    u = re.sub(r'^https?://(www\.)?', '', m.group(1).strip()).split('#')[0].split('?')[0]
    return re.sub(r'(/index)?\.html$', '', u).rstrip('/')

def _keep_paper(old, new):
    """사이트가 미색 종이 톤(--gip-paper)을 쓰면 다시 만든 블록도 같은 톤 유지(여러 번 실행해도 결과 같음)."""
    if old and 'var(--gip-paper' in old:
        return re.sub(r'(?<![-\w])(background|color):#fff(?=[;}"])', r'\1:var(--gip-paper,#fbfaf7)', new)
    return new
def _hide_cta(b):
    """숨김 상태(hidden)인 추천 단추가 .gst .cta 의 display 규칙 때문에 보이던 문제 방지(2026-12-25, 멱등).
    hidden 단추가 있는 블록에만 한 줄 규칙을 넣어 다른 페이지는 글자 하나 바뀌지 않음."""
    if 'class="cta gst-go" hidden' in b and '.gst .cta[hidden]' not in b:
        b = b.replace('.gst .cta{', '.gst .cta[hidden]{display:none!important}.gst .cta{', 1)
    return b
def add_strength(s):
    _m = re.search(r'<!--gip-strength-->.*?<!--/gip-strength-->', s, flags=re.S)
    _old = _m.group(0) if _m else ''
    s = re.sub(r'<!--gip-strength-->.*?<!--/gip-strength-->', '', s, flags=re.S)
    items = S.get(key_of(s) or '')
    if not items:
        return s
    b = ('<!--gip-strength--><style id="gst-css">' + CSS + '</style>' + ''.join(part(d) for d in items)
         + '<script id="gst-js">' + JS + '</script><!--/gip-strength-->')
    b = _keep_paper(_old, b)
    b = _hide_cta(b)
    for mark in ('<!--gip-cross-->', '<!--gip-fambanner-->', '<section id="gip-fambanner"', '<footer'):
        i = s.find(mark)
        if i >= 0:
            return s[:i] + b + s[i:]
    j = s.rfind('</body>')
    return s[:j] + b + s[j:] if j >= 0 else s
