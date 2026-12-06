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
    for k in ('head', 'top', 'body', 'js'):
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
        ld = {"@context": "https://schema.org", "@type": "Organization", "name": "국회일보사", "url": url,
              "telephone": "+82-2-783-3114",
              "address": {"@type": "PostalAddress", "streetAddress": "강남대로92길 31 6층 107",
                          "addressLocality": "서울특별시 강남구", "addressCountry": "KR"}}
        head += '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'
    head += FONT_LINKS
    head += ('<style id="upg-lite-css">:root{--upg-accent:' + acc + ';--upg-focus:#1D4ED8}'
             + COMMON_CSS + EXTRA_CSS + '</style><!--/upg-lite-head-->')
    s = s.replace('</head>', head + '</head>', 1)
    s = fix_labels(s)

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
    return s

if __name__ == '__main__':
    src, dst, url = sys.argv[1], sys.argv[2], sys.argv[3]
    res = len(sys.argv) > 4 and sys.argv[4] == 'reserve'
    acc = sys.argv[5] if len(sys.argv) > 5 else None
    s = open(src, encoding='utf-8').read()
    out = apply_lite(s, url, res, acc)
    open(dst, 'w', encoding='utf-8').write(out)
    print('ok', src.split('/')[-1], len(s), '->', len(out))
