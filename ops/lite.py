# -*- coding: utf-8 -*-
"""전 사이트 공통 격상층(upg-lite). 이미 있는 제목·설명·SEO 태그는 그대로 두고,
서체·편집·접근성·이동 편의·공유·모바일 하단 바만 더한다. 다시 실행해도 결과가 같다."""
import re, sys, json
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FONT_LINKS, COMMON_CSS, COMMON_JS, esc

RESERVE = 'https://chochanwoo7114-dot.github.io/gip-reserve/'
TEL = 'tel:027833114'

EXTRA_CSS = r"""
img{max-width:100%;height:auto}
a,button,[role=button],input,select,textarea{touch-action:manipulation}
::selection{background:color-mix(in srgb,var(--upg-accent) 22%,transparent)}
html{scroll-behavior:smooth}
.upg-lite-share{max-width:1100px;margin:0 auto;padding:22px 20px;display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;border-top:1px solid var(--line,#e5e7eb)}
.upg-lite-share p{margin:0;color:var(--muted,#5a6570);font-size:.92rem}
#upg-bar .upg-btn{font-size:.95rem}
#upg-top{left:16px;right:auto}
"""

def strip(s):
    for k in ('head', 'top', 'body', 'js', 'faq'):
        s = re.sub(rf'<!--upg-lite-{k}-->.*?<!--/upg-lite-{k}-->', '', s, flags=re.S)
    return s

def accent_of(s):
    h = re.sub(r'data:[^"\')]+', '', s[:s.find('</head>')])
    m = re.search(r'--(?:accent|brand|primary)\s*:\s*(#[0-9A-Fa-f]{3,8})', h)
    return m.group(1) if m else '#0F7C7A'

def canonical_of(s, fallback):
    m = re.search(r'<link rel="canonical" href="([^"]+)"', s)
    return m.group(1) if m else fallback

LABEL_MAP = {'n': '이름', 'name': '이름', 'c': '연락처', 'email': '이메일', 'phone': '전화번호', 'tel': '전화번호',
             't': '문의 유형', 'type': '유형', 'm': '문의 내용', 'msg': '문의 내용', 'message': '문의 내용', 'q': '검색어'}

def fix_labels(s):
    """이름표 없는 입력칸에 aria-label을 붙인다(자리표시 글 → name 사전 순)."""
    def rep(m):
        tag = m.group(0)
        if 'aria-label' in tag or re.search(r'type="(hidden|submit|button|checkbox|radio)"', tag):
            return tag
        idm = re.search(r'\sid="([^"]+)"', tag)
        if idm and f'for="{idm.group(1)}"' in s:
            return tag
        before = s[max(0, m.start() - 300):m.start()]
        if before.rfind('<label') > before.rfind('</label>'):
            return tag  # <label>로 감싼 입력칸은 이미 이름이 있음
        ph = re.search(r'placeholder="([^"]+)"', tag)
        nm = re.search(r'name="([^"]+)"', tag)
        lab = ph.group(1) if ph else (LABEL_MAP.get(nm.group(1), nm.group(1)) if nm else '입력')
        return tag[:-1].rstrip('/') + f' aria-label="{esc(lab)[:60]}"' + ('/>' if tag.endswith('/>') else '>')
    return re.sub(r'<(?:input|select|textarea)\b[^>]*>', rep, s)

