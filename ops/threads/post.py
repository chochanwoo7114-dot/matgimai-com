"""여러 채널 예약 게시 — GitHub Actions에서 하루 2번(오전·저녁 8시 KST) 실행.

- queue.json 에서 오늘 날짜·시간대(am/pm)에 맞는 글 1개를 찾아 채널마다 올림.
- 채널: 스레드(THREADS_TOKEN), 텔레그램(TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT),
  페이스북 페이지(FB_PAGE_ID + FB_PAGE_TOKEN). 열쇠가 없는 채널은 건너뜀.
- 열쇠는 GitHub 비밀 보관함에서만 읽음(파일에 적지 않음). 한 채널이 실패해도 나머지는 올림.
"""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

KST = timezone(timedelta(hours=9))
DRY = os.environ.get("DRY_RUN") == "1"


def env(name):
    return os.environ.get(name, "").strip()


def post(url, params):
    data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url, data=data, method="POST")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def get(url, params):
    with urllib.request.urlopen(f"{url}?{urllib.parse.urlencode(params)}", timeout=30) as r:
        return json.load(r)


def why(e):
    try:
        body = json.loads(e.read().decode() or "{}")
    except Exception:
        return f"{e.code}"
    err = body.get("error") if isinstance(body.get("error"), dict) else {}
    return f"{e.code} {err.get('type', '')} {err.get('code', '')} {body.get('description', '')}".strip()


def with_utm(text, source):
    def add(m):
        u = m.group(0)
        return u + ("&" if "?" in u else "?") + f"utm_source={source}&utm_medium=social"
    return re.sub(r"https?://(?!thedailymoney)[^\s]+", add, text)


# ---- 채널별 ----
def threads(text):
    tok = env("THREADS_TOKEN")
    if not tok:
        return "열쇠 없음 — 건너뜀"
    api = "https://graph.threads.net/v1.0"
    if DRY:
        return "연결 확인: " + str(get(f"{api}/me", {"fields": "username", "access_token": tok}).get("username"))
    made = post(f"{api}/me/threads", {"media_type": "TEXT", "text": with_utm(text, "threads"), "access_token": tok})
    time.sleep(15)
    return "게시 " + str(post(f"{api}/me/threads_publish", {"creation_id": made["id"], "access_token": tok}).get("id"))


def telegram(text):
    raw, chat = env("TELEGRAM_BOT_TOKEN"), env("TELEGRAM_CHAT")
    m = re.search(r"\d{6,}:[A-Za-z0-9_-]{30,}", raw)  # 붙여넣기 때 섞인 글자·줄바꿈 제거
    tok = m.group(0) if m else ""
    if raw and not tok:
        raise ValueError("텔레그램 열쇠 형식이 맞지 않음")
    if not (tok and chat):
        return "열쇠 없음 — 건너뜀"
    api = f"https://api.telegram.org/bot{tok}"
    if DRY:
        c = get(f"{api}/getChat", {"chat_id": chat}).get("result", {})
        return "연결 확인: " + str(c.get("title") or c.get("username"))
    r = post(f"{api}/sendMessage", {"chat_id": chat, "text": with_utm(text, "telegram")})
    return "게시 " + str(r.get("result", {}).get("message_id"))


def facebook(text):
    """FB_USER_TOKEN(사용자 장기 열쇠)으로 페이지 열쇠를 그때그때 받아 게시. FB_PAGE_TOKEN이 있으면 그것을 씀."""
    api = "https://graph.facebook.com/v25.0"
    page, tok = env("FB_PAGE_ID"), env("FB_PAGE_TOKEN")
    user = env("FB_USER_TOKEN")
    m = re.search(r"EAA[A-Za-z0-9]{50,}", user)
    user = m.group(0) if m else ""
    if env("FB_USER_TOKEN") and not user:
        raise ValueError("페이스북 열쇠 형식이 맞지 않음")
    if not tok and user:
        pages = get(f"{api}/me/accounts", {"fields": "id,name,access_token", "access_token": user}).get("data", [])
        want = env("FB_PAGE_NAME") or "조찬우의 직설"
        hit = [p for p in pages if (page and p.get("id") == page) or p.get("name") == want]
        if not hit:
            raise ValueError("페이지를 찾지 못함: " + ", ".join(p.get("name", "") for p in pages))
        page, tok = hit[0]["id"], hit[0]["access_token"]
    if not (page and tok):
        return "열쇠 없음 — 건너뜀"
    if DRY:
        return "연결 확인: " + str(get(f"{api}/{page}", {"fields": "name", "access_token": tok}).get("name"))
    body = with_utm(text, "facebook") + "\n팔로우하시면 「조찬우의 직설」을 매일 받아 보실 수 있습니다"
    return "게시 " + str(post(f"{api}/{page}/feed", {"message": body, "access_token": tok}).get("id"))


