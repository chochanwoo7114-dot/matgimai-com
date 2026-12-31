"""여러 채널 예약 게시 — GitHub Actions 가 낮 동안 30분마다 실행. 때가 된 글을 한 번에 1개만 올림.

- queue.json 에서 예정 시각이 된 글을 골라 채널마다 올리고 ledger.json(송출 장부)에 결과를 남김.
- 장부에 있는 글은 다시 올리지 않음. 예정보다 5시간 넘게 늦은 글은 올리지 않고 '시간 지남'으로 남김.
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


def post_files(url, params, urls):
    """그림을 여기서 먼저 받아 파일로 보냄. params 의 attach://p0, p1 … 이 urls 순서와 짝."""
    b = "gip" + os.urandom(12).hex()
    out = []
    for k, v in params.items():
        out.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    for i, u in enumerate(urls):
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 gip-sns"}), timeout=60) as r:
            d = r.read()
        out.append(f'--{b}\r\nContent-Disposition: form-data; name="p{i}"; filename="p{i}.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'.encode() + d + b"\r\n")
    req = urllib.request.Request(url, data=b"".join(out) + f"--{b}--\r\n".encode(), headers={"Content-Type": f"multipart/form-data; boundary={b}"}, method="POST")
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)


def why(e):
    try:
        body = json.loads(e.read().decode() or "{}")
    except Exception:
        return f"{e.code}"
    err = body.get("error") if isinstance(body.get("error"), dict) else {}
    return f"{e.code} {err.get('type', '')} {err.get('code', '')} {body.get('description', '')}".strip()


def with_utm(text, source):
    """주소에 유입 표시를 붙임. #위치는 주소 맨 뒤에 그대로 둠(붙이는 자리를 잘못 잡으면 그 화면으로 안 감)."""
    def add(m):
        u = m.group(0)
        if "utm_source=" in u:
            return u
        base, _, frag = u.partition("#")
        base += ("&" if "?" in base else "?") + f"utm_source={source}&utm_medium=social"
        return base + ("#" + frag if frag else "")
    return re.sub(r"https?://(?!(?:www\.)?thedailymoney)[^\s]+", add, text)


def fit(text, n):
    """글자 수 한도에 맞춤 — 해시태그 줄부터 빼고, 그래도 길면 올리지 않음."""
    if len(text) <= n:
        return text
    t = "\n".join(l for l in text.split("\n") if not l.strip().startswith("#"))
    if len(t) > n:
        raise ValueError(f"{n}자 초과")
    return t


NEWS = "더 자세한 기사는 thedailymoney.com에서 확인"
GIPAX = "https://www.gipax.kr/"


def tail(text, source, n=10000):
    """모든 글 끝 두 줄: 데일리머니 기사 확인 → 지팍스 오르빗으로 이동. 글자 수가 넘치면 짧은 꼴로 바꾸고 본문은 자르지 않음."""
    t = text.rstrip()
    if "thedailymoney" not in t:
        t += "\n" + NEWS
    m = re.search(r"https?://(?:www\.)?gipax\.kr[^\s]*", t)
    link = m.group(0) if m else GIPAX
    for line in ([] if "지팍스 오르빗으로 이동" in t else [f"더 자세한 내용은 지팍스 오르빗으로 이동 ▶ {GIPAX}" if not m else "더 자세한 내용은 위 주소에서 지팍스 오르빗으로 이동", "지팍스 오르빗으로 이동 ▶ www.gipax.kr"]):
        for full in (with_utm(t + "\n" + line, source), t + "\n" + line):
            if len(full) <= n:
                return full, with_utm(link, source)
    return fit(with_utm(t, source), n), with_utm(link, source)


def is_video(media):
    return bool(media) and media[0].split("?")[0].lower().endswith((".mp4", ".mov"))


def wait_ready(url, params, field, good=("FINISHED",), n=36):
    for _ in range(n):  # 영상 처리 대기(최대 약 6분)
        time.sleep(10)
        st = get(url, params).get(field)
        if st in good:
            return
        if st in ("ERROR", "EXPIRED"):
            raise ValueError(f"영상 처리 {st}")
    raise ValueError("영상 처리가 끝나지 않음")