FAQ_BLOCK = ('<!--upg-lite-faq--><div class="upg-faq-search" role="search">'
    '<style>.upg-faq-search{margin:0 0 14px}.upg-faq-search label{display:block;font-weight:700;margin:0 0 6px}'
    '.upg-faq-search input{width:100%;max-width:520px;box-sizing:border-box;min-height:44px;padding:10px 14px;font:inherit;'
    'border:1px solid var(--line,#cfd6dd);border-radius:10px;background:#fff;color:inherit}'
    '.upg-faq-search input:focus-visible{outline:3px solid var(--upg-focus,#1D4ED8);outline-offset:2px}'
    '.upg-faq-empty{margin:10px 0 0;color:var(--muted,#5a6570)}</style>'
    '<label for="upg-faq-q">자주 묻는 질문 검색</label>'
    '<input type="search" id="upg-faq-q" placeholder="궁금한 낱말을 입력하세요 (예: 비용, 기간)" autocomplete="off" enterkeyhint="search">'
    '<p class="upg-faq-empty" aria-live="polite" hidden>맞는 질문이 없습니다. '
    '<a href="tel:027833114">02-783-3114</a>로 전화 주시면 바로 답해 드립니다.</p>'
    '<script>(function(){if(window.__upgFaq)return;window.__upgFaq=1;'
    'document.addEventListener("input",function(e){var q=e.target;if(!q||q.id!=="upg-faq-q")return;'
    'var box=q.closest(".upg-faq-search"),list=box&&box.nextElementSibling;if(!list)return;'
    'var empty=box.querySelector(".upg-faq-empty"),v=q.value.trim().toLowerCase(),n=0;'
    '[].forEach.call(list.querySelectorAll("details"),function(d){var ok=!v||d.textContent.toLowerCase().indexOf(v)>-1;'
    'd.hidden=!ok;if(ok)n++;if(v&&ok)d.open=true;if(!v)d.open=false;});if(empty)empty.hidden=n>0;});})();</script></div><!--/upg-lite-faq-->')

def add_faq_search(s):
    """자주 묻는 질문(#faq 안 .faq, 질문 3개 이상)에 검색칸을 붙인다(A07·A08). 다시 실행해도 결과가 같다."""
    s = re.sub(r'<!--upg-lite-faq-->.*?<!--/upg-lite-faq-->', '', s, flags=re.S)
    m = re.search(r'<section[^>]*id="faq"[^>]*>', s)
    if not m:
        return s
    i = s.find('<div class="faq">', m.end())
    if i < 0 or s[i:i + 20000].count('<details') < 3:
        return s
    return s[:i] + FAQ_BLOCK + s[i:]

def link_tel(s):
    """하단(footer) 대표 전화 글자를 누르면 걸리는 링크로 바꾼다(A09). 글자는 그대로, 다시 실행해도 같다."""
    a = s.rfind('<footer')
    if a < 0:
        return s
    b = s.find('</footer>', a)
    b = len(s) if b < 0 else b
    seg = s[a:b]
    if 'href="tel:' in seg:
        return s
    seg2 = re.sub(r'(?<![>\d-])02-783-3114', '<a class="upg-tel" href="tel:027833114">02-783-3114</a>', seg, count=1)
    return s[:a] + seg2 + s[b:]


# ---- 유지 단계(2026-12-08 협의체): 이미 격상층이 있는 페이지에도 매일 적용. 다시 실행해도 결과가 같다. ----
GMH_H_CSS = ('<style id="upg-gmh-h">html body .gmh p.gmh-h{margin:0 0 6px!important;font-size:18px!important;'
             'line-height:1.35!important;font-weight:900;letter-spacing:-.01em;color:#fff!important}'
             '@media(max-width:520px){html body .gmh p.gmh-h{font-size:16px!important}}</style>')

def fix_gmh_heading(s):
    """24개 지원 시스템 블록(.gmh)의 <h4>가 h1 바로 뒤에 와서 제목 순서(B02)를 깨는 문제.
    화면 모양은 그대로 두고 '2단계 제목'(role=heading, aria-level=2)으로 바꾼다."""
    s = s.replace(GMH_H_CSS, '')
    def rep(m):
        return m.group(1) + '<p class="gmh-h" role="heading" aria-level="2">' + m.group(2) + '</p>'
    s2 = re.sub(r'(<div class="gmh[^"]*"[^>]*>(?:(?!</h4>|<div class="gmh[ "]).){0,1500}?)<h4>(.*?)</h4>', rep, s, flags=re.S)
    if 'class="gmh-h"' in s2:
        i = s2.find('<style id="gmh-css">')
        if i >= 0:
            s2 = s2[:i] + GMH_H_CSS + s2[i:]
    return s2

