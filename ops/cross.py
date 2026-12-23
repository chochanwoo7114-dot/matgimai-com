# -*- coding: utf-8 -*-
"""24개 홈 교차 추천 띠(gip-cross). 각 사이트 하단 패밀리 배너 바로 위에
'함께 쓰면 좋은 GIP 상품 3개'를 넣는다. 사이트는 canonical 주소로 알아본다.
다시 실행해도 결과가 같다(표식 사이를 지우고 다시 넣음). 2026-12-11 판매 마스터 매뉴얼 기법 #4·전략 #61."""
import re

RES = 'https://chochanwoo7114-dot.github.io/gip-reserve/?p='
P = {  # id: (이름, 주소)
 'gip': ('GIP 지주', 'https://globalinvestpartner.com/'),
 'intel': ('인텔코어', 'https://intelcore.kr/'),
 'qlens': ('큐렌즈', 'https://intelcore.kr/qlens'),
 'all': ('ALL-ACCESS 통합 구독', RES + 'ALL-ACCESS'),
 'news': ('뉴스엔진', 'https://newsengineai.com/'),
 'ebook': ('마이이북스토어', RES + '마이이북스토어'),
 'baro': ('바로앱', 'https://baroapp.kr/'),
 'fin': ('핀게임', 'https://www.fingame.kr/'),
 'kids': ('용돈학교', 'https://kidsmoneyai.com/'),
 'bojo': ('보조24', 'https://bojo24.co.kr/'),
 'fund': ('정책자금', 'https://policyfund.co.kr/'),
 'solo': ('나홀로사장', 'https://intelcore.kr/solo/'),
 'biz': ('비즈오토', 'https://bizauto.co.kr/'),
 'aitx': ('일터새단장 GIP-AITX', 'https://www.gipax.kr/'),
 'agent': ('밤낮상담원', 'https://www.gipax.kr/agentbuild'),
 'content': ('콘텐츠방앗간', 'https://www.gipax.kr/content'),
 'creator': ('경력 책방', 'https://www.gipax.kr/creator'),
 'medi': ('K-메디투어', 'https://www.gipax.kr/meditour'),
 'life': ('삶의 신호', 'https://www.gipax.kr/lifesignal/'),
 'beauty': ('뷰티수출관', 'https://www.gipax.kr/kbeauty'),
 'dub': ('다국어 영상', 'https://www.gipax.kr/dub'),
 'matgim': ('맡김AI', 'https://matgimai.com/'),
 'guard': ('GIP 보안관', 'https://gipguard.kr/'),
 'web': ('AI 웹스튜디오', 'https://bizauto.co.kr/#webmall'),
}
# 사이트(정규화한 주소) → 이 사이트 손님에게 맞는 다음 상품 3개와 한 줄 이유
CROSS = {
 'globalinvestpartner.com': [('bojo', '내가 받을 지원금부터 3분 무료 조회'), ('biz', '반복 업무를 자동화로 줄이기'), ('intel', '매일 경제 흐름 읽기')],
 'intelcore.kr': [('qlens', '시장을 숫자로 읽는 정량 교육'), ('all', '칼럼·브리핑·책을 한 번에'), ('ebook', '깊이 읽는 전자책')],
 'intelcore.kr/qlens': [('intel', '매일 칼럼·리서치로 복습'), ('fin', '게임으로 금융 기초 다지기'), ('all', '교육·칼럼 묶음 구독')],
 'intelcore.kr/solo': [('matgim', '혼자 하는 일을 AI 비서에게'), ('fund', '1인 기업 정책자금 찾기'), ('creator', '경력을 전자책·강의로')],
 'newsengineai.com': [('content', '기사 다음은 블로그·SNS 콘텐츠'), ('dub', '보도 영상을 여러 나라 말로'), ('intel', '시장 흐름 리서치')],
 'baroapp.kr': [('fin', '게임으로 배우는 금융'), ('solo', '1인 기업으로 키우기'), ('matgim', '앱으로 못 하는 일은 AI 비서에게')],
 'fingame.kr': [('kids', '아이 용돈 교육으로 이어 가기'), ('qlens', '다음 단계 정량 투자 교육'), ('baro', '바로 쓰는 금융 계산기')],
 'kidsmoneyai.com': [('fin', '연령별 금융 교육 게임'), ('bojo', '우리 가족 지원금 무료 조회'), ('ebook', '가족이 함께 읽는 돈 공부 책')],
 'bojo24.co.kr': [('fund', '사업자라면 정책자금도 확인'), ('life', '오늘의 운세 무료 보기'), ('kids', '아이 금융 교육')],
 'policyfund.co.kr': [('bojo', '대표 개인·가족 지원금도 조회'), ('aitx', '지원사업과 맞는 AI 전환'), ('biz', '신청 서류·업무 자동화')],
 'bizauto.co.kr': [('aitx', '업종별 AI 전환 프로그램'), ('agent', '24시간 AI 상담원'), ('guard', '자동화 전에 보안 점검')],
 'gipax.kr': [('biz', '현장 업무 자동화'), ('fund', '도입 비용은 정책자금으로'), ('agent', '고객 응대는 AI 상담원')],
 'gipax.kr/agentbuild': [('matgim', '사장님 개인 AI 비서'), ('medi', '병원이라면 다국어 상담봇'), ('content', '상담에 쓸 콘텐츠 제작')],
 'gipax.kr/content': [('dub', '만든 영상을 여러 나라 말로'), ('news', '언론 기사·IR까지'), ('web', '홈페이지·광고 제작')],
 'gipax.kr/creator': [('ebook', '완성한 책은 마이이북스토어에서'), ('content', '책 홍보 콘텐츠 제작'), ('solo', '강사 1인 기업으로')],
 'gipax.kr/meditour': [('dub', '진료 안내 영상을 다국어로'), ('agent', '24시간 예약 상담'), ('beauty', 'K-뷰티 수출로 이어 가기')],
 'gipax.kr/kbeauty': [('dub', '해외 광고 영상 더빙'), ('content', '상세페이지·SNS 콘텐츠'), ('fund', '수출바우처 등 지원사업')],
 'gipax.kr/dub': [('beauty', 'K-뷰티 해외 판매'), ('medi', '외국인 환자 상담'), ('content', '원본 영상 제작')],
 'matgimai.com': [('biz', '회사 업무 자동화'), ('guard', '계정·메일 보안 점검'), ('solo', '1인 기업 성장 지원')],
 'gipax.kr/lifesignal': [('bojo', '우리 집이 받을 지원금 무료 조회'), ('ebook', '하루를 정리하는 책 한 권'), ('fin', '게임으로 시작하는 돈 공부')],
 'gipguard.kr': [('biz', '보안 점검 뒤 업무 자동화'), ('matgim', '권한을 나눠 쓰는 AI 비서'), ('fund', '보안 투자 지원사업')],
}

