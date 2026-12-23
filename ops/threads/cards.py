"""인스타그램용 카드 이미지 만들기 — queue.json 글마다 1080x1350 PNG 1장.

결과: 저장소 /cards/<날짜>-<am|pm>.png → https://matgimai.com/cards/... 로 공개(인스타그램 API는 공개 주소의 이미지만 받음).
"""
import json, os, re
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "cards")
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
KR = 1  # ttc 안의 한국어 글꼴 번호
CREAM, GREEN, TERRA, MUSTARD, INK2 = "#F8F5EE", "#1E3F2C", "#C2553A", "#DFA43A", "#4A5A50"
W, H, PAD = 1080, 1350, 96


def font(path, size):
    return ImageFont.truetype(path, size, index=KR)


def wrap(draw, text, f, width):
    """띄어쓰기 단위로 줄바꿈(한국어 단어가 중간에서 끊기지 않게)."""
    lines, cur = [], ""
    for word in text.split(" "):
        test = (cur + " " + word).strip()
        if draw.textlength(test, font=f) > width and cur:
            lines.append(cur)
            cur = word
        else:
            cur = test
    if cur:
        lines.append(cur)
    return lines


def split(text):
    body = [l for l in text.split("\n") if l.strip()]
    body = [re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F]", "", l).strip() for l in body]  # 글꼴에 없는 그림 글자 제거
    body = [l for l in body if l and not l.startswith("더 자세한 기사는") and "http" not in l and not l.startswith(("(광고", "※", "팔로우하시면"))]
    tag = next((l for l in body if l.startswith("#")), "")
    body = [l for l in body if not l.startswith("#")]
    return body[0], body[1:3], tag


def card(item, path):
    head, rest, tag = split(item["text"])
    im = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 14], fill=GREEN)
    d.text((PAD, 96), "조찬우의 직설", font=font(FONT_B, 40), fill=TERRA)
    d.rectangle([PAD, 160, PAD + 72, 166], fill=MUSTARD)
    fh, fr = font(FONT_B, 80), font(FONT_R, 42)
    hl = wrap(d, head, fh, W - 2 * PAD)[:5]
    rl = [l for para in rest for l in wrap(d, para, fr, W - 2 * PAD)[:3] + [None]]
    block = len(hl) * 112 + 56 + sum(64 if l else 22 for l in rl)
    y = max(230, 200 + (H - 300 - 200 - block) // 2)
    for line in hl:
        d.text((PAD, y), line, font=fh, fill=GREEN)
        y += 112
    y += 56
    for line in rl:
        if line is None:
            y += 22
            continue
        if y > H - 320:
            break
        d.text((PAD, y), line, font=fr, fill=INK2)
        y += 64
    if tag:
        d.text((PAD, H - 230), tag, font=font(FONT_B, 40), fill=TERRA)
    d.line([PAD, H - 160, W - PAD, H - 160], fill=GREEN, width=2)
    d.text((PAD, H - 130), "40년 기자 조찬우 · 프로필 링크에서 더 보기", font=font(FONT_R, 32), fill=INK2)
    d.text((PAD, H - 82), "thedailymoney.com", font=font(FONT_B, 32), fill=GREEN)
    im.save(path)


def main():
    os.makedirs(OUT, exist_ok=True)
    queue = json.load(open(os.path.join(HERE, "queue.json"), encoding="utf-8"))
    for q in queue:
        if not q.get("slot"):
            continue
        p = os.path.join(OUT, f"{q['date']}-{q['slot']}.png")
        card(q, p)
        print("만듦", os.path.relpath(p, os.path.join(HERE, "..", "..")))


if __name__ == "__main__":
    main()