def early_gap_css(s):
    """2cm 간격 규칙(gip-gap2cm-css)이 본문 끝에 있어 첫 화면이 늦게 밀리는 흔들림(F04)을 막는다.
    같은 규칙을 <head>에도 미리 넣는다(원본은 그대로 둠, 최종 모양 동일)."""
    # 이미 같은 내용이 <head> 안에 있으면 위치를 옮기지 않는다(다른 블록과 자리 바꾸기 반복 방지).
    m0 = re.search(r'<style id="gip-gap2cm-css">(.*?)</style>', s, re.S)
    if m0:
        want = ('<style id="upg-gap2cm-early">' + m0.group(1) +
                'html:not(.upg-g2c-done) body main>:first-child:not(.g2c-b){margin-top:2cm!important}</style>')
        e0 = s.find(want); h0 = s.find('</head>')
        if 0 <= e0 < h0 and s.count('<style id="upg-gap2cm-early">') == 1 \
                and s.count('<script id="upg-gap2cm-done">') == 1 and s.find('<script id="upg-gap2cm-done">') > s.find('<script id="gip-gap2cm-js">') >= 0:
            return s
    s = re.sub(r'<style id="upg-gap2cm-early">.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<script id="upg-gap2cm-done">.*?</script>', '', s, flags=re.S)
    m = re.search(r'<style id="gip-gap2cm-css">(.*?)</style>', s, re.S)
    h = s.find('</head>')
    j = s.find('<script id="gip-gap2cm-js">')
    if not m or h < 0 or m.start() < h or j < 0:
        return s
    # 간격 스크립트가 돌기 전(문서 읽는 중)에만 본문 첫 블록에 같은 2cm를 미리 준다. 스크립트가 돈 뒤에는 원래 규칙만 남는다.
    early = ('<style id="upg-gap2cm-early">' + m.group(1) +
             'html:not(.upg-g2c-done) body main>:first-child:not(.g2c-b){margin-top:2cm!important}</style>')
    s = s[:h] + early + s[h:]
    k = s.find('</script>', s.find('<script id="gip-gap2cm-js">')) + len('</script>')
    done = ('<script id="upg-gap2cm-done">(function(){function d(){document.documentElement.classList.add("upg-g2c-done")}'
            'if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",d);else d()})();</script>')
    return s[:k] + done + s[k:]

DM_LINK = ('<p class="upg-dm" style="flex-basis:100%;margin:0;color:var(--muted,#5a6570);font-size:.92rem">'
           '더 자세한 경제·정책 기사는 <a href="https://www.thedailymoney.com/" target="_blank" rel="noopener">데일리머니</a>에서 볼 수 있습니다.</p>')

def add_dailymoney(s):
    """J05 데일리머니 연결: 페이지에 데일리머니 링크가 하나도 없을 때만 한 줄 안내를 더한다(2026-12-09).
    공유 줄(.upg-lite-share)이 있으면 그 안에, 없으면 마지막 <footer> 바로 앞에 둔다. 다시 실행해도 결과가 같다."""
    s = re.sub(r'<!--upg-lite-dm-->.*?<!--/upg-lite-dm-->', '', s, flags=re.S)
    if 'thedailymoney.com' in s:
        return s
    blk = '<!--upg-lite-dm-->' + DM_LINK + '<!--/upg-lite-dm-->'
    i = s.find('<div class="upg-lite-share">')
    if i >= 0:
        k = s.find('</p>', i)
        if k >= 0:
            k += len('</p>')
            return s[:k] + blk + s[k:]
    j = s.rfind('<footer')
    if j < 0:
        return s
    blk = ('<!--upg-lite-dm--><div class="upg-dm-wrap" style="max-width:1100px;margin:0 auto;padding:14px 20px">'
           + DM_LINK + '</div><!--/upg-lite-dm-->')
    return s[:j] + blk + s[j:]

HOOK_TOP = 'html body #gip-hook39.g2c-b{margin-top:0!important}'

def hook_top_fix(s):
    """페이지 맨 위 띠(#gip-hook39) 위에 2cm 빈칸이 생기며 화면이 밀리는 흔들림(CLS 0.17) 방지(2026-12-11 협의체).
    박스 사이 간격 규칙(gip-gap2cm)은 그대로 두고, 맨 위 띠의 '위쪽' 여백만 0으로. 여러 번 실행해도 결과 같음."""
    k = '<style id="gip-hook39-style">'
    if k not in s or HOOK_TOP in s:
        return s
    i = s.find(k); j = s.find('</style>', i)
    return s[:j] + HOOK_TOP + s[j:] if j > i else s

