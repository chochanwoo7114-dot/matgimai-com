"""GIP 24개 홈 체크리스트 100 — 매일 05시 루틴 (2026-12-13)
구성: 화면·검색 품질 30(qa30.py) + 판매 안전 10(launch_guard.py) + 소비자·구독·신뢰·성능·보안·접근성 60(이 파일)
실행 순서(GIP_ROOT 아래에 저장소 clone):
  QA_OUT=/tmp/qa30.json python3 matgimai-com/ops/qa30.py
  LG_OUT=/tmp/lg.json   python3 matgimai-com/ops/launch_guard.py
  python3 matgimai-com/ops/check100.py --qa /tmp/qa30.json --lg /tmp/lg.json --out /tmp/c100.json --md /tmp/체크리스트100.md
홈마다 100점 만점. 실패 항목마다 '고칠 곳'을 적습니다. 숫자를 지어내지 않습니다.
"""
import os, re, json, sys
sys.path.insert(0, os.path.dirname(__file__))
from launch_guard import HOMES, FIN

ROOT = os.environ.get('GIP_ROOT', '/home/claude')
QAKEY = {"GIP 지주": "gip", "인텔코어": "intelcore", "큐렌즈": "qlens", "ALL-ACCESS": "gipreserve", "마이이북스토어": "gipreserve",
         "뉴스엔진": "news", "바로앱": "baroapp", "핀게임": "fingame", "키즈머니": "kids", "보조24": "bojo24", "정책자금": "policy",
         "나홀로사장": "solo", "비즈오토": "bizauto", "AI 웹스튜디오": "bizauto", "GIP-AITX": "aitx", "에이전트빌드": "agentbuild",
         "콘텐츠팩토리": "content", "크리에이터스쿨": "creator", "K-메디투어": "meditour", "삶의 신호": "lifesignal", "뷰티수출관": "kbeauty",
         "다국어 영상": "dub", "맡김AI": "matgim", "GIP 보안관": "guard"}
AIH = {"맡김AI", "삶의 신호", "다국어 영상", "콘텐츠팩토리", "에이전트빌드", "GIP-AITX", "K-메디투어", "비즈오토", "AI 웹스튜디오", "크리에이터스쿨"}
MED = {"K-메디투어"}
SECRET = re.compile(r'(sk-[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_\-]{30,}|ghp_[A-Za-z0-9]{30,}|EAA[A-Za-z0-9]{40,}|THAA[A-Za-z0-9]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY)')


def small_body(raw):
    """본문 글자 9~10px 규칙이 있는지 — 장식·축소 표지·SVG 도식 선택자는 제외"""
    for m in re.finditer(r'font-size:\s?(9|10)px', raw):
        o = raw.rfind('{', 0, m.start()); c = raw.rfind('}', 0, m.start())
        if o < 0 or c > o: continue                      # 규칙 블록 밖(인라인 등)은 아래에서 판정
        sel = raw[max(raw.rfind('}', 0, o), raw.rfind('>', 0, o)) + 1:o]
        if not re.search(r':(after|before)|\.gbx-cv|\.bk-cover|\.wheel\b', sel):
            return True
    return bool(re.search(r'style="[^"]*font-size:\s?(9|10)px', raw))   # 인라인 글자 크기는 그대로 판정

def g(pat, s, f=re.I | re.S): return re.search(pat, s, f)

def unlabeled(raw):
    n = 0
    for m in re.finditer(r'<input\b[^>]*>', raw, re.I):
        i = m.group(0)
        if re.search(r'type="(hidden|submit|button|checkbox|radio)"', i) or re.search(r'(aria-label|aria-labelledby|id=)', i): continue
        b = raw[max(0, m.start() - 400):m.start()]
        if b.rfind('<label') > b.rfind('</label>'): continue
        n += 1
    return n

def C(n, name, ok, fix): return (n, name, bool(ok), fix)

