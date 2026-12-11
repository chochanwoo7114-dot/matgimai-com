"""IndexNow 제출 — 12개 도메인 사이트맵의 주소를 네이버·빙(IndexNow 참여 검색엔진)에 알림.
키 파일은 각 사이트 루트에 공개되어 있어 비밀이 아님(프로토콜상 공개 키)."""
import json, re, sys, urllib.parse, urllib.request

KEY = "7dcf78d7eb5266591df597c4d34b95dd"
HOSTS = ["globalinvestpartner.com", "intelcore.kr", "policyfund.co.kr", "bojo24.co.kr", "baroapp.kr", "www.gipax.kr",
         "newsengineai.com", "bizauto.co.kr", "matgimai.com", "kidsmoneyai.com", "www.fingame.kr", "gipguard.kr"]
ENDPOINTS = ["https://searchadvisor.naver.com/indexnow", "https://api.indexnow.org/indexnow"]
UA = {"User-Agent": "GIP-IndexNow/1.0"}


def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode("utf-8", "replace")


def main():
    bad = 0
    for host in HOSTS:
        try:
            key_ok = fetch(f"https://{host}/{KEY}.txt").strip() == KEY
            urls = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", fetch(f"https://{host}/sitemap.xml"))
            urls = [u for u in urls if u.split("/")[2] == host][:10000]
        except Exception as e:
            print(f"{host}: 준비 실패 {type(e).__name__}"); bad += 1; continue
        if not key_ok:
            print(f"{host}: 키 파일 아직 안 보임 — 건너뜀"); bad += 1; continue
        body = json.dumps({"host": host, "key": KEY, "keyLocation": f"https://{host}/{KEY}.txt", "urlList": urls}).encode()
        for ep in ENDPOINTS:
            req = urllib.request.Request(ep, data=body, headers={**UA, "Content-Type": "application/json; charset=utf-8"})
            try:
                code = urllib.request.urlopen(req, timeout=30).status
            except urllib.error.HTTPError as e:
                code = e.code
            except Exception as e:
                code = type(e).__name__
            if code == 422 and "naver" in ep and len(urls) == 1:
                # 네이버는 주소 1개짜리 묶음 제출을 거절하는 경우가 있어 한 건 방식으로 다시 보냄
                q = urllib.parse.urlencode({"url": urls[0], "key": KEY, "keyLocation": f"https://{host}/{KEY}.txt"})
                try:
                    code = urllib.request.urlopen(urllib.request.Request(f"{ep}?{q}", headers=UA), timeout=30).status
                except urllib.error.HTTPError as e:
                    code = e.code
                except Exception as e:
                    code = type(e).__name__
            ok = code in (200, 202) or (code == 422 and "naver" in ep and len(urls) == 1)  # 첫 화면 1개만 있는 곳: 빙 제출이 IndexNow로 네이버에 공유됨
            bad += 0 if ok else 1
            print(f"{host}: {len(urls)}개 → {ep.split('/')[2]} {code}{'' if ok else ' (확인 필요)'}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