TAP44 = '<style id="upg-tap44">.upg-faq summary{min-height:44px;display:flex;align-items:center;gap:.3em}</style>'

def faq_tap44(s):
    """G06 누르기 영역 44px: 공통 FAQ(.upg-faq) 질문 줄이 26px로 작아 모바일에서 누르기 어려움(2026-12-24 협의체).
    FAQ가 있는 페이지의 <head>에만 한 줄 규칙을 더한다. 여러 번 실행해도 결과 같음."""
    has = re.search(r'class="[^"]*\bupg-faq(?![-\w])', s)
    if TAP44 in s:
        return s if has else s.replace(TAP44, '')
    if not has:
        return s
    h = s.find('</head>')
    return s[:h] + TAP44 + s[h:] if h >= 0 else s

GHOST_AA = '<style id="upg-ghost-aa">.upg-btn.ghost{color:color-mix(in srgb,var(--upg-accent) 78%,#000)}</style>'

def _lum(h):
    h = h.lstrip('#')
    if len(h) == 3: h = ''.join(c * 2 for c in h)
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    v = [c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4 for c in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]

def ghost_aa(s):
    """G07 색 대비 4.5:1: 공통 테두리 단추(.upg-btn.ghost)는 대표 색을 글자색으로 쓰는데, 대표 색이 밝으면
    밝은 바탕(#f8f8f6)에서 대비가 4.5 미만(주식도장 4.42). 그런 페이지에만 글자색을 22% 어둡게(2026-12-25 협의체).
    대표 색이 충분히 진한 페이지는 글자 하나 바뀌지 않음. 여러 번 실행해도 결과 같음."""
    m = re.search(r'<style id="upg(?:-lite)?-css">:root\{--upg-accent:(#[0-9A-Fa-f]{3,6});', s)
    need = False
    if m and 'upg-btn ghost' in s:
        need = (_lum("#f8f8f6") + .05) / (_lum(m.group(1)) + .05) < 4.5
    if GHOST_AA in s:
        return s if need else s.replace(GHOST_AA, '')
    if not need:
        return s
    h = s.find('</head>')
    return s[:h] + GHOST_AA + s[h:] if h >= 0 else s

GBW_GO = '<span class="go">바로가기 →</span>'
GBW_HERE = '<span class="go">지금 보고 계신 곳</span><span class="now">HERE</span>'
def _norm_url(u):
    u = (u or '').strip().lower().split('#')[0].split('?')[0]
    u = re.sub(r'^https?://(www\.)?', '', u)
    u = re.sub(r'(/index)?\.html$', '', u)
    return u.rstrip('/')

def gbw_here(s):
    """GIP 패밀리 배너(.gbw)의 '지금 보고 계신 곳' 표시를 이 페이지 주소(canonical)에 맞춤(2026-12-27 협의체).
    맞는 칸이 없으면 손대지 않음. 여러 번 실행해도 결과 같음."""
    m = re.search(r'<link[^>]*rel="canonical"[^>]*href="([^"]+)"', s) or re.search(r'<link[^>]*href="([^"]+)"[^>]*rel="canonical"', s)
    if not m:
        return s
    me = _norm_url(m.group(1))
    secs = re.findall(r'<section class="gbw[^"]*"[^>]*>.*?</section>', s, flags=re.S)
    if not any(_norm_url(h) == me for b in secs for h in re.findall(r'<a href="([^"]+)"', b)):
        return s
    def sec(ms):
        body = ms.group(0)
        def one(x):
            href, attrs, inner = x.group(1), x.group(2), x.group(3)
            attrs = attrs.replace(' aria-current="page"', '')
            inner = inner.replace(GBW_HERE, GBW_GO)
            if _norm_url(href) == me:
                attrs += ' aria-current="page"'
                inner = inner.replace(GBW_GO, GBW_HERE)
            return f'<a href="{href}"{attrs}>{inner}</a>'
        return re.sub(r'<a href="([^"]+)"([^>]*)>(.*?)</a>', one, body, flags=re.S)
    return re.sub(r'<section class="gbw[^"]*"[^>]*>.*?</section>', sec, s, flags=re.S)

