"""스레드 예약 게시 — GitHub Actions에서 하루 2번(오전·저녁 8시 KST) 실행.

- queue.json 에서 오늘 날짜·시간대(am/pm)에 맞는 글 1개를 찾아 올림.
- 연결 열쇠는 GitHub 비밀 보관함의 THREADS_TOKEN 에서만 읽음(파일에 적지 않음).
- 무료: Threads API + GitHub Actions 무료 사용량.
"""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

API = "https://graph.threads.net/v1.0"
KST = timezone(timedelta(hours=9))


def call(path, params):
    data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(f"{API}/{path}", data=data, method="POST")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def pick(queue, now):
    slot = os.environ.get("SLOT") or ("am" if now.hour < 14 else "pm")
    day = os.environ.get("DAY") or now.strftime("%Y-%m-%d")
    return [q for q in queue if q["date"] == day and q["slot"] == slot], day, slot


def main():
    token = os.environ.get("THREADS_TOKEN", "").strip()
    here = os.path.dirname(os.path.abspath(__file__))
    queue = json.load(open(os.path.join(here, "queue.json"), encoding="utf-8"))
    items, day, slot = pick(queue, datetime.now(KST))
    if not items:
        print(f"{day} {slot}: 올릴 글 없음")
        return 0
    text = items[0]["text"]
    if len(text) > 500:
        print("500자 초과 — 올리지 않음")
        return 1
    if os.environ.get("DRY_RUN") == "1" and token:
        q = urllib.parse.urlencode({"fields": "username", "access_token": token})
        try:
            with urllib.request.urlopen(f"{API}/me?{q}", timeout=30) as r:
                print("연결 확인:", json.load(r).get("username"))
        except urllib.error.HTTPError as e:
            err = json.loads(e.read().decode() or "{}").get("error", {})
            print("연결 실패:", e.code, err.get("type"), err.get("code"), err.get("error_subcode"))
            return 1
    if os.environ.get("DRY_RUN") == "1" or not token:
        print(f"[미리보기] {day} {slot}\n{text}")
        return 0 if os.environ.get("DRY_RUN") == "1" else 1
    made = call("me/threads", {"media_type": "TEXT", "text": text, "access_token": token})
    time.sleep(15)
    done = call("me/threads_publish", {"creation_id": made["id"], "access_token": token})
    print(f"{day} {slot} 게시 완료: {done.get('id')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