# ---- 채널별 ----
def threads(text, media=()):
    tok = env("THREADS_TOKEN")
    if not tok:
        return "열쇠 없음 — 건너뜀"
    api = "https://graph.threads.net/v1.0"
    if DRY:
        return "연결 확인: " + str(get(f"{api}/me", {"fields": "username", "access_token": tok}).get("username"))
    body, _ = tail(text, "threads", 500)
    if is_video(media):
        made = post(f"{api}/me/threads", {"media_type": "VIDEO", "video_url": media[0], "text": body, "access_token": tok})
        wait_ready(f"{api}/{made['id']}", {"fields": "status", "access_token": tok}, "status")
        return "게시 " + str(post(f"{api}/me/threads_publish", {"creation_id": made["id"], "access_token": tok}).get("id"))
    if len(media) > 1:
        kids = [post(f"{api}/me/threads", {"media_type": "IMAGE", "image_url": u, "is_carousel_item": "true", "access_token": tok})["id"] for u in media[:10]]
        time.sleep(15)
        made = post(f"{api}/me/threads", {"media_type": "CAROUSEL", "children": ",".join(kids), "text": body, "access_token": tok})
    elif media:
        made = post(f"{api}/me/threads", {"media_type": "IMAGE", "image_url": media[0], "text": body, "access_token": tok})
    else:
        made = post(f"{api}/me/threads", {"media_type": "TEXT", "text": body, "access_token": tok})
    time.sleep(15)
    return "게시 " + str(post(f"{api}/me/threads_publish", {"creation_id": made["id"], "access_token": tok}).get("id"))


def telegram(text, media=()):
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
    body, link = tail(text, "telegram", 1024 if is_video(media) else 4096)
    kb = json.dumps({"inline_keyboard": [[{"text": "데일리머니 기사 확인", "url": "https://www.thedailymoney.com"}],
                                         [{"text": "더 자세한 내용은 지팍스 오르빗으로 이동 ▶", "url": link}]]}, ensure_ascii=False)
    if is_video(media):
        r = post(f"{api}/sendVideo", {"chat_id": chat, "video": media[0], "caption": body, "supports_streaming": "true", "reply_markup": kb})
    elif len(media) > 1:                                 # 캐러셀: 사진 묶음(묶음에는 단추를 달 수 없어 주소는 글에 있음)
        body, _ = tail(text, "telegram", 1024)
        g = [{"type": "photo", "media": u, **({"caption": body} if i == 0 else {})} for i, u in enumerate(media[:10])]
        try:
            r = post(f"{api}/sendMediaGroup", {"chat_id": chat, "media": json.dumps(g, ensure_ascii=False)})
        except urllib.error.HTTPError as e:              # 텔레그램이 주소로 그림을 못 읽으면 묶음 전체가 안 올라간 것. 우리가 받아 파일로 보냄(기다렸다 다시 해도 12-31 에 또 실패해서 바꿈)
            w = why(e)
            if "WEBPAGE_" not in w:
                raise ValueError(w)
            f = [{**x, "media": f"attach://p{i}"} for i, x in enumerate(g)]
            try:
                r = post_files(f"{api}/sendMediaGroup", {"chat_id": chat, "media": json.dumps(f, ensure_ascii=False)}, media[:10])
            except urllib.error.HTTPError as e2:
                raise ValueError("파일로 보내기 " + why(e2))
        return "게시 " + str((r.get("result") or [{}])[0].get("message_id"))
    else:
        r = post(f"{api}/sendMessage", {"chat_id": chat, "text": body, "reply_markup": kb})
    return "게시 " + str(r.get("result", {}).get("message_id"))


def facebook(text, media=()):
    """FB_USER_TOKEN(사용자 장기 열쇠)으로 페이지 열쇠를 그때그때 받아 게시. FB_PAGE_TOKEN이 있으면 그것을 씀."""
    api = "https://graph.facebook.com/v25.0"
    page, tok = env("FB_PAGE_ID"), env("FB_PAGE_TOKEN")
    user = env("FB_USER_TOKEN")
    m = re.search(r"EAA[A-Za-z0-9]{50,}", user)
    user = m.group(0) if m else ""
    if env("FB_USER_TOKEN") and not user:
        raise ValueError("페이스북 열쇠 형식이 맞지 않음")
    if not tok and user:
        info = _fb_page()
        if not info:
            raise ValueError("페이지를 찾지 못함")
        page, tok = info[0], info[1]
    if not (page and tok):
        return "열쇠 없음 — 건너뜀"
    if DRY:
        return "연결 확인: " + str(get(f"{api}/{page}", {"fields": "name", "access_token": tok}).get("name"))
    body, _ = tail(text, "facebook")
    if "팔로우하시면" not in body:
        body += "\n팔로우하시면 「조찬우의 직설」을 매일 받아 보실 수 있습니다"
    if is_video(media):
        return "게시 " + str(post(f"{api}/{page}/videos", {"file_url": media[0], "description": body, "access_token": tok}).get("id"))
    if len(media) > 1:                                   # 캐러셀: 사진을 먼저 숨겨 올리고 한 글에 묶음. 사진이 안 되면 글만 올림
        try:
            ids = [post(f"{api}/{page}/photos", {"url": u, "published": "false", "access_token": tok})["id"] for u in media[:10]]
        except urllib.error.HTTPError as e:
            print("페이스북 사진 묶음 실패, 글만 올림", why(e))
        else:
            return "게시 " + str(post(f"{api}/{page}/feed", {"message": body, "access_token": tok, **{f"attached_media[{i}]": json.dumps({"media_fbid": x}) for i, x in enumerate(ids)}}).get("id")) + f" 사진 {len(ids)}장"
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
    if hit:
        p = hit[0]
    else:
        # 새 형식 페이지는 me/accounts 목록에 안 나올 수 있어 페이지 번호로 직접 조회
        pid = env("FB_PAGE_ID") or "1534701226384154"
        p = get(f"{api}/{pid}", {"fields": "id,name,access_token,instagram_business_account", "access_token": m.group(0)})
        if not p.get("access_token"):
            return None
    return p["id"], p["access_token"], (p.get("instagram_business_account") or {}).get("id")


