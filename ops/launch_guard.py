"""GIP 실전(카드 결제 개통) 대비 '원천 차단' 점검 — 24개 홈 x 판매 안전 10항목 (2026-12-13)
qa30.py(화면·검색 품질 30)와 함께 매일 돌립니다. 저장소를 GIP_ROOT 아래에 clone 해 두고 실행:
  GIP_ROOT=/home/claude python3 matgimai-com/ops/launch_guard.py [--products baroapp-kr/ops/growth24/products_out.json]
결과: launch_guard_result.json (홈별 통과 수·실패 항목·고칠 곳). 하나라도 실패하면 종료 코드 1 → 그 홈은 배포·송출 보류.
"""
import os, re, json, sys

ROOT = os.environ.get('GIP_ROOT', '/home/claude')
HOMES = {  # 홈 이름: (저장소, 파일)
 "GIP 지주": ("globalinvestpartner-com", "index.html"), "인텔코어": ("intelcore-kr", "index.html"), "큐렌즈": ("intelcore-kr", "qlens.html"),
 "ALL-ACCESS": ("gip-reserve", "index.html"), "마이이북스토어": ("gip-reserve", "index.html"), "뉴스엔진": ("newsengineai-com", "index.html"),
 "바로앱": ("baroapp-kr", "index.html"), "핀게임": ("fingame-kr", "index.html"), "키즈머니": ("kidsmoneyai-kr", "index.html"),
 "보조24": ("bojo24", "index.html"), "정책자금": ("policyfund-co-kr", "index.html"), "나홀로사장": ("intelcore-kr", "solo/index.html"),
 "비즈오토": ("bizauto-co-kr", "index.html"), "AI 웹스튜디오": ("bizauto-co-kr", "index.html"), "GIP-AITX": ("gipax-kr", "index.html"),
 "에이전트빌드": ("gipax-kr", "agentbuild.html"), "콘텐츠팩토리": ("gipax-kr", "content.html"), "크리에이터스쿨": ("gipax-kr", "creator.html"),
 "K-메디투어": ("gipax-kr", "meditour.html"), "삶의 신호": ("gipax-kr", "lifesignal/index.html"), "뷰티수출관": ("gipax-kr", "kbeauty.html"),
 "다국어 영상": ("gipax-kr", "dub.html"), "맡김AI": ("matgimai-com", "index.html"), "GIP 보안관": ("gipguard-kr", "index.html"),
}
FIN = {"GIP 지주", "인텔코어", "큐렌즈", "ALL-ACCESS", "마이이북스토어", "바로앱", "핀게임", "키즈머니", "나홀로사장", "뉴스엔진"}
CHECKS = [
 (1, "사업자 정보(국회일보사·사업자번호·대표자)"), (2, "대표전화 02-783-3114"), (3, "운영사 주소(강남대로92길 31)"),
 (4, "환불·청약철회·해지 안내"), (5, "개인정보 처리방침 안내"), (6, "입력 양식에 개인정보 수집 동의"),
 (7, "예약·결제·문의 버튼 링크 정상(빈 링크·javascript:void 없음)"), (8, "공개 가격이 상품표(products_out)와 일치"),
 (9, "금지 표현 없음(수익 보장·원금 보장·100% 보장·세계 최초)"), (10, "투자 관련 홈 '투자 권유 아님' 고지"),
]
BAN = re.compile(r'수익(을|이)? ?보장|원금 ?보장|100% ?보장|무조건 (수익|돈)|(세계|국내|업계) ?최초')

def strip(h):
    h = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', h)
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h))

def won(t):
    """'49,000원'·'49만 원'·'150만 원' 같은 표기를 원 단위 정수 집합으로"""
    v = set()
    for a in re.findall(r'(\d{1,3}(?:,\d{3})+)\s*원', t): v.add(int(a.replace(',', '')))
    for a in re.findall(r'(\d+(?:\.\d+)?)\s*만\s*원', t): v.add(int(round(float(a) * 10000)))
    return v

