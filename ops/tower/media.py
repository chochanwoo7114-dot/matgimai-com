"""매체 송출 기록 모으기. 읽은 자료(폴더 안 파일)를 날짜별 문서로 바꾼다. 없는 파일은 건너뛴다.
python3 media.py 폴더 [시작날짜]  →  폴더/YYYY-MM.json(달마다 하나, 타워 db media/YYYY-MM 에 씀), days.json  {날짜: {d, p:[[매체, 시각, 제목, 상태, 주소, 조회]]}}
상태: 0 예약, 1 올라감, 2 실패, 3 시각이 지나 못 올림
파일: metricool.json(예약 글 목록), ledger.json(threads-post 장부), ig.json tt.json(metricool 분석 rows),
      news.json(신문 두 곳의 날짜별 기사 수)
      extra.json([[매체, "YYYY-MM-DD HH:MM", 제목, 상태, 주소, 조회]] 유튜브·X·신문 기사처럼 따로 읽은 것)"""
import json, os, re, sys
from datetime import datetime, timedelta
D = sys.argv[1]; S = sys.argv[2] if len(sys.argv) > 2 else "2026-12-01"
N = dict(youtube="yt", tiktok="tt", instagram="ig", threads="th", facebook="fb")
K = {"스레드": "th", "텔레그램": "tg", "페이스북": "fb", "인스타그램": "ig"}


def rd(n, z):
    p = os.path.join(D, n)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else z


def key(u):
    m = re.search(r"/(?:reel|p|video|shorts|post|status)/([\w-]+)", u or "")
    return m.group(1) if m else ""


def head(t):
    return re.sub(r"\s+", " ", next((l for l in (t or "").split("\n") if l.strip() and "쿠팡 파트너스 활동" not in l), ""))[:48]


view, rows, seen = {}, [], set()
for f, c in (("ig.json", "ig"), ("tt.json", "tt")):
    for r in rd(f, []):                      # [시각(UTC), 본문, 주소, 조회, 좋아요, 댓글]
        view[key(r[2])] = int(r[3] or 0)


def add(c, when, t, s, u="", v=None):
    k = key(u) or (c, when[:16], t[:20])
    if k in seen or when[:10] < S:
        return
    seen.add(k); rows.append([c, when, t, s, (u or "").split("?")[0], view.get(key(u), v)])


mc = rd("metricool.json", [])
for x in mc:
    if x.get("draft"):
        continue
    w = x["publicationDate"]["dateTime"].replace("T", " ")[:16]
    t = (x.get("youtubeData") or {}).get("title") or head(x["text"])
    for p in x["providers"]:
        add(N.get(p["network"], p["network"]), w, head(t), {"PUBLISHED": 1, "PENDING": 0}.get(p["status"], 2), p.get("publicUrl") or "")
for i, x in rd("ledger.json", {}).items():
    r = x.get("res")
    if x["status"] == "게시" and r:
        for n, v in r.items():
            add(K[n], x["at"], head(x.get("head")), 1 if v.startswith("게시") else 2)
    elif x["status"] == "게시":
        add("th", x["at"], head(x.get("head")), 1)
    elif x["status"] == "시간 지남":
        add("th", x["due"], head(x.get("head")) or x.get("src", ""), 3)
for r in rd("extra.json", []):
    add(r[0], r[1], head(r[2]), r[3], r[4] if len(r) > 4 else "", r[5] if len(r) > 5 else None)
for f, c in (("ig.json", "ig"), ("tt.json", "tt")):   # 손으로 올려 예약 목록에 없는 것
    for r in rd(f, []):
        w = (datetime.strptime(r[0], "%Y%m%d%H%M%S") + timedelta(hours=9)).strftime("%Y-%m-%d %H:%M")
        near = any(q[0] == c and q[3] == 1 and abs((datetime.fromisoformat(q[1]) - datetime.fromisoformat(w)).total_seconds()) < 900 for q in rows)
        if not near:
            add(c, w, head(r[1]), 1, r[2])
out = {}
for c, w, t, s, u, v in sorted(rows, key=lambda r: r[1]):
    out.setdefault(w[:10], {"d": w[:10], "p": []})["p"].append([c, w[11:16], t, s, u, v])
for c, m in rd("news.json", {}).items():        # {"dm": {날짜: 기사 수}, "et": {...}} 신문 두 곳은 수만 적는다
    for d, k in m.items():
        if d >= S:
            out.setdefault(d, {"d": d, "p": []}).setdefault("n", {})[c] = k
json.dump(out, open(os.path.join(D, "days.json"), "w", encoding="utf-8"), ensure_ascii=False)
mon = {}                                       # 타워 db 에는 달마다 문서 하나: media/2026-12 {l:[날짜 문서...]}
for d in sorted(out):
    mon.setdefault(d[:7], {"l": []})["l"].append(out[d])
for m, x in mon.items():
    json.dump(x, open(os.path.join(D, m + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
import collections
print(len(out), "일", dict(collections.Counter((r[0], r[3]) for r in rows)))