def _fb_page():
    """FB_USER_TOKEN → (페이지 id, 페이지 열쇠, 연결된 인스타그램 id)."""
    api = "https://graph.facebook.com/v25.0"
    m = re.search(r"EAA[A-Za-z0-9]{50,}", env("FB_USER_TOKEN"))
    if not m:
        return None
    pages = get(f"{api}/me/accounts", {"fields": "id,name,access_token,instagram_business_account", "access_token": m.group(0)}).get("data", [])
    want = env("FB_PAGE_NAME") or "조찬우의 직설"
    hit = [p for p in pages if p.get("name") == want]
    if not hit:
        return None
    p = hit[0]
    return p["id"], p["access_token"], (p.get("instagram_business_account") or {}).get("id")


def instagram(text, card=""):
    """인스타그램(프로페셔널 계정, 페이스북 페이지에 연결) — 카드 이미지 + 캡션."""
    info = _fb_page()
    if not info:
        return "열쇠 없음 — 건너뜀"
    _, tok, ig = info
    if not ig:
        raise ValueError("페이지에 연결된 인스타그램 계정이 없음")
    api = "https://graph.facebook.com/v25.0"
    if DRY:
        return "연결 확인: " + str(get(f"{api}/{ig}", {"fields": "username", "access_token": tok}).get("username"))
    if not card:
        return "카드 이미지 없음 — 건너뜀"
    cap = with_utm(text, "instagram").replace("https://", "")  # 캡션 링크는 눌리지 않으므로 주소만 표시
    made = post(f"{api}/{ig}/media", {"image_url": card, "caption": cap, "access_token": tok})
    for _ in range(12):  # 이미지 처리 대기(최대 약 1분)
        time.sleep(5)
        if get(f"{api}/{made['id']}", {"fields": "status_code", "access_token": tok}).get("status_code") == "FINISHED":
            break
    return "게시 " + str(post(f"{api}/{ig}/media_publish", {"creation_id": made["id"], "access_token": tok}).get("id"))


CHANNELS = [("스레드", threads), ("텔레그램", telegram), ("페이스북", facebook), ("인스타그램", instagram)]
CARD_BASE = "https://matgimai.com/cards/"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    queue = json.load(open(os.path.join(here, "queue.json"), encoding="utf-8"))
    now = datetime.now(KST)
    slot = env("SLOT") or ("am" if now.hour < 14 else "pm")
    day = env("DAY") or now.strftime("%Y-%m-%d")
    items = [q for q in queue if q["date"] == day and q["slot"] == slot]
    if not items:
        print(f"{day} {slot}: 올릴 글 없음")
        if not DRY:
            return 0
        text = queue[0]["text"]
    else:
        text = items[0]["text"]
    if len(text) > 500:
        print("500자 초과 — 올리지 않음")
        return 1
    if DRY:
        print(f"[미리보기] {day} {slot}\n{text}\n")
    failed = 0
    card = f"{CARD_BASE}{day}-{slot}.png" if items else ""
    for name, fn in CHANNELS:
        try:
            print(f"{name}: {fn(text, card) if fn is instagram else fn(text)}")
        except urllib.error.HTTPError as e:
            failed += 1
            print(f"{name}: 실패 {why(e)}")
        except Exception as e:  # 네트워크 등
            failed += 1
            print(f"{name}: 실패 {type(e).__name__} {e if isinstance(e, ValueError) else ''}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
