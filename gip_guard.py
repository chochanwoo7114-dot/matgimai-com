#!/usr/bin/env python3
"""GIP 오류 차단 프로그램 (gip_guard) v1
결과물을 내보내기 전에 자동으로 크로스체크한다.  사용법:
  python3 gip_guard.py site <폴더>            # 홈페이지 폴더 검사
  python3 gip_guard.py deploy <로컬> <저장소>   # 배포본이 로컬과 같은지
  python3 gip_guard.py model <model.json>     # 매출 모델 숫자 정합성
  python3 gip_guard.py text <파일...>          # 칼럼·책·문서 원고 검사
종료 코드 0 = 통과, 1 = 오류(FAIL) 있음.  WARN 은 사람이 확인할 항목.
"""
import json, os, re, subprocess, sys
from html.parser import HTMLParser

OK_PHONE = {"02-783-3114"}
OK_EMAIL = {"chochanwoo7114@gmail.com", "news@dailypress.co.kr", "news@globalinvestpartner.com", "desk@thedailymoney.com"}
PLACEHOLDER = re.compile(r"lorem ipsum|TODO|TBD|FIXME|XXX|\{\{.*?\}\}|undefined|NaN원|\[object Object\]|예시 텍스트|여기에 입력", re.I)
FAKE = re.compile(r"(만족도\s*\d{2,3}\s*%|업계\s*1위|국내\s*최초|누적\s*(회원|고객)\s*[\d,]+\s*(명|만)|★{4,5}\s*\S+\s*(님|고객))")
INVEST = re.compile(r"(투자|수익률|종목|매수|매도|주식|코인|비트코인)")
DISCLAIM = re.compile(r"투자\s*권유(가)?\s*아님|투자\s*권유가\s*아닙니다|투자 권유를 목적으로 하지|(매수|매도|투자)[^.。]{0,15}권유하지\s*않")
PHONE = re.compile(r"\b0\d{1,2}-\d{3,4}-\d{4}\b")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
MAGIC = {".jpg": b"\xff\xd8", ".jpeg": b"\xff\xd8", ".png": b"\x89PNG", ".pdf": b"%PDF", ".gif": b"GIF8", ".webp": b"RIFF"}

R = {"FAIL": [], "WARN": []}
def fail(m): R["FAIL"].append(m)
def warn(m): R["WARN"].append(m)

class Refs(HTMLParser):
    def __init__(s):
        super().__init__(); s.refs = []; s.title = None; s._t = False; s.ids = set(); s.anchors = []; s.text = []
    def handle_starttag(s, tag, a):
        a = dict(a)
        if a.get("id"): s.ids.add(a["id"])
        if tag == "title": s._t = True
        for k in ("src", "href"):
            v = a.get(k)
            if v: s.refs.append((tag, v))
        if tag == "img" and "alt" not in a: s.anchors.append("img-no-alt:" + a.get("src", "?"))
    def handle_endtag(s, tag):
        if tag == "title": s._t = False
    def handle_data(s, d):
        if s._t: s.title = (s.title or "") + d
        s.text.append(d)

def check_text(name, txt):
    for m in PLACEHOLDER.finditer(txt):
        ctx = txt[max(0, m.start()-25):m.end()+25].replace("\n", " ")
        if m.group(0).lower() == "undefined" and ("=== undefined" in ctx or "!== undefined" in ctx or "typeof" in ctx): continue
        fail(f"{name}: 미완성/자리표시 문구 '{m.group(0)}' … {ctx}")
    for m in FAKE.finditer(txt):
        warn(f"{name}: 근거 확인 필요한 과장·실적 표현 '{m.group(0)}'")
    for p in set(PHONE.findall(txt)) - OK_PHONE:
        warn(f"{name}: 대표번호가 아닌 전화번호 {p}")
    for e in set(EMAIL.findall(txt)):
        if e.lower() not in OK_EMAIL and not re.search(r"\.(png|jpg|js|css|webp)$", e) and "example" not in e:
            warn(f"{name}: 등록되지 않은 이메일 {e}")
    if len(INVEST.findall(txt)) >= 3 and not DISCLAIM.search(txt):
        fail(f"{name}: 투자 관련 내용인데 '투자 권유 아님' 고지 없음")

