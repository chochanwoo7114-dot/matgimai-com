"""회의 결과 → 공용 송출함 → 네 채널. 글을 올리기 직전에 GitHub Actions 가 먼저 실행.

모으는 곳(모두 공개 저장소의 파일):
 1. 아침 마케팅 회의  baroapp-kr/ops/marketing24/today_MMDD.json — 홈별 제안 가운데 하루 PER_DAY 건(홈 순번대로)
 2. 에이전트 송출함    baroapp-kr·gipax-kr 의 ops/sns/outbox.json — [{id,date,at,text,media,src}]
검사(하나라도 걸리면 넣지 않고 rejected.json 에 이유를 남김): 금지 표현, 글자 수, 링크가 실제로 열리는지, 홍보 보류 홈, 같은 글 반복.
"""
import json, os, re, sys, urllib.request
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
KST = timezone(timedelta(hours=9))
RAW = "https://raw.githubusercontent.com/chochanwoo7114-dot/"
SITE = "https://matgimai.com/cards/"
HOLD = ("lifesignal", "fingame")            # 결제 심사 중·패밀리에서 빠진 홈
SKIP = ("gip-reserve",)                     # 결제 전 예약 페이지는 회의 글로 내보내지 않음
BAN = re.compile(r"최초|최고|유일|1위|보장(?!하지)|무조건|벤치마킹|무료 미끼|공식 파트너|목표가|마감 임박|100\s?%")
TIMES = {3: ("10:30", "12:40", "17:30"), 2: ("10:30", "17:30"), 1: ("17:30",)}
MAX_DAY = 5
CAR, CAR_DAY = "캐러셀", 3                    # 카드 10장 묶음(gipax-kr/ops/carousel)은 하루 3편까지 따로
INSIDE = re.compile(r"첫 도장|스탬프|순번|\b\d+일차|MK-\d+|군단")   # 처음 보는 사람은 모르는 내부 말
END = "더 자세한 기사는 thedailymoney.com에서 확인"


def fetch(path):
    try:
        with urllib.request.urlopen(RAW + path, timeout=30) as r:
            return json.load(r)
    except Exception:
        return None