def maintain(s):
    """매일 유지 단계: 제목 순서·FAQ 검색·첫 화면 흔들림."""
    s = fix_gmh_heading(s)
    s = hook_top_fix(s)
    s = faq_tap44(s)
    s = ghost_aa(s)
    if 'upg-lite' in s:
        s = add_faq_search(s)
    s = early_gap_css(s)
    s = add_dailymoney(s)
    s = gbw_here(s)
    try:
        from cross import add_cross  # 24개 홈 교차 추천 띠(2026-12-11 판매 마스터 매뉴얼)
        s = add_cross(s)
        from strengths import add_strength  # 24개 상품 단점→강점 블록(2026-12-11)
        s = add_strength(s)
        from curator import add_curator  # GIP 추천 파트너(카카오 선물하기 큐레이터 강점, 2026-12-11)
        s = add_curator(s)
    except ImportError:
        pass
    return s

def apply_lite(s, url_fallback, is_reserve=False, acc=None):
    s = strip(s)
    acc = acc or accent_of(s)
    url = canonical_of(s, url_fallback)
    head = '<!--upg-lite-head-->'
    if 'rel="canonical"' not in s:
        head += f'<link rel="canonical" href="{url}">'
    if 'name="robots"' not in s:
        head += '<meta name="robots" content="index,follow,max-image-preview:large">'
    if 'og:url' not in s:
        head += f'<meta property="og:url" content="{url}">'
    if 'og:locale' not in s:
        head += '<meta property="og:locale" content="ko_KR">'
    if 'og:title' not in s:
        t = re.search(r'<title>(.*?)</title>', s, re.S)
        if t: head += f'<meta property="og:title" content="{esc(t.group(1).strip())}">'
    if 'og:description' not in s:
        d = re.search(r'<meta name="description" content="([^"]*)"', s)
        if d: head += f'<meta property="og:description" content="{d.group(1)}">'
    if 'twitter:card' not in s:
        head += '<meta name="twitter:card" content="summary_large_image">'
    if 'ld+json' not in s:
        ld = {"@context": "https://schema.org", "@type": "Organization", "name": "지팍스(GIPAX)", "url": url,
              "telephone": "+82-2-783-3114",
              "address": {"@type": "PostalAddress", "streetAddress": "강남대로92길 31 6층 107",
                          "addressLocality": "서울특별시 강남구", "addressCountry": "KR"}}
        head += '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'
    head += FONT_LINKS
    head += ('<style id="upg-lite-css">:root{--upg-accent:' + acc + ';--upg-focus:#1D4ED8}'
             + COMMON_CSS + EXTRA_CSS + '</style><!--/upg-lite-head-->')
    s = s.replace('</head>', head + '</head>', 1)
    s = fix_labels(s)
    s = add_faq_search(s)
    s = link_tel(s)

    # 본문 바로가기 목표
    if 'id="main"' not in s:
        if '<main' in s:
            s = s.replace('<main', '<main id="main" tabindex="-1"', 1)
        else:
            i = s.find('</header>')
            i = i + len('</header>') if i >= 0 else s.find('>', s.find('<body')) + 1
            s = s[:i] + '<span id="main" tabindex="-1"></span>' + s[i:]
    s = re.sub(r'<body([^>]*)>',
               lambda m: m.group(0) + '<!--upg-lite-top--><a class="upg-skip" href="#main">본문으로 바로가기</a>'
                         '<div id="upg-progress" aria-hidden="true"></div><!--/upg-lite-top-->', s, count=1)

    share = (f'<div class="upg-lite-share"><p>이 페이지가 도움이 되면 필요한 분께 전해 주세요.</p>'
             f'<div class="upg-share" aria-label="이 페이지 공유">'
             f'<button class="upg-btn ghost" type="button" data-upg-share="{url}" data-kind="native">공유하기</button>'
             f'<button class="upg-btn ghost" type="button" data-upg-share="{url}">주소 복사</button></div></div>')
    if is_reserve:
        bar = (f'<nav id="upg-bar" aria-label="빠른 메뉴"><a class="upg-btn" href="#main">예약하러 가기</a>'
               f'<a class="upg-btn ghost" href="{TEL}">전화 문의</a></nav>')
    else:
        bar = (f'<nav id="upg-bar" aria-label="빠른 메뉴"><a class="upg-btn" href="{RESERVE}">사전 예약</a>'
               f'<a class="upg-btn ghost" href="{TEL}">전화 문의</a></nav>')
    body = ('<!--upg-lite-body-->' + share +
            '<button id="upg-top" type="button" aria-label="맨 위로">↑</button>' + bar + '<!--/upg-lite-body-->')
    i = s.find('<section id="gip-banners-1"')
    if i < 0: i = s.find('<footer')
    if i < 0: i = s.rfind('</body>')
    s = s[:i] + body + s[i:]
    j = s.rfind('</body>')
    s = s[:j] + '<!--upg-lite-js--><script>' + COMMON_JS + '</script><!--/upg-lite-js-->' + s[j:]
    try:
        from chatbot import apply_bot  # 고객 상담 챗봇 자동 응답(2026-12-06)
        s = apply_bot(s)[0]
    except ImportError:
        pass
    return maintain(s)