def site(root):
    files = sorted(os.listdir(root)); htmls = [f for f in files if f.endswith(".html") and not re.match(r"^(google[0-9a-f]+|naver[0-9a-f]+)\.html$", f)]  # 검색엔진 소유권 확인 파일은 웹페이지가 아님(2026-12-06)
    for f in files:
        p = os.path.join(root, f); ext = os.path.splitext(f)[1].lower()
        if os.path.getsize(p) == 0 and os.path.basename(f) not in (".nojekyll", ".gitkeep"): fail(f"{f}: 빈 파일")  # GitHub Pages 표식은 비어 있어야 정상(2026-12-11)
        if ext in MAGIC and not open(p, "rb").read(4).startswith(MAGIC[ext]): fail(f"{f}: 확장자와 실제 형식 불일치(깨진 파일)")
        if ext == ".json":
            try: json.load(open(p, encoding="utf-8"))
            except Exception as e: fail(f"{f}: JSON 오류 {e}")
        if ext == ".js":
            r = subprocess.run(["node", "--check", p], capture_output=True, text=True)
            if r.returncode: fail(f"{f}: JS 문법 오류 {r.stderr.strip()[:200]}")
    for f in htmls:
        src = open(os.path.join(root, f), encoding="utf-8").read(); h = Refs(); h.feed(src)
        if not (h.title or "").strip(): fail(f"{f}: <title> 없음")
        if 'name="viewport"' not in src: warn(f"{f}: 모바일 viewport 없음")
        for tag, v in h.refs:
            if re.match(r"^(https?:|mailto:|tel:|sms:|data:|javascript:|//)", v):
                if v.startswith("mailto:") and v[7:].split("?")[0].lower() not in OK_EMAIL: warn(f"{f}: mailto 주소 확인 {v[:60]}")
                continue
            if "{{" in v: continue  # 템플릿 값(실행 시 채워짐)
            if v.startswith("#"):
                if len(v) > 1 and v[1:] not in h.ids: warn(f"{f}: 페이지 안에 없는 앵커 {v}")
                continue
            path = v.split("#")[0].split("?")[0].lstrip("/")
            if not path: continue
            cand = [path, path + ".html", os.path.join(path, "index.html")]
            if not any(os.path.exists(os.path.join(root, c)) for c in cand):
                fail(f"{f}: 깨진 링크/누락 파일 → {v}")
        for m in re.finditer(r"fetch\(\s*['\"]([^'\"]+)['\"]", src):
            u = m.group(1)
            u = u.split("?")[0].split("#")[0]  # 주소 뒤 ?v= 같은 캐시 꼬리표는 파일 이름이 아님(2026-12-06 수정)
            if not u.startswith("http") and not os.path.exists(os.path.join(root, u.lstrip("/"))): fail(f"{f}: fetch 대상 파일 없음 → {u}")
        for a in h.anchors[:3]: warn(f"{f}: 대체텍스트(alt) 없는 이미지 {a[12:]}")
        body = re.sub(r"<script.*?</script>|<style.*?</style>", " ", src, flags=re.S)
        plain = re.sub(r"<[^>]+>", " ", body)
        if "{{" in plain:
            plain = render(os.path.join(root, f), f)
            if plain is None: continue
        check_text(f, plain)

def render(path, name):
    """템플릿({{...}})을 쓰는 페이지는 실제 브라우저로 열어 방문자가 보는 화면을 검사한다."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        warn(f"{name}: 브라우저 렌더링 검사 불가(playwright 없음)"); return None
    errs = []
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844})
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file://" + os.path.abspath(path)); pg.wait_for_timeout(2500)
        txt = pg.inner_text("body")
        overflow = pg.evaluate("document.documentElement.scrollWidth > window.innerWidth + 2")
        b.close()
    for e in errs[:5]: fail(f"{name}: 실행 중 스크립트 오류 {e[:160]}")
    if overflow: warn(f"{name}: 휴대폰 화면에서 가로로 넘침")
    return txt

def deploy(local, repo):
    for f in sorted(os.listdir(local)):
        a, b = os.path.join(local, f), os.path.join(repo, f)
        if not os.path.exists(b): fail(f"배포 누락: {f}")
        elif open(a, "rb").read() != open(b, "rb").read(): fail(f"배포본이 로컬과 다름: {f}")

def model(path):
    m = json.load(open(path, encoding="utf-8")); arpu = {p[0]: p[3] for p in m["P"]}
    totals = [sum(m["R"][k][i] for k in m["R"]) for i in range(len(m["Y"]))]
    if "T" in m and m["T"] != totals: fail(f"연 합계 불일치 {m['T']} vs {totals}")
    for k, rev in m["R"].items():
        for i, y in enumerate(m["Y"]):
            calc = m["cust"][k][i] * arpu[k] / 1e8
            if abs(calc - rev[i]) > max(0.05 * rev[i], 0.1): fail(f"{k} {y}: 고객수×객단가 {calc:.1f}억 ≠ 매출 {rev[i]}억")
    for y, w in m.get("W", {}).items():
        if abs(sum(w) - 1) > 1e-6: fail(f"{y} 월별 비중 합계 {sum(w):.4f} ≠ 1")
    print("연 합계(억):", dict(zip(m["Y"], totals)))

def text(paths):
    for p in paths: check_text(os.path.basename(p), open(p, encoding="utf-8").read())

if __name__ == "__main__":
    mode, args = sys.argv[1], sys.argv[2:]
    {"site": lambda: site(args[0]), "deploy": lambda: deploy(*args), "model": lambda: model(args[0]), "text": lambda: text(args)}[mode]()
    for k in ("FAIL", "WARN"):
        for x in R[k]: print(f"[{k}] {x}")
    print(f"결과: 오류 {len(R['FAIL'])}건, 확인 필요 {len(R['WARN'])}건 → {'통과' if not R['FAIL'] else '차단'}")
    sys.exit(1 if R["FAIL"] else 0)