def nums(label):
    label = re.sub(r'\s*[—-]?\s*모델은[^)]*\)?', '', label)
    return sorted(won(label))

def run(prod_path):
    rows = json.load(open(prod_path))['rows'] if prod_path and os.path.exists(prod_path) else []
    out, bad = {}, 0
    for home, (repo, f) in HOMES.items():
        p = os.path.join(ROOT, repo, f)
        if not os.path.exists(p):
            out[home] = {"pass": 0, "fails": {"0": "파일 없음 " + p}}; bad += 1; continue
        raw = open(p, encoding='utf-8', errors='ignore').read(); txt = strip(raw); R, why = {}, {}
        R[1] = bool(re.search(r'국회일보사', raw)) and bool(re.search(r'868-15-02223', raw)) and bool(re.search(r'조찬우', raw))
        R[2] = '02-783-3114' in raw
        R[3] = bool(re.search(r'강남대로\s?92길\s?31', raw))
        R[4] = bool(re.search(r'환불|청약철회|해지', raw))
        R[5] = bool(re.search(r'개인정보 ?(처리|보호)방침|개인정보 수집', raw))
        forms = re.findall(r'(?is)<form.*?</form>', raw)
        pii = [fm for fm in forms if re.search(r'type="(email|tel)"|name="(phone|tel|email)"', fm)]
        R[6] = all(re.search(r'동의', fm) for fm in pii)
        if not R[6]: why[6] = "%d개 양식에 동의 문구 없음" % sum(1 for fm in pii if not re.search(r'동의', fm))
        badl = [m.group(2).strip() for m in re.finditer(r'<a ([^>]*)>\s*([^<]{0,20}(예약|결제|구매|신청|문의)[^<]{0,10})<', raw)
                if re.search(r'href="(\s*|#|javascript:void\(0\);?)"', m.group(1)) and not re.search(r'\b(data-[\w-]+|onclick|id)=', m.group(1))]
        R[7] = not badl
        if badl: why[7] = badl[:4]
        miss = []; have = won(raw)
        for r in rows:
            if r['home'] != home or not r['price'] or '상품 패널 공개' in (r.get('memo') or ''): continue  # 패널(공용 스크립트)로만 공개한 가격은 제외
            for n in nums(r['label'])[:2]:
                if n not in have: miss.append(r['product'] + ':' + format(n, ',') + '원')
        R[8] = not miss
        if miss: why[8] = miss[:5]
        m = [x.group(0) for x in BAN.finditer(txt) if not re.match(r'\s*(·|하지|않|아님|아닙|없|금지|같은|은 없)', txt[x.end():x.end() + 12])
             and not re.search(r'(금지|않|아님|아닙|없)', txt[x.end():x.end() + 25])
             and not re.search(r'(사기|주의|조심|가려|‘|고$)', txt[max(0, x.start() - 40):x.start()])]
        R[9] = not m
        if m: why[9] = sorted(set(m))[:3]
        R[10] = (home not in FIN) or bool(re.search(r'투자 ?권유(가)? ?(아님|아닙니다|아니며|하지)', raw))
        fails = {str(k): why.get(k, dict(CHECKS)[k]) for k, v in R.items() if not v}
        out[home] = {"pass": sum(R.values()), "fails": fails}
        if fails: bad += 1
        print(f"{home:10s} {sum(R.values())}/10", json.dumps(fails, ensure_ascii=False)[:240])
    tot = sum(v['pass'] for v in out.values())
    json.dump({"checks": CHECKS, "result": out, "total": tot, "max": 10 * len(HOMES)},
              open(os.environ.get('LG_OUT', 'launch_guard_result.json'), 'w'), ensure_ascii=False, indent=1)
    print('TOTAL', tot, '/', 10 * len(HOMES))
    return bad

if __name__ == '__main__':
    a = sys.argv
    pp = a[a.index('--products') + 1] if '--products' in a else os.path.join(ROOT, 'baroapp-kr/ops/growth24/products_out.json')
    sys.exit(1 if run(pp) else 0)
