"""GIP 24개 홈 정밀 검증 100 (공통 50 + 사이트별 50) — 2026-12-16
사용: GIP_ROOT=/home/claude python3 ops/verify100/verify100.py [--live baroapp-kr/ops/live-check/latest.json] [--out /tmp/v100.json] [--md /tmp/v100.md]
- 정적 검사: 각 홈 저장소의 HTML 원본
- 라이브 검사: GitHub Actions '라이브 크로스체크' 결과(latest.json, 1280·390px 실제 화면)
판정: 각 항목 PASS / FAIL / WARN(사람 확인) / NA(해당 없음). 100점 = FAIL 0.
"""
import json, os, re, sys, html as H
from html.parser import HTMLParser
from urllib.parse import urlparse

ROOT = os.environ.get('GIP_ROOT', '/home/claude')
HERE = os.path.dirname(os.path.abspath(__file__))
SITES = json.load(open(os.path.join(HERE, 'sites24.json'), encoding='utf-8'))


def _famn():
    try:
        src = open(os.path.join(ROOT, 'baroapp-kr/shared/gip-shared.js'), encoding='utf-8').read()
        return re.search(r'var FAM = (\[\[.*?\]\]);', src).group(1).count('["https://')
    except Exception:
        return 32


# 2026-12-24: 공통 보정(base100)이 멈춘 홈(삶의 신호) 링크를 다른 홈 화면에서 지움 → 데스크 칸 수에서 1 제외(전 홈 WARN 오탐 정리)
FAMN = _famn() - 1  # 패밀리 홈 수(모멘텀 안내 칸·숨긴 삶의 신호 제외)

BANNED = ['업계 최초', '국내 최초', '세계 최초', '업계 최고', '국내 최고', '세계 최고', '유일한', '1위', '수익 보장', '원금 보장', '100% 보장',
          '무조건 수익', '마감 임박', '벤치마킹', '공식 파트너']
SECRET = [r'AKIA[0-9A-Z]{16}', r'sk-[A-Za-z0-9]{32,}', r'ghp_[A-Za-z0-9]{30,}', r'AIza[0-9A-Za-z_\-]{35}', r'xox[baprs]-[A-Za-z0-9-]{10,}',
          r'EAA[A-Za-z0-9]{60,}', r'THAA[A-Za-z0-9]{40,}', r'-----BEGIN [A-Z ]*PRIVATE KEY-----']
OK_SCRIPT_HOSTS = ['baroapp.kr', 'www.gipax.kr', 'gipax.kr', 'matgimai.com', 'cdn.jsdelivr.net', 'cdnjs.cloudflare.com', 'unpkg.com',
                   'www.googletagmanager.com', 'pagead2.googlesyndication.com', 'chochanwoo7114-dot.github.io', 'intelcore.kr',
                   'globalinvestpartner.com', 'fonts.googleapis.com', 't1.daumcdn.net', 'wcs.naver.net']


class P(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True)
        s.tags = []; s.titles = []; s.meta = {}; s.links = []; s.imgs = []; s.a = []; s.h = []; s.ids = []; s.scripts = []; s.ld = []
        s._t = None; s._buf = ''; s.html_lang = None; s.forms = []; s.inputs = []; s.iframes = []
    def handle_starttag(s, t, at):
        d = dict(at); s.tags.append(t)
        if 'id' in d and d['id']: s.ids.append(d['id'])
        if t == 'html': s.html_lang = d.get('lang')
        if t == 'meta':
            k = (d.get('name') or d.get('property') or '').lower()
            if k: s.meta.setdefault(k, d.get('content') or '')
        if t == 'link': s.links.append(d)
        if t == 'img': s.imgs.append(d)
        if t == 'a': s.a.append(d)
        if t == 'form': s.forms.append(d)
        if t == 'input': s.inputs.append(d)
        if t == 'iframe': s.iframes.append(d)
        if t in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'): s.h.append(int(t[1]))
        if t == 'script':
            s.scripts.append(d)
            if (d.get('type') or '').lower() == 'application/ld+json': s._t = 'ld'; s._buf = ''
        if t == 'title': s._t = 'title'; s._buf = ''
    def handle_endtag(s, t):
        if s._t == 'title' and t == 'title': s.titles.append(s._buf.strip()); s._t = None
        if s._t == 'ld' and t == 'script': s.ld.append(s._buf); s._t = None
    def handle_data(s, d):
        if s._t: s._buf += d