def checks(home, raw):
    t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', raw)))
    shared = 'gip-shared.js' in raw
    imgs = re.findall(r'<img\b[^>]*>', raw, re.I)
    blank = re.findall(r'<a\b[^>]*target="_blank"[^>]*>', raw, re.I)
    inputs = re.findall(r'<input\b[^>]*>', raw, re.I)
    kb = len(raw.encode('utf-8')) // 1024
    b64 = sum(len(x) for x in re.findall(r'data:image/[a-z+]+;base64,[A-Za-z0-9+/=]+', raw)) // 1024
    hosts = set(re.findall(r'src="https://([^/"]+)', raw)) | set(re.findall(r'<link[^>]*rel="stylesheet"[^>]*href="https://([^/"]+)', raw))
    ld = re.findall(r'(?is)<script[^>]*application/ld\+json[^>]*>(.*?)</script>', raw)
    def ldok():
        for x in ld:
            try: json.loads(x)
            except Exception: return False
        return bool(ld)
    R = [
     # A. 소비자·구독 안심 (41~55)
     C(41, "구독·환불 안심 약속 노출(공용 데스크)", shared, "gip-shared.js 불러오기 추가"),
     C(42, "해지·위약금 안내", shared or g(r'해지', raw), "해지 방법·위약금 없음 문구"),
     C(43, "청약철회 7일 안내", shared or g(r'청약철회', raw), "청약철회 안내"),
     C(44, "소비자 불만 신고 창구(02-783-2999)", shared or '02-783-2999' in raw, "불만 신고 번호"),
     C(45, "한국소비자원 1372 안내", shared or '1372' in raw, "1372 안내"),
     C(46, "가격 옆 부가세 기준 표기", (not re.search(r'\d원', t)) or g(r'(VAT|부가세)', t), "가격에 VAT 포함/별도 표기"),
     C(47, "'부터' 가격엔 범위 안내", (not g(r'원\s?부터', t)) or g(r'(견적|범위|상담)', t), "'부터' 가격의 범위·견적 기준"),
     C(48, "결제 전 고지(디지털 콘텐츠 철회 제한)", (not g(r'(결제하고|결제하기)', t)) or g(r'(청약철회|철회가 제한|환불)', t), "결제 버튼 옆 철회 제한 고지"),
     C(49, "개인정보 보유 기간 안내", shared or g(r'(보관|보유)[^.]{0,30}(1년|파기|삭제 요청)', t), "보유 기간 문구"),
     C(50, "성과·수익 약속 금지 문구", not g(r'(매출|수익|합격|승인)[^.]{0,12}(보장합니다|책임집니다|100%)', t), "보장 표현 삭제"),
     C(51, "AI 생성·AI 상담 표시(AI 상품 홈)", (home not in AIH) or g(r'AI[^.]{0,20}(생성|표시|상담|가상|참고)', t), "AI 이용 사실 표시"),
     C(52, "의료 고지(진단·처방 안 함)", (home not in MED) or g(r'(진단|처방)', t), "진단·처방 안 함 고지"),
     C(53, "투자 홈 '투자 권유 아님'", (home not in FIN) or g(r'투자 ?권유', raw), "투자 권유 아님 고지"),
     C(54, "사전 예약·문의 창구", g(r'gip-reserve|mailto:|tel:', raw), "예약·문의 링크"),
     C(55, "상품 한눈에 패널 연결(공용 스크립트)", shared, "gip-shared.js"),
     # B. 신뢰 (56~65)
     C(56, "운영사 지팍스(GIPAX) 표기", '지팍스' in raw, "운영사 표기"),
     C(57, "사업자등록번호", '882-01-04477' in raw, "사업자등록번호"),
     C(58, "대표자 표기", '조찬우' in raw, "대표자"),
     C(59, "주소 표기", g(r'강남대로\s?92길', raw), "주소"),
     C(60, "대표전화 02-783-3114", '02-783-3114' in raw, "대표전화"),
     C(61, "이메일 창구", g(r'@(dailypress\.co\.kr|gmail\.com)', raw), "이메일"),
     C(62, "개인정보처리방침 링크", g(r'개인정보 ?처리 ?방침', raw), "방침 링크"),
     C(63, "기준일 표기", g(r'(기준일|20\d\d[-.]\d{1,2}[-.]\d{1,2}|20\d\d년 \d{1,2}월)', t), "정보 기준일"),
     C(64, "가짜 후기·이용자 수 표기 없음", not g(r'(만 ?명(이|의)? (이용|선택)|누적 (이용자|회원) ?\d)', t), "근거 없는 이용자 수 삭제"),
     C(65, "통신판매업 미신고 상태에서 '신고 완료' 표기 없음", not g(r'통신판매업 ?신고 ?완료', t), "통신판매업 표기 정정(신고번호 받은 뒤 표기)"),
     # C. 검색·공유 (66~73)
     C(66, "robots noindex 아님", not g(r'<meta name="robots" content="[^"]*noindex', raw), "noindex 제거"),
     C(67, "구조화 데이터 JSON 문법 정상", ldok(), "ld+json 문법"),
     C(68, "og:image 절대 주소", g(r'property="og:image" content="https://', raw), "og:image https"),
     C(69, "중간 제목 H2 3개 이상", len(re.findall(r'<h2\b', raw, re.I)) >= 3, "H2 구조"),
     C(70, "트위터 카드", g(r'name="twitter:card"', raw), "twitter:card"),
     C(71, "theme-color", g(r'name="theme-color"', raw), "theme-color"),
     C(72, "문서 charset utf-8", g(r'<meta[^>]*charset="?utf-8', raw), "charset"),
     C(73, "FAQ 구조", g(r'(자주 묻는|FAQ)', raw), "FAQ 3문항"),
     # D. 성능 (74~81)
     C(74, "페이지 1.2MB 이하", kb <= 1200, "%dKB → 안 쓰는 코드·이미지 정리" % kb),
     C(75, "인라인 base64 이미지 200KB 이하", b64 <= 200, "base64 %dKB → 파일로 분리" % b64),
     C(76, "이미지 지연 로딩", (len(imgs) <= 3) or sum(1 for i in imgs if 'loading="lazy"' in i) >= len(imgs) // 2, "loading=lazy"),
     C(77, "이미지 크기 지정(width·height)", (not imgs) or sum(1 for i in imgs if 'width=' in i and 'height=' in i) >= len(imgs) * 0.7, "width/height"),
     C(78, "외부 자원 호스트 15곳 이하", len(hosts) <= 15, "외부 호스트 %d곳" % len(hosts)),
     C(79, "http(비보안) 자원 없음", not g(r'(src|href)="http://', raw), "https 로 교체"),
     C(80, "스크립트 블록 60개 이하", len(re.findall(r'<script\b', raw, re.I)) <= 60, "스크립트 통합"),
     C(81, "글꼴 preconnect 또는 시스템 글꼴", (not g(r'fonts\.googleapis', raw)) or g(r'rel="preconnect"', raw), "preconnect"),
     # E. 보안 (82~89)
     C(82, "비밀 키 노출 없음", not SECRET.search(re.sub(r'data:[a-z/+.-]+;base64,[A-Za-z0-9+/=]+', '', raw)), "키 즉시 삭제·재발급"),
     C(83, "새 창 링크 noopener", all('noopener' in x or 'noreferrer' in x for x in blank), "rel=noopener"),
     C(84, "비밀번호 입력칸 없음", not g(r'type="password"', raw), "비밀번호 입력 제거"),
     C(85, "양식 전송 주소 https", not g(r'<form[^>]*action="http://', raw), "action https"),
     C(86, "eval 사용 없음", not g(r'\beval\(', raw), "eval 제거"),
     C(87, "카드번호 입력칸 없음", not g(r'(card-?number|카드 ?번호 ?입력)', raw), "카드 입력은 PG 결제창에서만"),
     C(88, "주민번호 입력칸 없음", not g(r'<(input|textarea)[^>]*(주민|rrn|jumin)', raw), "주민번호 수집 금지"),
     C(89, "외부 추적 스크립트 동의 없이 없음", not g(r'(googletagmanager|facebook\.net/.*/fbevents|connect\.facebook\.net)', raw) or g(r'(쿠키|동의)', t), "추적 도구 고지"),
     # F. 접근성·사용성 (90~100)
     C(90, "버튼에 글자 또는 이름", not re.findall(r'<button\b(?![^>]*aria-label)[^>]*>\s*</button>', raw, re.I), "빈 버튼에 aria-label"),
     C(91, "입력칸 이름표", unlabeled(raw) == 0, "label/aria-label"),
     C(92, "결과 영역 aria-live", (not g(r'<form', raw)) or g(r'aria-live', raw), "aria-live"),
     C(93, "포커스 표시 스타일", g(r':focus', raw), ":focus-visible 스타일"),
     # 2026-12-23: 장식 글리프(:after/:before ◆)·책 표지 축소 그림(.gbx-cv·.bk-cover)·SVG 도식 글자(.wheel)는 본문이 아니므로 제외(오탐 정리) — 본문·배지 글자는 그대로 판정
     C(94, "본문 글자 12px 이상", not small_body(raw), "글자 키우기"),
     C(95, "표 머리칸(th)", (not g(r'<table', raw)) or g(r'<th\b', raw), "th 추가"),
     C(96, "언어 전환·번역 지원", shared, "공용 스크립트"),
     C(97, "모바일 viewport", g(r'name="viewport"', raw), "viewport"),
     C(98, "인쇄 시 공용 상자 숨김", shared, "공용 스크립트"),
     C(99, "다음 단계 안내(#gip-next 또는 CTA)", g(r'(id="gip-next"|상담|신청|예약)', t), "다음 단계 버튼"),
     C(100, "24개 패밀리 연결", shared or g(r'gip-fambanner', raw), "패밀리 배너/공용 스크립트"),
    ]
    return R

def main():
    a = sys.argv
    qa = json.load(open(a[a.index('--qa') + 1]))['result'] if '--qa' in a and os.path.exists(a[a.index('--qa') + 1]) else {}
    lg = json.load(open(a[a.index('--lg') + 1]))['result'] if '--lg' in a and os.path.exists(a[a.index('--lg') + 1]) else {}
    out, md = {}, ["# GIP 24개 홈 체크리스트 100", "", "| 홈 | 품질30 | 판매안전10 | 신규60 | 합계 | 실패 항목 |", "|---|---|---|---|---|---|"]
    for home, (repo, f) in HOMES.items():
        p = os.path.join(ROOT, repo, f)
        raw = open(p, encoding='utf-8', errors='ignore').read() if os.path.exists(p) else ''
        R = checks(home, raw)
        q = qa.get(QAKEY.get(home, ''), {}); qp = q.get('pass', 0)
        l = lg.get(home, {}); lp = l.get('pass', 0)
        np_ = sum(1 for r in R if r[2]); tot = qp + lp + np_
        fails = ["Q%s" % k for k in (q.get('fails') or {}).keys()] + ["L%s" % k for k in (l.get('fails') or {}).keys()] + ["%d %s → %s" % (r[0], r[1], r[3]) for r in R if not r[2]]
        if not q: fails.insert(0, "품질30 미측정")
        out[home] = {"qa30": qp, "lg10": lp, "new60": np_, "total": tot, "fails": fails}
        md.append("| %s | %s | %s | %s | **%s** | %s |" % (home, qp if q else '미측정', lp, np_, tot, '<br>'.join(fails[:8]) + (' 외 %d' % (len(fails) - 8) if len(fails) > 8 else '')))
        print(f"{home:10s} {tot:3d}/100  (30:{qp} 10:{lp} 60:{np_})", '; '.join(fails[:4]))
    T = sum(v['total'] for v in out.values()); M = 100 * len(out)
    ok = all(v['total'] == 100 for v in out.values())
    md[1:1] = ["", f"전체 {T}/{M} · {'클로드 OK ✅ (100%)' if ok else '클로드 보류 ⛔'}", ""]
    if '--out' in a: json.dump({"total": T, "max": M, "ok": ok, "result": out}, open(a[a.index('--out') + 1], 'w'), ensure_ascii=False, indent=1)
    if '--md' in a: open(a[a.index('--md') + 1], 'w').write('\n'.join(md))
    print('TOTAL', T, '/', M, 'OK' if ok else 'HOLD')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
