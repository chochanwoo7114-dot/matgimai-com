#!/usr/bin/env python3
"""GIP 디자인 시스템 검사기 (gip_unslop)
Hallmark(MIT)·Atris design(MIT)·unslop(MIT)의 공개 규칙을 참고해 GIP가 직접 작성한 정적 검사기.
외부 코드는 실행하지 않는다. 사용: python3 gip_unslop.py <html 파일...> [--json]
"""
import re, sys, json, colorsys

def hexhue(h):
    h = h.lstrip('#')
    if len(h) == 3: h = ''.join(c*2 for c in h)
    if len(h) != 6: return None
    r, g, b = (int(h[i:i+2], 16)/255 for i in (0, 2, 4))
    H, L, S = colorsys.rgb_to_hls(r, g, b)
    return H*360, S, L

def strip_root(css):
    # 토큰 블록(:root{...})은 순수 흑백 검사에서 제외
    return re.sub(r':root\s*\{[^}]*\}', '', css)

RULES = [
    # id, 등급, 설명, 고치는 법
    ("G01", "필수", "보라→파랑/핑크·청록 계열 그라디언트(AI 티 1순위)", "브랜드 기준색 하나로 단색 또는 같은 색 계열 그라디언트"),
    ("G02", "필수", "그라디언트 글자(background-clip:text)", "단색 글자 + 굵기·서체로 강조"),
    ("G03", "권장", "순수 #000/#fff 직접 사용(토큰 밖)", "브랜드 색으로 살짝 물든 검정·흰색 토큰"),
    ("G04", "권장", "대문자 변환(text-transform:uppercase)", "문장형 표기 그대로"),
    ("G05", "권장", "Inter·Roboto·Arial 기본 서체를 주 서체로", "Pretendard·Noto Serif KR 등 한글 고유 서체"),
    ("G06", "권장", "유리 효과(backdrop-filter) 남용", "불투명 면 + 1px 헤어라인 구분선"),
    ("G07", "필수", "튀는 이징(bounce·elastic, cubic-bezier y>1)", "cubic-bezier(.25,1,.5,1) 150~300ms"),
    ("G08", "권장", "transition: all", "transform·opacity만 전환"),
    ("G09", "필수", "움직임이 있는데 prefers-reduced-motion 대응 없음", "@media (prefers-reduced-motion: reduce) 블록 추가"),
    ("G10", "권장", "색이 들어간 큰 발광 그림자(glow)", "중립색의 부드러운 그림자 또는 헤어라인"),
    ("G11", "권장", "12px 미만 글자", "모바일 최소 14px, 보조문구 최소 12px"),
    ("G12", "참고", "본문 줄표(—) 사용 수", "쉼표·콜론·하이픈으로 교체 검토"),
    ("G13", "참고", "장식용 이모지 사용 수", "의미 있는 아이콘 또는 제거"),
    ("G14", "권장", "무한 반복 애니메이션(infinite)", "역할 없는 반복 움직임 제거"),
]
WEIGHT = {"필수": 8, "권장": 3, "참고": 0}

def scan(path):
    src = open(path, encoding='utf-8', errors='ignore').read()
    css = '\n'.join(re.findall(r'<style[^>]*>(.*?)</style>', src, re.S)) + '\n' + '\n'.join(re.findall(r'style="([^"]*)"', src))
    body_text = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', src, flags=re.S)
    body_text = re.sub(r'<[^>]+>', ' ', body_text)
    f = {}
    # G01
    n = 0
    for g in re.findall(r'(?:linear|radial|conic)-gradient\(((?:[^;{}()]|\([^()]*\))*)\)', css):
        hues = [hexhue(h) for h in re.findall(r'#[0-9a-fA-F]{3,6}\b', g)]
        hues = [x for x in hues if x and x[1] > .35 and .2 < x[2] < .8]
        hs = [x[0] for x in hues]
        purple = any(255 <= h <= 300 for h in hs); blue = any(195 <= h < 255 for h in hs)
        pink = any(300 < h <= 345 for h in hs); cyan = any(170 <= h < 195 for h in hs)
        spread = (max(hs) - min(hs)) if hs else 0
        # 같은 색 계열(색상 차 40° 이내) 그라디언트는 허용 — Hallmark 2b 기준
        if ((purple and (blue or pink)) or (cyan and purple)) and spread > 40: n += 1
    f["G01"] = n
    f["G02"] = len(re.findall(r'background-clip\s*:\s*text', css))
    f["G03"] = len(re.findall(r'(?<![\w-])#(?:000|000000|fff|ffffff)\b', strip_root(css), re.I))
    f["G04"] = len(re.findall(r'text-transform\s*:\s*uppercase', css))
    fams = re.findall(r'font-family\s*:\s*([^;}"]+)', css)
    f["G05"] = sum(1 for x in fams if re.match(r"\s*['\"]?(Inter|Roboto|Arial)\b", x))
    f["G06"] = len(re.findall(r'backdrop-filter\s*:', css))
    bez = re.findall(r'cubic-bezier\(([^)]*)\)', css)
    f["G07"] = sum(1 for b in bez if len(b.split(',')) == 4 and (float(b.split(',')[1]) > 1 or float(b.split(',')[3]) > 1 or float(b.split(',')[1]) < 0)) + len(re.findall(r'\b(bounce|elastic)\b', css))
    f["G08"] = len(re.findall(r'transition\s*:\s*all\b', css))
    moving = bool(re.search(r'@keyframes|animation\s*:', css))
    f["G09"] = 1 if moving and 'prefers-reduced-motion' not in src else 0
    glow = 0
    for sh in re.findall(r'box-shadow\s*:\s*([^;}]+)', css):
        for m in re.finditer(r'(\d+)px\s+rgba?\((\d+),\s*(\d+),\s*(\d+)', sh):
            blur = int(m.group(1)); r, g, b = (int(m.group(i))/255 for i in (2, 3, 4))
            H, L, S = colorsys.rgb_to_hls(r, g, b)
            if blur >= 20 and S > .5 and .25 < L < .8: glow += 1
    f["G10"] = glow
    f["G11"] = len([s for s in re.findall(r'font-size\s*:\s*(\d+(?:\.\d+)?)px', css) if float(s) < 12])
    f["G12"] = body_text.count('—')
    f["G13"] = len(re.findall('[\U0001F300-\U0001FAFF☀-➿]', body_text))
    f["G14"] = len(re.findall(r'\binfinite\b', css))
    penalty = sum(WEIGHT[lv] * min(f[i], 5) / 5 * (1 if lv == '필수' else 1) for i, lv, _, _ in RULES)
    score = max(0, round(100 - penalty * 2.2))
    return f, score

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    out = {}
    for p in args:
        f, s = scan(p)
        out[p] = {"score": s, "findings": f}
    if '--json' in sys.argv:
        print(json.dumps(out, ensure_ascii=False, indent=1))
    else:
        for p, v in out.items():
            print(f"{v['score']:>3}  {p}  " + ' '.join(f"{k}={n}" for k, n in v['findings'].items() if n))
