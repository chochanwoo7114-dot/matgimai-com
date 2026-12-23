#!/usr/bin/env python3
"""관제 — 저장소의 자동 작업이 멈추거나 실패했는지 매시간 보고, 고칠 수 있으면 바로 다시 돌림.

- 마지막 실행이 실패면: 로그에서 이유를 찾아 분류 → 일시 오류면 한 번 다시 실행, 열쇠·결제·로그인 문제면 '대표 확인'으로 남김.
- 예정보다 오래 안 돌았으면: 직접 실행(workflow_dispatch)이 되는 작업은 바로 실행.
- 결과: ops/control/status.json (비밀 값은 적지 않음)
"""
import json, os, re, sys, urllib.request, urllib.error, io, zipfile
from datetime import datetime, timedelta, timezone
REPO = os.environ["GITHUB_REPOSITORY"]; TOK = os.environ["GITHUB_TOKEN"]; API = f"https://api.github.com/repos/{REPO}"
KST = timezone(timedelta(hours=9)); NOW = datetime.now(timezone.utc); SELF = "관제"
WHY = [  # (로그에서 찾을 말, 이유, 누가, 할 일)
 (r"Cannot parse access token|OAuthException|Invalid OAuth|access token.*expired|401 ", "SNS 열쇠가 만료됐거나 잘못됨", "대표", "열쇠 새로 받기"),
 (r"account limit|quota|rate limit|429", "무료 한도를 다 씀", "클로드", "한도 풀릴 때까지 직접 게시 경로로 돌림"),
 (r"ETIMEDOUT|ECONNRESET|timed? ?out|TimeoutError|Temporary failure|502|503|504|net::ERR", "접속이 잠깐 끊김", "자동", "다시 실행"),
 (r"No space left", "저장 공간 부족", "클로드", "임시 파일 정리"),
 (r"non-fast-forward|failed to push|rejected", "다른 작업과 동시에 저장함", "자동", "다시 실행"),
 (r"SyntaxError|ReferenceError|TypeError|Traceback", "프로그램 오류", "클로드", "코드 수정"),
 (r"✗|불합격|FAIL|실패", "검사 항목 미통과", "클로드", "걸린 항목 수정")]


class NoRedir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): return None


OP = urllib.request.build_opener(NoRedir)


def api(path, method="GET", body=None, raw=False):
    r = urllib.request.Request(path if path.startswith("http") else API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                               headers={"Authorization": f"Bearer {TOK}", "Accept": "application/vnd.github+json"})
    try:
        with (OP.open(r, timeout=60)) as f:
            b = f.read()
    except urllib.error.HTTPError as e:   # 로그는 다른 주소로 넘겨 주는데, 열쇠를 떼고 받아야 함
        if e.code not in (301, 302, 307): raise
        with urllib.request.urlopen(e.headers["Location"], timeout=60) as f:
            b = f.read()
    return b if raw else (json.loads(b) if b else {})


def reason(run):
    try:
        jobs = api(f"/actions/runs/{run['id']}/jobs")["jobs"]; bad = [j for j in jobs if j["conclusion"] not in ("success", "skipped")]
        log = "\n".join(api(f"/actions/jobs/{j['id']}/logs", raw=True).decode("utf8", "ignore")[-60000:] for j in bad[:2])
        step = next((s["name"] for j in bad for s in j["steps"] if s["conclusion"] == "failure"), "")
    except Exception as e:
        return ("로그를 읽지 못함", "자동", "다시 실행", type(e).__name__)
    for pat, w, who, act in WHY:
        if re.search(pat, log):
            return (w, who, act, step)
    return ("원인 확인 필요", "클로드", "로그 읽고 고치기", step)


def gap_hours(yml):
    """cron 을 보고 이만큼 넘게 안 돌면 멈춘 것으로 봄."""
    c = re.findall(r"cron:\s*['\"]([^'\"]+)['\"]", yml)
    if not c:
        return None
    if any(x.split()[2] != "*" for x in c): return 24 * 33
    if any(x.split()[4] != "*" for x in c): return 24 * 8
    return 30


def main():
    out = []
    for w in api("/actions/workflows?per_page=100")["workflows"]:
        if not w["path"].startswith(".github/workflows/") or w["name"].startswith(SELF):
            continue
        it = dict(name=w["name"], file=w["path"].split("/")[-1])
        runs = [r for r in api(f"/actions/workflows/{w['id']}/runs?per_page=5")["workflow_runs"] if r["conclusion"] != "cancelled"]
        try:
            yml = api(f"https://raw.githubusercontent.com/{REPO}/main/{w['path']}", raw=True).decode()
        except Exception:
            yml = ""
        gap = gap_hours(yml); can = "workflow_dispatch" in yml
        r = runs[0] if runs else None
        if w["state"] != "active":
            it.update(state="꺼짐", why=w["state"], who="클로드", act="다시 켬")
            if w["state"] == "disabled_inactivity":
                try: api(f"/actions/workflows/{w['id']}/enable", "PUT"); it["did"] = "다시 켰음"
                except urllib.error.HTTPError as e: it["did"] = f"켜기 실패 {e.code}"
        elif not r:
            it.update(state="기록 없음")
        else:
            at = datetime.fromisoformat(r["created_at"].replace("Z", "+00:00")); it["last"] = at.astimezone(KST).strftime("%m/%d %H:%M")
            if r["status"] != "completed":
                late = NOW - at > timedelta(hours=3); it.update(state="멈춤 의심" if late else "가동 중")
            elif r["conclusion"] == "success":
                it.update(state="정상")
                if gap and NOW - at > timedelta(hours=gap):
                    it.update(state="멈춤", why=f"{gap}시간 넘게 돌지 않음", who="자동", act="직접 실행")
                    if can:
                        try: api(f"/actions/workflows/{w['id']}/dispatches", "POST", {"ref": "main"}); it["did"] = "직접 실행함"
                        except urllib.error.HTTPError as e: it["did"] = f"실행 실패 {e.code}"
            else:
                why, who, act, step = reason(r); it.update(state="실패", why=why, who=who, act=act, step=step)
                if who == "자동" and r.get("run_attempt", 1) < 2:   # 다시 실행은 한 번만
                    try: api(f"/actions/runs/{r['id']}/rerun-failed-jobs", "POST"); it["did"] = "다시 실행함"
                    except urllib.error.HTTPError as e: it["did"] = f"다시 실행 실패 {e.code}"
        out.append(it)
        print(it["name"], "|", it.get("state"), "|", it.get("why", ""), "|", it.get("did", ""))
    old = {}
    try: old = json.load(open("ops/control/status.json", encoding="utf-8"))
    except Exception: pass
    os.makedirs("ops/control", exist_ok=True)
    new = dict(at=NOW.astimezone(KST).strftime("%Y-%m-%d %H:%M"), repo=REPO, items=out)
    log = old.get("log", [])
    was = {i["file"]: i.get("state") for i in old.get("items", [])}
    for i in out:
        if i.get("did") or (i["file"] in was and was[i["file"]] != i.get("state") and "가동 중" not in (was[i["file"]], i.get("state"))):
            log.insert(0, dict(at=new["at"], name=i["name"], state=i.get("state"), why=i.get("why", ""), did=i.get("did", "")))
    new["log"] = log[:60]
    json.dump(new, open("ops/control/status.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