def text_of(h):
    h = re.sub(r'(?is)<(script|style|noscript)\b.*?</\1>', ' ', h)
    return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', h)))


def load_site_html(site):
    path = os.path.join(ROOT, site['repo'], site['file'])
    return open(path, encoding='utf-8', errors='ignore').read() if os.path.exists(path) else None


def common50(site, h, p, txt, live):
    R = []
    def r(cid, name, ok, info='', warn=False, na=False):
        R.append({'id': cid, 'name': name, 'res': 'NA' if na else ('PASS' if ok else ('WARN' if warn else 'FAIL')), 'info': str(info)[:160]})
    head_titles = re.findall(r'(?is)<title\b', re.sub(r'(?is)<svg\b.*?</svg>|<script\b.*?</script>', '', h))
    title = p.titles[0] if p.titles else ''
    desc = p.meta.get('description', '')
    canon = next((l.get('href') for l in p.links if (l.get('rel') or '').lower() == 'canonical'), '')
    # A. 검색 노출 12
    r('C01', '제목 태그 있음', bool(title))
    r('C02', '제목 길이 10~70자', 10 <= len(title) <= 70, len(title), warn=True)
    r('C03', '제목 태그 1개(head)', len(head_titles) == 1, len(head_titles))
    r('C04', '설명(meta description) 있음', bool(desc))
    r('C05', '설명 길이 40~170자', 40 <= len(desc) <= 170, len(desc), warn=True)
    r('C06', 'canonical 있음', bool(canon), na=site.get('hash_page', False))
    r('C07', 'canonical https', canon.startswith('https://') if canon else False, canon, na=site.get('hash_page', False) or not canon)
    r('C08', 'html lang=ko', (p.html_lang or '').lower().startswith('ko'), p.html_lang)
    r('C09', '모바일 viewport', 'viewport' in p.meta)
    r('C10', 'og:title', bool(p.meta.get('og:title')))
    r('C11', 'og:description', bool(p.meta.get('og:description')))
    r('C12', 'og:image', bool(p.meta.get('og:image')), warn=True)
    # B. 구조·접근성 10
    h1 = p.h.count(1)
    r('C13', 'H1 정확히 1개', h1 == 1, h1)
    skips = sum(1 for a, b in zip(p.h, p.h[1:]) if b - a > 1)
    r('C14', '제목 단계 건너뜀 3곳 이하', skips <= 3, skips, warn=True)
    noalt = [i.get('src', '')[:40] for i in p.imgs if i.get('alt') is None]
    r('C15', '이미지 대체 글(alt) 100%', not noalt, f'누락 {len(noalt)}')
    dup = sorted({i for i in p.ids if p.ids.count(i) > 1})
    r('C16', '중복 id 0', not dup, ','.join(dup[:5]), warn=True)
    jsl = [a for a in p.a if (a.get('href') or '').lower().startswith('javascript:')]
    r('C17', 'javascript: 링크 0', not jsl, len(jsl), warn=True)
    empty = [a for a in p.a if 'href' in a and not (a.get('href') or '').strip() and not a.get('id')]
    r('C18', '빈 href 링크 0', not empty, len(empty), warn=True)
    kb = len(h.encode()) // 1024
    r('C19', '페이지 무게 1.5MB 이하', kb <= 1536, f'{kb}KB', warn=True)
    lab_for = set(re.findall(r"""<label[^>]*\bfor=["']([^"']+)""", h))
    unl = [i for i in p.inputs if (i.get('type') or 'text').lower() not in ('hidden', 'submit', 'button', 'reset', 'image') and not (i.get('aria-label') or i.get('aria-labelledby') or i.get('placeholder') or i.get('title') or (i.get('id') in lab_for))]
    wrapped = len(re.findall(r'(?is)<label\b[^>]*>(?:(?!</label>).)*?<input', h))
    r('C20', '입력칸 이름표(label·aria)', len(unl) <= wrapped, f'이름표 없음 {len(unl)} / label 감싸기 {wrapped}', warn=True)
    r('C21', 'iframe 제목', all(f.get('title') for f in p.iframes), len(p.iframes), warn=True)
    r('C22', '본문 글자 300자 이상', len(txt) >= 300, len(txt))
    # C. 보안 8
    mixed = re.findall(r'(?:src|href)=["\']http://(?!localhost)[^"\']+', h)
    r('C23', '혼합 콘텐츠(http://) 0', not mixed, mixed[:2], warn=True)
    blank = [a for a in p.a if (a.get('target') == '_blank') and 'noopener' not in (a.get('rel') or '') and 'noreferrer' not in (a.get('rel') or '')]
    r('C24', '새 창 링크 noopener', not blank, len(blank), warn=True)
    h_nodata = re.sub(r'data:[^"\')\s]+', '', h)
    sec = [pat for pat in SECRET if re.search(pat, h_nodata)]
    r('C25', '비밀 키·토큰 노출 0', not sec, sec)
    pw = [i for i in p.inputs if (i.get('type') or '').lower() == 'password']
    r('C26', '비밀번호 입력칸 없음', not pw, len(pw))
    badf = [f for f in p.forms if (f.get('action') or '').startswith('http://')]
    r('C27', '폼 전송 https', not badf, len(badf))
    hosts = sorted({urlparse(s.get('src')).netloc for s in p.scripts if (s.get('src') or '').startswith('http')} - set(OK_SCRIPT_HOSTS))
    r('C28', '외부 스크립트 허용 목록', not hosts, hosts, warn=True)
    r('C29', 'eval/document.write 없음', not re.search(r'(?<![\w.])eval\(|(?<![\w.])document\.write\(', h), warn=True)
    r('C30', '개인정보 처리방침 안내', bool(re.search(r'개인정보', h)) or 'gip-shared.js' in h, warn=True)
    # D. 표기·준법 12
    r('C31', '대표전화 02-783-3114', '02-783-3114' in txt or '02-783-3114' in h, na=site.get('shared_desk', False) and '02-783-3114' not in h, warn=True)
    r('C32', '운영사 지팍스(GIPAX) 표기', '국회일보사' in h, warn=True)
    r('C33', '사업자등록번호 표기', '882-01-04477' in h, warn=True)
    found = []
    for w in BANNED:
        for m in re.finditer(re.escape(w), txt):
            after = txt[m.end():m.end() + 32]; before = txt[max(0, m.start() - 6):m.start()]
            if re.search(r'없|금지|않|아님|아닙|말|제외|빼', after) or re.search(r'[\'"「‘“]', before) or (w == '1위' and not re.search(r'업계|국내|판매|만족|고객|랭킹', txt[max(0, m.start() - 10):m.start()])): continue
            found.append(w + ':' + txt[max(0, m.start() - 18):m.end() + 8]); break
    r('C34', '금지 표현 0', not found, found)
    inv = site.get('category') == 'invest' or bool(re.search(r'주식|투자|종목|코인', txt))
    r('C35', '투자 고지(투자 권유 아님)', bool(re.search(r'투자 권유|투자권유|투자 판단', txt)), na=not inv)
    med = site.get('category') == 'medical'
    r('C36', '의료 고지(진단은 의료진)', bool(re.search(r'의료진|진단', txt)), na=not med)
    price = bool(re.search(r'[0-9,]{3,}\s*원', txt))
    r('C37', '가격 있으면 부가세 표기', ('부가세' in txt) or site.get('category') == 'book', na=not price, warn=True)
    r('C38', '문의 이메일', 'news@dailypress.co.kr' in h or '@' in txt or 'gip-shared.js' in h, warn=True)
    r('C39', '가짜 카운트다운 없음', not re.search(r'남은 시간\s*\d|countdown', h, re.I), warn=True)
    ai = 'AI' in txt
    r('C40', 'AI 활용 표시', bool(re.search(r'AI\s?(생성|활용|보조|기반|로 만든|가 만든)|인공지능', txt)), na=not ai, warn=True)
    r('C41', '저작권·연도 표기', bool(re.search(r'©|Copyright|20(25|26|27)', h)), warn=True)
    r('C42', '어워즈 공고 또는 패밀리 안내', ('gip-awards-notice' in h) or ('gip-shared.js' in h), warn=True)
    # E. 패밀리·공통 4
    r('C43', 'GIP 공용 스크립트(gip-shared.js)', 'gip-shared.js' in h, warn=True)
    r('C44', 'GIP 패밀리 연결', bool(re.search(r'GIP|패밀리', h)))
    # F. 기술 6
    lds_ok, lds_bad = 0, 0
    for x in p.ld:
        try: json.loads(x); lds_ok += 1
        except Exception: lds_bad += 1
    r('C45', '구조화 데이터 1개 이상', lds_ok >= 1, lds_ok, warn=True)
    r('C46', '구조화 데이터 문법 오류 0', lds_bad == 0, lds_bad)
    repo = os.path.join(ROOT, site['repo'])
    r('C47', 'robots.txt', os.path.exists(os.path.join(repo, 'robots.txt')))
    smp = os.path.join(repo, 'sitemap.xml'); sm = open(smp, encoding='utf-8', errors='ignore').read() if os.path.exists(smp) else ''
    r('C48', '사이트맵에 이 페이지', site['url'].split('#')[0].rstrip('/') in sm or site['url'].split('#')[0] in sm, na=not sm or site.get('hash_page', False))
    rel = [a.get('href') for a in p.a if (a.get('href') or '') and not re.match(r'^(https?:|mailto:|tel:|#|javascript:|data:|sms:|//)', a.get('href'))]
    base = os.path.dirname(os.path.join(repo, site['file']))
    broken = []
    for u in rel:
        u2 = u.split('#')[0].split('?')[0]
        if not u2: continue
        cand = os.path.normpath(os.path.join(repo, u2.lstrip('/')) if u2.startswith('/') else os.path.join(base, u2))
        if not (os.path.exists(cand) or os.path.exists(cand + '.html') or os.path.exists(os.path.join(cand, 'index.html'))): broken.append(u)
    r('C49', '내부 링크 깨짐 0', not broken, broken[:4])
    # C50 (2026-12-17 대표 지시): 메뉴를 하나씩 눌러 내용이 맞게 나오는지 — 정적(대상 id·파일 존재) + 라이브(라이브 크로스체크 menuCheck 결과)
    nav_links = re.findall(r'(?is)<(?:header|nav)\b.*?</(?:header|nav)>', h)
    hrefs = []
    for blk in nav_links: hrefs += re.findall(r'<a\b[^>]*href=["\']([^"\']+)', blk)
    ids = set(p.ids) | set(re.findall(r"""id\s*=\s*\\?["']([\w-]+)""", h))
    sbad = [u for u in dict.fromkeys(hrefs) if u.startswith('#') and len(u) > 1 and u[1:] not in ids]
    lv = (live or {}).get(site.get('live')) or {}
    m = lv.get('menu') or {}
    lbad = m.get('bad') or []
    # 공통 레이어·스크립트가 만드는 대상(id)은 정적 검사로 알 수 없으니 라이브 결과가 있으면 라이브를 우선한다
    ok = (not lbad) if m else (not sbad)
    r('C50', '메뉴 클릭 후 내용 확인(메뉴→대상·페이지 정상 표시)', ok, (f"라이브 {m.get('total', 0)}개 중 문제 {len(lbad)}: " + ' / '.join(lbad[:3])) if m else f'정적 대상 없음 {sbad[:4]}', warn=not m and bool(sbad))
    return R