def sitemap_lastmod(repo):
    """I08·D07 검색 안내 최신화(2026-12-23 협의체): sitemap.xml 의 <lastmod> 가 실제 페이지 수정일(git 기록)보다
    오래됐으면 그 날짜로 앞당긴다. 날짜를 뒤로 돌리거나 지어내지 않는다. 기록이 얕으면(--depth 1) 30일치만 더 받는다.
    여러 번 실행해도 결과가 같다. 바뀌면 True."""
    import subprocess, datetime
    sm = os.path.join(repo, 'sitemap.xml')
    if not os.path.exists(sm):
        return False
    if os.path.exists(os.path.join(repo, '.git', 'shallow')):
        since = (datetime.date.today() - datetime.timedelta(days=30)).isoformat()
        subprocess.run(['git', '-C', repo, 'fetch', '-q', '--shallow-since=' + since], check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    def local(url):
        path = re.sub(r'^https?://[^/]+', '', url).lstrip('/')
        segs = path.split('/')
        for k in range(len(segs)):  # 저장소 이름이 주소 앞에 붙는 경우(예: /gip-reserve/)도 찾음
            p = '/'.join(segs[k:])
            for c in ([p] if p.endswith('.html') else [p.rstrip('/') + '/index.html' if p else 'index.html', p + '.html']):
                c = c.lstrip('/')
                if c and os.path.isfile(os.path.join(repo, c)):
                    return c
        return None
    def gdate(f):
        r = subprocess.run(['git', '-C', repo, 'log', '-1', '--format=%cs', '--', f], capture_output=True, text=True)
        return r.stdout.strip()
    s = open(sm, encoding='utf-8').read()
    shallow_floor = ''
    if os.path.exists(os.path.join(repo, '.git', 'shallow')):
        r = subprocess.run(['git', '-C', repo, 'log', '--reverse', '--format=%cs'], capture_output=True, text=True)
        shallow_floor = (r.stdout.split() or [''])[0]  # 받은 기록의 가장 오래된 날짜: 이 날 수정으로 보이면 확신할 수 없어 건너뜀
    def rep(m):
        loc, old = m.group(2), m.group(4)
        f = local(loc)
        if not f: return m.group(0)
        d = gdate(f)
        if not re.match(r'\d{4}-\d{2}-\d{2}$', d or '') or d == shallow_floor or d <= old[:10]:
            return m.group(0)
        return m.group(1) + m.group(2) + m.group(3) + d + m.group(5)
    out = re.sub(r'(<loc>)([^<]+)(</loc>\s*<lastmod>)([^<]+)(</lastmod>)', rep, s)
    if out != s:
        open(sm, 'w', encoding='utf-8').write(out)
        return True
    return False

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--sitemap':
        print('sitemap', sys.argv[2], sitemap_lastmod(sys.argv[2])); sys.exit(0)
    src, dst, url = sys.argv[1], sys.argv[2], sys.argv[3]
    res = len(sys.argv) > 4 and sys.argv[4] == 'reserve'
    acc = sys.argv[5] if len(sys.argv) > 5 else None
    s = open(src, encoding='utf-8').read()
    out = apply_lite(s, url, res, acc)
    open(dst, 'w', encoding='utf-8').write(out)
    print('ok', src.split('/')[-1], len(s), '->', len(out))