def instagram(text, media=()):
    """인스타그램(프로페셔널 계정, 페이스북 페이지에 연결) — 카드 이미지 1장 또는 여러 장 + 캡션."""
    info = _fb_page()
    if not info:
        return "열쇠 없음 — 건너뜀"
    _, tok, ig = info
    if not ig:
        raise ValueError("페이지에 연결된 인스타그램 계정이 없음")
    api = "https://graph.facebook.com/v25.0"
    if DRY:
        return "연결 확인: " + str(get(f"{api}/{ig}", {"fields": "username", "access_token": tok}).get("username"))
    if not media:
        return "카드 이미지 없음 — 건너뜀"

    def ready(cid):
        for _ in range(12):  # 이미지 처리 대기(최대 약 1분)
            time.sleep(5)
            if get(f"{api}/{cid}", {"fields": "status_code", "access_token": tok}).get("status_code") == "FINISHED":
                return
    cap = tail(text, "instagram", 2100)[0].replace("https://", "")  # 캡션 링크는 눌리지 않으므로 주소만 표시
    if is_video(media):
        made = post(f"{api}/{ig}/media", {"media_type": "REELS", "video_url": media[0], "caption": cap, "share_to_feed": "true", "access_token": tok})
        wait_ready(f"{api}/{made['id']}", {"fields": "status_code", "access_token": tok}, "status_code")
        return "게시 " + str(post(f"{api}/{ig}/media_publish", {"creation_id": made["id"], "access_token": tok}).get("id"))
    if len(media) > 1:
        kids = [post(f"{api}/{ig}/media", {"image_url": u, "is_carousel_item": "true", "access_token": tok})["id"] for u in media[:10]]
        for k in kids:
            ready(k)
        made = post(f"{api}/{ig}/media", {"media_type": "CAROUSEL", "children": ",".join(kids), "caption": cap, "access_token": tok})
    else:
        made = post(f"{api}/{ig}/media", {"image_url": media[0], "caption": cap, "access_token": tok})
    ready(made["id"])
    return "게시 " + str(post(f"{api}/{ig}/media_publish", {"creation_id": made["id"], "access_token": tok}).get("id"))


CHANNELS = [("스레드", threads), ("텔레그램", telegram), ("페이스북", facebook), ("인스타그램", instagram)]
CARD_BASE = "https://matgimai.com/cards/"
SLOT_AT = {"am": "08:00", "pm": "20:00"}
LATE_H = 5        # 예정보다 이만큼 늦으면 올리지 않고 '시간 지남'으로 기록
WAIT_H = 5        # 이 시간 안에 올릴 글이 있으면 기다림
GAP_MIN = 50      # 글 사이 최소 간격
OPEN, CLOSE = 7, 22  # 이 시간대에만 올림(KST)
HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(HERE, "ledger.json")


def item_id(q):
    return q.get("id") or f"{q['date']}-{q['slot']}"


def due_at(q):
    return datetime.strptime(f"{q['date']} {q.get('at') or SLOT_AT[q['slot']]}", "%Y-%m-%d %H:%M").replace(tzinfo=KST)


def pick(queue, ledger, now):
    """지금 올릴 글 1개. 장부에 있는 글은 다시 올리지 않으므로 실행이 겹치거나 늦어도 두 번 나가지 않음."""
    late = [q for q in queue if item_id(q) not in ledger and due_at(q) + timedelta(hours=LATE_H) < now]
    ready = sorted((q for q in queue if item_id(q) not in ledger and due_at(q) <= now <= due_at(q) + timedelta(hours=LATE_H)), key=due_at)
    if not OPEN <= now.hour < CLOSE:
        return late, None, "쉬는 시간(밤)"
    last = max((v["at"] for v in ledger.values() if v.get("status") == "게시"), default="")
    if last and now - datetime.strptime(last, "%Y-%m-%d %H:%M").replace(tzinfo=KST) < timedelta(minutes=GAP_MIN):
        return late, None, "앞 글과 간격 부족"
    return late, (ready[0] if ready else None), "" if ready else "올릴 글 없음"