def site50(site, h, p, txt, live):
    R = []
    def r(n, name, ok, info='', warn=False, na=False):
        R.append({'id': f'S{n:02d}', 'name': name, 'res': 'NA' if na else ('PASS' if ok else ('WARN' if warn else 'FAIL')), 'info': str(info)[:160]})
    title = p.titles[0] if p.titles else ''
    brand = site['brand']; alias = site.get('alias', [])
    names = [brand] + alias
    hit = lambda s: any(n.lower() in (s or '').lower() for n in names)
    r(1, '제목에 브랜드명', hit(title), title[:40], na=site.get('hash_page', False))
    r(2, '설명에 브랜드명', hit(p.meta.get('description', '')), warn=True, na=site.get('hash_page', False))
    r(3, 'og:title에 브랜드명', hit(p.meta.get('og:title', '')), warn=True, na=site.get('hash_page', False))
    h1txt = re.findall(r'(?is)<h1\b[^>]*>(.*?)</h1>', h)
    r(4, 'H1 문장(6자 이상) + 제목에 브랜드', bool(h1txt) and len(text_of(h1txt[0]).strip()) >= 6 and (hit(title) or site.get('hash_page', False)), text_of(h1txt[0])[:40] if h1txt else '', warn=True)
    canon = next((l.get('href') for l in p.links if (l.get('rel') or '').lower() == 'canonical'), '')
    host = urlparse(site['url']).netloc
    r(5, 'canonical 주소가 이 홈 도메인', (urlparse(canon).netloc.replace('www.', '') == host.replace('www.', '')) if canon else False, canon, na=site.get('hash_page', False) or not canon)
    # 6~25 핵심 키워드 20개 노출 (지정 없으면 페이지가 선언한 meta keywords 를 본문에서 확인)
    # 지정 핵심어가 20개 미만이면 페이지가 선언한 meta keywords 로 나머지를 채움(2026-12-25: 에이전트가 핵심어를 1개씩 더해도 기존 확인 범위가 줄지 않게)
    mk = [k.strip() for k in p.meta.get('keywords', '').split(',') if k.strip()]
    site = dict(site, kw=list(dict.fromkeys(site['kw'] + mk))[:20])
    for i, k in enumerate((site['kw'] + [''] * 20)[:20]):
        r(6 + i, f'핵심어 노출: {k}' if k else '핵심어(미지정)', (k in txt) if k else True, na=not k, warn=True)
    # 26~35 필수 구역 10개
    secs = (site.get('sections', []) + [''] * 10)[:10]
    for i, sname in enumerate(secs):
        ok = bool(sname) and (sname in txt or sname in h)
        r(26 + i, f'필수 구역: {sname}' if sname else '필수 구역(미지정)', ok, na=not sname, warn=True)
    # 36 CTA
    r(36, f"행동 버튼: {site.get('cta', '')}", site.get('cta', '') in txt, warn=True)
    r(37, '사전 예약·문의 연결', bool(re.search(r'gip-reserve|예약|문의|상담|신청', h)))
    r(38, '바로앱·패밀리 교차 링크', bool(re.search(r'baroapp\.kr|globalinvestpartner\.com|gipax\.kr', h)), warn=True)
    cat = site.get('category')
    r(39, '분야별 고지(투자·의료·아동·정부)', {
        'invest': bool(re.search(r'투자 권유|투자권유', txt)), 'medical': bool(re.search(r'의료진|진단', txt)),
        'kids': bool(re.search(r'보호자|부모', txt)), 'gov': bool(re.search(r'기관|정부24|기업마당|공고', txt))}.get(cat, True), cat, na=cat not in ('invest', 'medical', 'kids', 'gov'))
    r(40, 'FAQ·질문 안내', bool(re.search(r'FAQ|자주 묻는|Q\.|Q&A|궁금|질문', txt)), warn=True)
    # 41~50 라이브(실제 화면) — GitHub Actions 라이브 크로스체크 결과
    lv = live.get(site['live']) if live else None
    if not lv:
        for i in range(10): r(41 + i, '라이브 결과', False, '라이브 결과 없음', warn=True)
        return R
    v = {x['w']: x for x in lv.get('views', [])}
    for i, w in enumerate((1280, 390)):
        x = v.get(w, {})
        b = 41 + i * 5
        r(b, f'{w}px 응답 200', x.get('status') == 200, x.get('status'))
        r(b + 1, f'{w}px 콘솔 오류 0', not x.get('errors'), x.get('errors', [])[:2])
        r(b + 2, f'{w}px 가로 넘침 없음', x.get('overflow') is False, x.get('ovEl') or x.get('overflow'))   # 2026-12-23: 넘친 요소 표시(라이브 점검 ovEl)
        r(b + 3, f'{w}px 빈 간격 3cm 이하', not x.get('gaps'), x.get('gaps', [])[:2])
        # 2026-12-19: 라이브 크로스체크(check.mjs) 기준에 맞춤 — 32개 홈(+GIP 모멘텀 1칸) 데스크 32~33칸, 삶의 신호 사주 상자는 폐지(3일 연속 WARN 해소)
        # 2026-12-20: 패밀리 39곳 확대(12-19) 뒤 '32칸' 고정 판정이 23홈 WARN 오탐 → gip-shared.js FAM 길이(N)로 N~N+1칸 판정
        r(b + 4, f'{w}px 안내 데스크 {FAMN}칸', FAMN <= (x.get('desk') or 0) <= FAMN + 1, f"desk {x.get('desk')}", warn=True)
    return R


