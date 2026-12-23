# -*- coding: utf-8 -*-
"""GIP 홈페이지 품질 자동 점검·적용 프로그램 (스킬 100 기준).
사용법:
  python3 skills_audit.py --work /tmp/gipq --out ./out [--clone] [--apply] [--browser] [--prev ./out/scores.json]
  --clone   : 공개 저장소를 work 폴더로 내려받음
  --apply   : 공통 격상층(upg-lite)이 없는 페이지에 자동 적용(파일 수정, 배포는 별도)
  --browser : Playwright로 오류·가로 넘침·흔들림(CLS)·본문 글자 크기 점검
결과: out/scores.json, out/report.md, out/council_YYYY-MM-DD.md, out/changed.txt
"""
import argparse, datetime, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from skills100 import as_dicts as skills, AREAS
from sites import as_dicts as sites, COUNCIL, GH

INVEST = re.compile(r'(투자|수익률|종목|매수|매도|주식|코인|비트코인)')
DISCLAIM = re.compile(r'투자\s*권유(가)?\s*아님|투자\s*권유가\s*아닙니다|투자 권유를 목적으로 하지|(매수|매도|투자)[^.。]{0,15}권유하지\s*않')
FAKE = re.compile(r'(만족도\s*\d{2,3}\s*%|업계\s*1위|국내\s*최초|누적\s*(회원|고객)\s*[\d,]+\s*(명|만)|★{4,5}\s*\S+\s*(님|고객))')
MERGED = '<!-- gip-merge-redirect -->'  # 사이트 통합 후 남은 넘겨주기 페이지 표시
PLACE = re.compile(r'lorem ipsum|\bTODO\b|\bTBD\b|FIXME|예시 텍스트|여기에 입력', re.I)

def strip_data(s):
    return re.sub(r'data:[^"\')\s]+', 'DATA', s)

def text_of(s):
    t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', s, flags=re.S)
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t))