def wait_seconds(now=None):
    """다음 글까지 기다릴 초. GitHub 예약이 몇 시간씩 늦어 제때 못 올리던 것을, 켜진 김에 WAIT_H 안의 글까지 기다렸다 올려 막음. 없으면 0."""
    now = now or datetime.now(KST)
    queue = json.load(open(os.path.join(HERE, "queue.json"), encoding="utf-8"))
    ledger = json.load(open(LEDGER, encoding="utf-8"))
    last = max((v["at"] for v in ledger.values() if v.get("status") == "게시"), default="")
    free = datetime.strptime(last, "%Y-%m-%d %H:%M").replace(tzinfo=KST) + timedelta(minutes=GAP_MIN) if last else now
    t = [max(due_at(q), free) for q in queue if item_id(q) not in ledger and due_at(q) + timedelta(hours=LATE_H) > now]
    t = [x for x in t if x <= now + timedelta(hours=WAIT_H) and OPEN <= x.hour < CLOSE]
    return max(60, int((min(t) - now).total_seconds()) + 30) if t else 0


def main():
    if "--wait" in sys.argv:
        print(wait_seconds())
        return 0
    queue = json.load(open(os.path.join(HERE, "queue.json"), encoding="utf-8"))
    try:
        ledger = json.load(open(LEDGER, encoding="utf-8"))
    except FileNotFoundError:
        ledger = {}
    now = datetime.now(KST)
    if DRY:
        for name, fn in CHANNELS:
            try:
                print(f"{name}: {fn('연결 확인', [])}")
            except Exception as e:
                print(f"{name}: 실패 {why(e) if isinstance(e, urllib.error.HTTPError) else type(e).__name__}")
        return 0
    late, q, note = pick(queue, ledger, now)
    for x in late:
        ledger[item_id(x)] = {"at": now.strftime("%Y-%m-%d %H:%M"), "due": due_at(x).strftime("%Y-%m-%d %H:%M"), "src": x.get("src", "글 대기열"), "status": "시간 지남"}
    failed = 0
    if q:
        media = q.get("media")
        if media is None:
            media = [f"{CARD_BASE}{q['date']}-{q['slot']}.png"] if q.get("slot") else []
        res = {}
        print(f"[{item_id(q)}] {q['text'].splitlines()[0]}")
        for name, fn in CHANNELS:
            if q.get("only") and name not in q["only"]:   # 채널을 정해 둔 글은 그 채널에만
                continue
            try:
                try:
                    res[name] = fn(q["text"], media)
                except urllib.error.URLError as e:      # 접속이 잠깐 끊긴 것만 한 번 더(답을 기다리다 끊긴 것은 이미 올라갔을 수 있어 다시 안 함)
                    if isinstance(e, urllib.error.HTTPError) or "timed out" in str(e):
                        raise
                    time.sleep(15)
                    res[name] = fn(q["text"], media)
            except urllib.error.HTTPError as e:
                res[name] = "실패 " + why(e)
            except Exception as e:  # 네트워크 등
                res[name] = f"실패 {type(e).__name__} {e if isinstance(e, ValueError) else ''}".strip()
            print(f"{name}: {res[name]}")
        ok = any(v.startswith("게시") for v in res.values())
        # 채널마다 언제부터 막혔는지 _down 에 남김(지휘 점검이 읽음). 한 곳이라도 올라갔으면 작업은 성공으로 끝냄.
        down = ledger.setdefault("_down", {"status": ""})
        for name, v in res.items():
            if v.startswith("실패"):
                down.setdefault(name, {"since": now.strftime("%Y-%m-%d %H:%M"), "why": v})["last"] = now.strftime("%Y-%m-%d %H:%M")
            elif v.startswith("게시"):
                down.pop(name, None)
        failed = 0 if ok else 1
        # 한 곳이라도 올라갔으면 다시 올리지 않음(중복 방지). 모두 실패면 3번까지 다시 시도.
        tries = ledger.get("_try", {}).get(item_id(q), 0) + 1
        if ok or tries >= 3:
            ledger[item_id(q)] = {"at": now.strftime("%Y-%m-%d %H:%M"), "due": due_at(q).strftime("%Y-%m-%d %H:%M"), "src": q.get("src", "글 대기열"),
                                  "head": q["text"].splitlines()[0][:60], "status": "게시" if ok else "실패", "res": res}
            ledger.get("_try", {}).pop(item_id(q), None)
        else:
            ledger.setdefault("_try", {"status": ""})[item_id(q)] = tries
    else:
        print(note)
    json.dump(ledger, open(LEDGER, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