def main():
    a = sys.argv
    live_p = a[a.index('--live') + 1] if '--live' in a else os.path.join(ROOT, 'baroapp-kr/ops/live-check/latest.json')
    out = a[a.index('--out') + 1] if '--out' in a else '/tmp/v100.json'
    md = a[a.index('--md') + 1] if '--md' in a else '/tmp/v100.md'
    live = {}
    if os.path.exists(live_p):
        L = json.load(open(live_p, encoding='utf-8'))
        live = {x['url']: x for x in L.get('results', [])}
    rep = []
    for s in SITES:
        h = load_site_html(s)
        if h is None:
            rep.append({'site': s['brand'], 'error': '원본 파일 없음', 'score': 0, 'checks': []}); continue
        p = P(); p.feed(h); txt = text_of(h)
        cs = common50(s, h, p, txt, live) + site50(s, h, p, txt, live)
        fail = [c for c in cs if c['res'] == 'FAIL']; warn = [c for c in cs if c['res'] == 'WARN']
        scored = [c for c in cs if c['res'] != 'NA']
        score = round(100 * sum(1 for c in scored if c['res'] != 'FAIL') / max(1, len(scored)), 1)
        rep.append({'site': s['brand'], 'url': s['url'], 'score': score, 'fail': len(fail), 'warn': len(warn), 'na': len(cs) - len(scored), 'checks': cs})
    json.dump(rep, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    ok_all = all(x.get('fail', 1) == 0 for x in rep)
    L = [f"# GIP 24개 홈 정밀 검증 100 — {'클로드 OK ✅' if ok_all else '클로드 보류 ⛔'}", '',
         f"| # | 홈 | 점수 | 실패 | 확인 필요 | 해당 없음 |", '|---|---|---|---|---|---|']
    for i, x in enumerate(rep, 1):
        L.append(f"| {i} | {x['site']} | {x['score']} | {x.get('fail','-')} | {x.get('warn','-')} | {x.get('na','-')} |")
    L += ['', '## 실패 항목(고쳐야 함)']
    for x in rep:
        for c in x['checks']:
            if c['res'] == 'FAIL': L.append(f"- {x['site']} · {c['id']} {c['name']} — {c['info']}")
    open(md, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    tot_f = sum(x.get('fail', 0) for x in rep)
    print(f"홈 {len(rep)} · 실패 {tot_f} · 확인 필요 {sum(x.get('warn',0) for x in rep)} · {'OK' if ok_all else 'HOLD'}")


if __name__ == '__main__':
    main()