CSS = ('#gip-cross{max-width:1100px;margin:0 auto;padding:28px 20px 8px;font-family:inherit}'
       '#gip-cross h2{margin:0 0 6px;font-size:1.25rem;line-height:1.35}'
       '#gip-cross>p{margin:0 0 14px;color:var(--muted,#5a6570);font-size:.95rem}'
       '#gip-cross ul{list-style:none;margin:0;padding:0;display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr))}'
       '#gip-cross a{display:flex;flex-direction:column;gap:4px;min-height:96px;padding:16px 18px;border:1px solid var(--line,#dfe3ea);'
       'border-radius:14px;background:#fff;color:#111827;text-decoration:none;transition:border-color .15s,transform .15s}'
       '#gip-cross a:hover{border-color:var(--upg-accent,#0F7C7A);transform:translateY(-2px)}'
       '#gip-cross a:focus-visible{outline:3px solid var(--upg-focus,#1D4ED8);outline-offset:2px}'
       '#gip-cross b{font-size:1.05rem}#gip-cross span{color:#4b5563;font-size:.93rem;line-height:1.5}'
       '#gip-cross em{margin-top:auto;font-style:normal;font-weight:700;color:var(--upg-accent,#0F7C7A);font-size:.9rem}'
       '#gip-cross .gc-buy{margin:16px 0 0;padding:14px 18px;border-radius:14px;background:#f6f8fb;border:1px solid var(--line,#dfe3ea);'
       'display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center;font-size:.93rem;color:#374151}'
       '#gip-cross .gc-buy strong{color:#111827}#gip-cross .gc-buy a.gc-l{display:inline;min-height:0;padding:0;border:0;background:none;'
       'color:var(--upg-accent,#0F7C7A);font-weight:700;text-decoration:underline;transform:none}'
       '@media (prefers-reduced-motion:reduce){#gip-cross a{transition:none}}')