def static_checks(raw):
    s = strip_data(raw)
    head = s[:s.find('</head>')] if '</head>' in s else s[:20000]
    txt = text_of(s)
    R = {}
    t = re.search(r'<title>(.*?)</title>', s, re.S); tl = len(t.group(1).strip()) if t else 0
    d = re.search(r'<meta name="description" content="([^"]*)"', s); dl = len(d.group(1)) if d else 0
    R['title_len'] = 10 <= tl <= 65
    R['desc_len'] = 50 <= dl <= 160
    R['canonical'] = 'rel="canonical"' in head
    R['https_canonical'] = bool(re.search(r'rel="canonical" href="https://', head))
    R['og_basic'] = all(k in head for k in ('og:title', 'og:description', 'og:image'))
    R['twitter_card'] = 'twitter:card' in head
    R['jsonld'] = 'application/ld+json' in s
    R['robots_ok'] = 'noindex' not in head
    R['lang_ko'] = bool(re.search(r'<html[^>]*lang="ko', s))
    R['zoom_ok'] = 'user-scalable=no' not in head and 'maximum-scale=1' not in head
    R['icons'] = 'rel="icon"' in head or "rel='icon'" in head or 'apple-touch-icon' in head
    R['h1_one'] = len(re.findall(r'<h1[\s>]', s)) == 1
    lv = [int(x) for x in re.findall(r'<h([1-6])[\s>]', s)]
    R['heading_order'] = all(b - a <= 1 for a, b in zip(lv, lv[1:]))
    R['main_landmark'] = '<main' in s or 'id="main"' in s
    imgs = re.findall(r'<img\b[^>]*>', s)
    R['img_alt'] = all('alt=' in i for i in imgs)
    R['img_dims'] = (not imgs) or sum(1 for i in imgs if 'width=' in i and 'height=' in i) / len(imgs) >= 0.8
    R['img_lazy'] = len(imgs) <= 3 or sum(1 for i in imgs if 'loading="lazy"' in i) >= len(imgs) // 2
    links = re.findall(r'<a\b([^>]*)>(.*?)</a>', s, re.S)
    R['link_text'] = all(re.sub(r'<[^>]+>|\s', '', inner) or 'aria-label' in attrs or '<img' in inner for attrs, inner in links)
    R['noopener'] = all('noopener' in a for a in re.findall(r'<a\b[^>]*target="_blank"[^>]*>', s)) or 'noopener' in s
    ids = re.findall(r'\sid="([^"]+)"', s)
    R['dup_ids'] = len(ids) == len(set(ids))
    inputs = re.findall(r'<(?:input|select|textarea)\b[^>]*>', s)
    inputs = [i for i in inputs if not re.search(r'type="(hidden|submit|button|checkbox|radio)"', i)]
    def labeled(m):
        i = m.group(0)
        if re.search(r'type="(hidden|submit|button|checkbox|radio)"', i) or 'aria-label' in i: return True
        idm = re.search(r'\sid="([^"]+)"', i)
        if idm and f'for="{idm.group(1)}"' in s: return True
        before = s[max(0, m.start() - 300):m.start()]
        return before.rfind('<label') > before.rfind('</label>')
    R['form_labels'] = all(labeled(m) for m in re.finditer(r'<(?:input|select|textarea)\b[^>]*>', s))
    R['skip_link'] = 'upg-skip' in s or re.search(r'href="#(main|content)"', s) is not None
    R['focus_visible'] = ':focus-visible' in s
    R['reduced_motion'] = 'prefers-reduced-motion' in s
    R['print_css'] = '@media print' in s
    R['font_pretendard'] = 'Pretendard' in s
    R['keep_all'] = 'keep-all' in s
    R['clamp_heading'] = 'clamp(' in s
    R['tabular_nums'] = 'tabular-nums' in s
    R['en_font'] = 'Montserrat' in s or 'Inter' in s
    R['text_balance'] = 'text-wrap:balance' in s.replace(' ', '')
    R['accent_var'] = bool(re.search(r'--(upg-accent|accent|brand|primary)\s*:', s))
    R['table_scroll'] = '<table' not in s or 'overflow-x:auto' in s.replace(' ', '')
    R['smooth_scroll'] = 'scroll-behavior:smooth' in s.replace(' ', '') or "behavior:'smooth'" in s
    R['preconnect'] = 'preconnect' in head
    R['ext_scripts'] = len(re.findall(r'<script[^>]+src="https?://', s)) <= 5
    R['page_weight'] = len(raw.encode('utf-8')) <= 1_500_000
    R['share_btn'] = 'data-upg-share' in s or 'navigator.share' in s
    R['back_top'] = 'upg-top' in s
    R['progress'] = 'upg-progress' in s
    R['tel_link'] = 'href="tel:' in s
    R['mobile_bar'] = 'upg-bar' in s
    R['reserve_link'] = 'gip-reserve' in s or '사전 예약' in txt
    R['family_banner'] = 'gip-banners' in s or 'gbw-row' in s
    R['faq_present'] = 'FAQPage' in s or '자주 묻는' in txt
    R['search_present'] = 'type="search"' in s or '검색' in txt
    R['tool_present'] = bool(re.search(r'<(input|select|textarea)\b', s)) or 'canvas' in s
    R['local_store'] = 'localStorage' in s
    bd = s[s.find('<body'):] if '<body' in s else s  # 첫 화면 = 본문 시작 기준(2026-12-08 보정: head 스타일 분량 제외)
    R['cta_above'] = bool(re.search(r'<a\b[^>]*class="[^"]*(btn|cta|button)', bd[:len(bd)//4] if len(bd) > 4000 else bd)) or bool(re.search(r'<button\b', bd[:len(bd)//3]))
    R['operator_info'] = '국회일보사' in txt or 'GIP' in txt
    R['phone_ok'] = all(p == '02-783-3114' for p in re.findall(r'\b0\d{1,2}-\d{3,4}-\d{4}\b', txt))
    R['disclaimer_invest'] = (not INVEST.search(txt)) or bool(DISCLAIM.search(txt))
    R['no_sensitive_input'] = not re.search(r'주민(등록)?번호\s*(입력|<)|type="password"|계좌번호\s*입력', s)
    R['no_partner_claim'] = '공식 파트너' not in txt
    R['no_fake'] = not FAKE.search(txt)
    R['no_placeholder'] = not PLACE.search(txt)
    R['dailymoney_link'] = 'thedailymoney.com' in s
    return R

def browser_checks(path):
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        return {}
    R = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w in (1280, 390):
            pg = b.new_page(viewport={'width': w, 'height': 900})
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.route(re.compile(r'^https?://(?!cdn\.jsdelivr\.net)'), lambda r: r.abort())
            pg.add_init_script("window.__cls=0;new PerformanceObserver(l=>{for(const e of l.getEntries()){if(!e.hadRecentInput)window.__cls+=e.value}}).observe({type:'layout-shift',buffered:true});")
            try:
                pg.goto('file://' + path, wait_until='load', timeout=30000); pg.wait_for_timeout(800)
                ov = pg.evaluate('document.documentElement.scrollWidth-document.documentElement.clientWidth')
                R[f'no_overflow_{w}'] = ov <= 1
                if w == 390:
                    R['cls'] = pg.evaluate('window.__cls') <= 0.1
                    fs = pg.evaluate("(()=>{const p=[...document.querySelectorAll('main p, p')].slice(0,40).map(e=>parseFloat(getComputedStyle(e).fontSize));return p.length?p.sort((a,b)=>a-b)[Math.floor(p.length/2)]:16})()")
                    R['body_font_size'] = fs >= 15
                    body = pg.evaluate('document.body.innerText')
                    R['no_placeholder'] = '{{' not in body and not PLACE.search(body)
            except Exception:
                R[f'no_overflow_{w}'] = False
            R['no_js_errors'] = R.get('no_js_errors', True) and not errs
            if w == 390 and 'no_placeholder' in R: pass
            pg.close()
        b.close()
    return R

def page_files(site, work):
    if not site['repo']:
        f = os.path.join(work, 'artifacts', site['id'] + '.html')  # 아티팩트에서 받아 둔 HTML
        return [f] if os.path.exists(f) else []
    return [os.path.join(work, site['repo'], site['path'])]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--work', default='/tmp/gipq'); ap.add_argument('--out', default='./out')
    ap.add_argument('--clone', action='store_true'); ap.add_argument('--apply', action='store_true')
    ap.add_argument('--browser', action='store_true'); ap.add_argument('--prev')
    a = ap.parse_args()
    os.makedirs(a.work, exist_ok=True); os.makedirs(a.out, exist_ok=True)
    SK = skills(); SI = sites()
    if a.clone:
        for repo in sorted({s['repo'] for s in SI if s['repo']}):
            d = os.path.join(a.work, repo)
            if os.path.isdir(d):
                subprocess.run(['git', '-C', d, 'pull', '-q'], check=False)
            else:
                subprocess.run(['git', 'clone', '-q', '--depth', '1', f'https://github.com/{GH}/{repo}.git', d], check=False)
    changed = []
    if a.apply:
        from lite import apply_lite, maintain
        for s in SI:
            for f in page_files(s, a.work):
                if not os.path.exists(f): continue
                raw = open(f, encoding='utf-8').read()
                if MERGED in raw: continue  # 통합되어 다른 사이트로 넘겨주는 안내 페이지는 손대지 않음(2026-12-11)
                if 'upg-lite' in raw or 'upg-v1' in raw:
                    out = maintain(raw)  # 이미 격상층이 있으면 매일 유지 단계만(2026-12-08)
                else:
                    out = apply_lite(raw, s['url'], s['id'] == 'reserve')
                if out != raw:
                    open(f, 'w', encoding='utf-8').write(out); changed.append(f)
        try:  # 사이트맵 lastmod 를 실제 수정일로 앞당김(2026-12-23 협의체, 여러 번 실행해도 같음)
            from lite import sitemap_lastmod
            for repo in sorted({s['repo'] for s in SI if s['repo']}):
                d = os.path.join(a.work, repo)
                if os.path.isdir(d) and sitemap_lastmod(d):
                    changed.append(os.path.join(d, 'sitemap.xml'))
        except Exception:
            pass
    today = datetime.date.today().isoformat()
    result = {'date': today, 'sites': {}}
    for s in SI:
        files = [f for f in page_files(s, a.work) if os.path.exists(f)]
        if not files:
            result['sites'][s['id']] = {'name': s['name'], 'agent': s['agent'], 'auto': None,
                                        'note': ('아티팩트 — 매주 수요일 주간 디자인 회의에서 점검·수정') if s.get('artifact') else '외부 기사 시스템 — 협의체 수동 점검'}
            continue
        raw0 = open(files[0], encoding='utf-8').read()
        if MERGED in raw0:  # 통합 안내(넘겨주기) 페이지는 점수에서 제외(2026-12-11)
            m = re.search(r'rel="canonical" href="([^"]+)"', raw0)
            result['sites'][s['id']] = {'name': s['name'], 'agent': s['agent'], 'auto': None, 'merged': True,
                                        'note': '통합됨 → ' + (m.group(1) if m else '다른 사이트') + ' (넘겨주기 페이지, 점수 제외)'}
            continue
        R = static_checks(raw0)
        if a.browser: R.update(browser_checks(files[0]))
        res = {}
        for k in SK:
            if k['check'] and k['check'] in R:
                res[k['id']] = bool(R[k['check']])
        passed = sum(res.values()); total = len(res)
        by_area = {}
        for k in SK:
            if k['id'] in res:
                ar = by_area.setdefault(k['area'], [0, 0]); ar[1] += 1; ar[0] += res[k['id']]
        result['sites'][s['id']] = {'name': s['name'], 'agent': s['agent'], 'auto': [passed, total],
                                    'score': round(passed / total * 100, 1), 'by_area': by_area,
                                    'fail': [i for i, v in res.items() if not v]}
    prev = json.load(open(a.prev)) if a.prev and os.path.exists(a.prev) else None
    json.dump(result, open(os.path.join(a.out, 'scores.json'), 'w'), ensure_ascii=False, indent=1)
    open(os.path.join(a.out, 'changed.txt'), 'w').write('\n'.join(changed))
    write_reports(result, prev, SK, SI, a.out, changed)
    print(json.dumps({k: (v.get('score'), v.get('auto')) for k, v in result['sites'].items()}, ensure_ascii=False))

def write_reports(result, prev, SK, SI, out, changed):
    name = {k['id']: k['name'] for k in SK}
    manual = [k for k in SK if not k['check']]
    day = datetime.date.today().toordinal()
    L = [f"# GIP 홈페이지 품질 점검 — {result['date']}", '',
         '| # | 사이트 | 담당 | 자동 점검 | 점수 | 전일 대비 |', '|---|---|---|---|---|---|']
    for s in SI:
        r = result['sites'][s['id']]
        if r['auto'] is None:
            L.append(f"| {s['no']} | {s['name']} | {s['agent']} | {r['note'] if r.get('merged') else ('아티팩트(수요일 회의)' if s.get('artifact') else '외부 시스템')} | — | — |"); continue
        dv = ''
        if prev and prev['sites'].get(s['id'], {}).get('score') is not None:
            dv = f"{r['score'] - prev['sites'][s['id']]['score']:+.1f}"
        L.append(f"| {s['no']} | {s['name']} | {s['agent']} | {r['auto'][0]}/{r['auto'][1]} | {r['score']} | {dv} |")
    fails = {}
    for r in result['sites'].values():
        for i in r.get('fail', []): fails[i] = fails.get(i, 0) + 1
    L += ['', '## 공통으로 많이 놓친 스킬 (상위 10)', '']
    for i, n in sorted(fails.items(), key=lambda x: -x[1])[:10]:
        L.append(f"- {i} {name[i]} — {n}개 사이트")
    if changed:
        L += ['', '## 오늘 자동 적용한 파일', ''] + [f'- {c}' for c in changed]
    open(os.path.join(out, 'report.md'), 'w', encoding='utf-8').write('\n'.join(L))
    # 협의체 회의록
    M = [f"# 홈페이지 품질 협의체 일일 회의 — {result['date']}", '',
         f"의장: {COUNCIL['의장']}", '', '## 분과', ''] + [f"- {k}: {v}" for k, v in COUNCIL['분과'].items()]
    M += ['', '## 1. 성과 공유 (전일 대비 오른 사이트)', '']
    ups = []
    if prev:
        for s in SI:
            r, p = result['sites'][s['id']], prev['sites'].get(s['id'], {})
            if r.get('score') is not None and p.get('score') is not None and r['score'] > p['score']:
                ups.append(f"- {s['name']} {p['score']} → {r['score']} ({s['agent']})")
    M += ups or ['- (첫 회의 또는 변동 없음)']
    M += ['', '## 2. 오늘의 공통 과제', ''] + [f"- {i} {name[i]}" for i, _ in sorted(fails.items(), key=lambda x: -x[1])[:3]]
    M += ['', '## 3. 사이트별 오늘 할 일 (자동 미통과 2 + 사람 점검 1)', '']
    for s in SI:
        r = result['sites'][s['id']]
        if r.get('merged'):
            M.append(f"- **{s['name']}** — {r['note']}"); continue
        auto = [f"{i} {name[i]}" for i in r.get('fail', [])[:2]]
        m = manual[(day + s['no']) % len(manual)]
        items = auto + [f"{m['id']} {m['name']} (사람 점검)"]
        M.append(f"- **{s['name']}** — {s['agent']} · 벤치마킹: {s['peer_type']} → {s['peer_strengths']}")
        for it in items: M.append(f"  - [ ] {it}")
    M += ['', '## 4. 아이디어 회의 규칙', '',
          '- 에이전트마다 하루 1개 개선안: 근거(시상 기준·유사 사이트 강점) + 적용 위치 + 측정 방법',
          '- 다른 사이트에도 쓸 수 있는 개선은 공통 격상층(lite.py)에 넣어 22곳에 동시 적용',
          '- 가짜 숫자·후기 금지, 해외 기업명 미노출, 투자 관련은 "투자 권유 아님" 유지',
          '- 배포 전 gip_guard + 자동 점검 통과, 배포 후 저장소와 비교해 일치 확인']
    open(os.path.join(out, f"council_{result['date']}.md"), 'w', encoding='utf-8').write('\n'.join(M))

if __name__ == '__main__':
    main()