def alive(url):
    try:
        req = urllib.request.Request(url.split("#")[0], headers={"User-Agent": "Mozilla/5.0 GIP-relay"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status == 200
    except Exception:
        return False


def problems(q, queue):
    t, out = q.get("text", ""), []
    if not t.strip():
        return ["빈 글"]
    if BAN.search(t):
        out.append("금지 표현: " + BAN.search(t).group(0))
    if INSIDE.search(t):
        out.append("처음 보는 사람이 모를 말: " + INSIDE.search(t).group(0))
    if len(t) > 460:
        out.append(f"글자 수 {len(t)}")
    if any(h in t for h in HOLD):
        out.append("홍보 보류 홈")
    if "thedailymoney.com" not in t:
        out.append("끝 문구 없음")
    head = t.splitlines()[0].strip()
    if any(head == x["text"].splitlines()[0].strip() for x in queue):
        out.append("같은 첫 줄이 이미 있음")
    for u in re.findall(r"https?://[^\s)]+", t):
        if not alive(u):
            out.append("열리지 않는 주소: " + u)
    return out


def from_meeting(day):
    d = fetch(f"baroapp-kr/main/ops/marketing24/today_{day:%m%d}.json")
    if not d or d.get("date") != f"{day:%Y-%m-%d}":
        return []
    homes = [k for k in sorted(d["items"]) if not any(h in k for h in HOLD + SKIP)]
    out, n = [], len(homes)
    start = (day.toordinal() * 7) % n if n else 0        # 날마다 다른 홈부터
    for i in range(n):
        k = homes[(start + i) % n]
        v = d["items"][k]
        text = f"{v['head']}\n{v['body']}\n👉 {v['href']}\n(광고 · GIP 자사 안내)\n{END}"
        if any(w in v["body"] + v["head"] for w in ("준비 중", "예약")):
            continue
        out.append({"id": f"{day:%Y-%m-%d}-mk-{re.sub(r'[^a-z0-9]+', '-', k.lower()).strip('-')}", "date": f"{day:%Y-%m-%d}", "text": text, "src": f"아침 회의 · {v['agent']}"})
    return out


def main():
    qp, rp = os.path.join(HERE, "queue.json"), os.path.join(HERE, "rejected.json")
    queue = json.load(open(qp, encoding="utf-8"))
    rejected = json.load(open(rp, encoding="utf-8")) if os.path.exists(rp) else {}
    now = datetime.now(KST)
    day = now.date()
    today = f"{day:%Y-%m-%d}"
    ids = {q.get("id") or f"{q['date']}-{q['slot']}" for q in queue}
    added = []

    def take(q):
        why = problems(q, queue)
        if why:
            rejected[q["id"]] = {"at": now.strftime("%Y-%m-%d %H:%M"), "src": q.get("src", ""), "why": why, "head": q["text"].splitlines()[0][:60] if q.get("text") else ""}
            return False
        if q.get("media") is None:                       # 인스타그램용 카드 1장
            import cards
            name = q["id"] + ".png"
            os.makedirs(cards.OUT, exist_ok=True)
            cards.card(q, os.path.join(cards.OUT, name))
            q["media"] = [SITE + name]
        queue.append(q); ids.add(q["id"]); added.append(q["id"])
        return True

    # 캐러셀(하루 3편, 상한과 따로 셈): 아직 올리지 않은 것은 송출함의 최신 글·그림으로 맞춤(고친 글이 그대로 반영되게)
    got = fetch("gipax-kr/main/ops/sns/outbox.json")
    done = json.load(open(os.path.join(HERE, "ledger.json"), encoding="utf-8"))
    if got is not None:
        old = [q for q in queue if q.get("src") == CAR and q["id"] not in done and q["date"] >= today]
        for q in old:
            queue.remove(q); ids.discard(q["id"])
        before = {q["id"] for q in old}
        for q in got:
            if q.get("src") != CAR or q.get("date", "") < today or q["id"] in done or sum(x["date"] == q["date"] and x.get("src") == CAR for x in queue) >= CAR_DAY:
                continue
            if not (q.get("media") and alive(q["media"][0]) and alive(q["media"][-1])):   # 그림이 아직 안 열리면 다음 번에 다시 봄
                print("그림이 아직 열리지 않음:", q["id"]); continue
            rejected.pop(q["id"], None)
            if take(dict(q)) and q["id"] in before:
                added.remove(q["id"])
    for repo in ("baroapp-kr", "gipax-kr"):
        for q in fetch(f"{repo}/main/ops/sns/outbox.json") or []:
            if q.get("src") == CAR:
                continue
            if q.get("id") and q["id"] not in ids and q["id"] not in rejected and q.get("date", "") >= today and q.get("at"):
                if sum(x["date"] == q["date"] and x.get("src") != CAR for x in queue) < MAX_DAY:
                    take(dict(q))
    # 아침 회의 글: 하루 상한에서 남는 자리만큼(최대 3건), 아직 지나지 않은 시각에
    if now.hour >= 7 and not any("-mk-" in i and i.startswith(today) for i in ids):
        used = sum(q["date"] == today and q.get("src") != CAR for q in queue)
        room = max(0, min(3, 2 - used))      # 2027-01-01 대표 지시(마케팅 전면 수정): 글이 이미 2건 이상이면 회의 글은 더하지 않음
        slots = [t for t in TIMES.get(room, ()) if t > now.strftime("%H:%M")]
        for q in from_meeting(day):
            if not slots:
                break
            if q["id"] in rejected:
                continue
            q["at"] = slots[0]
            if take(q):
                slots.pop(0)
    # 오래된 줄 정리(장부에는 그대로 남음)
    keep = f"{day - timedelta(days=30):%Y-%m-%d}"
    queue = sorted((q for q in queue if q["date"] >= keep), key=lambda q: (q["date"], q.get("at") or {"am": "08:00", "pm": "20:00"}[q["slot"]]))
    rejected = {k: v for k, v in rejected.items() if v["at"] >= keep}
    json.dump(queue, open(qp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(rejected, open(rp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("송출함에 넣음:", added or "없음", "· 거른 글", len(rejected))


if __name__ == "__main__":
    main()