def key_of(s):
    m = re.search(r'<link rel="canonical" href="([^"]+)"', s)
    if not m:
        return None
    u = re.sub(r'^https?://(www\.)?', '', m.group(1).strip()).split('#')[0].split('?')[0]
    u = re.sub(r'(/index)?\.html$', '', u).rstrip('/')
    return u

def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

def block(items):
    cards = ''.join(
        f'<li><a href="{esc(P[i][1])}" data-gip-cross="{i}"><b>{esc(P[i][0])}</b><span>{esc(why)}</span><em>바로가기 →</em></a></li>'
        for i, why in items)
    return ('<!--gip-cross--><section id="gip-cross" aria-labelledby="gip-cross-h">'
            f'<style id="gip-cross-css">{CSS}</style>'
            '<h2 id="gip-cross-h">함께 쓰면 좋은 GIP 상품</h2>'
            '<p>지금 보신 서비스와 이어서 쓰기 좋은 GIP 패밀리 상품 3가지입니다.</p>'
            f'<ul>{cards}</ul>'
            '<p class="gc-buy"><strong>이용 방법</strong>'
            '<span>온라인 결제는 준비 중이며 지금은 <a class="gc-l" href="https://chochanwoo7114-dot.github.io/gip-reserve/">사전 예약</a>으로 먼저 신청받습니다.</span>'
            '<span>기업·기관은 계좌 이체·세금계산서로 진행할 수 있습니다.</span>'
            '<span>문의 <a class="gc-l" href="tel:027833114">02-783-3114</a></span>'
            '<span>운영: 국회일보사(데일리머니·경제투데이 발행)</span></p>'
            '</section><!--/gip-cross-->')

def _keep_paper(old, new):
    """사이트가 미색 종이 톤(--gip-paper)을 쓰면 다시 만든 블록도 같은 톤 유지(여러 번 실행해도 결과 같음)."""
    if old and 'var(--gip-paper' in old:
        return re.sub(r'(?<![-\w])(background|color):#fff(?=[;}"])', r'\1:var(--gip-paper,#fbfaf7)', new)
    return new
def add_cross(s):
    _m = re.search(r'<!--gip-cross-->.*?<!--/gip-cross-->', s, flags=re.S)
    _old = _m.group(0) if _m else ''
    s = re.sub(r'<!--gip-cross-->.*?<!--/gip-cross-->', '', s, flags=re.S)
    items = CROSS.get(key_of(s) or '')
    if not items:
        return s
    b = block(items)
    b = _keep_paper(_old, b)
    for mark in ('<!--gip-fambanner-->', '<section id="gip-fambanner"', '<footer'):
        i = s.find(mark)
        if i >= 0:
            return s[:i] + b + s[i:]
    j = s.rfind('</body>')
    return s[:j] + b + s[j:] if j >= 0 else s
