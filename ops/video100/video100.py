#!/usr/bin/env python3
"""GIP 영상 100가지 검증 시스템 v2 (2026-12-26)

글자 검사 5가지(T1~T5)를 필수로 더했다. 100항목이 모두 통과해도 글자 검사에서 하나라도
막히면 서명을 내지 않는다. 까닭: v1에는 화질과 화면 글자 크기를 보는 항목이 없었다.
준비: apt-get install -y tesseract-ocr tesseract-ocr-kor / pip install opencv-python-headless numpy

모든 영상(쇼츠·롱폼·두들 머니·K-드라마·상품 쇼츠)은 이 검사를 통과해
'CLAUDE VIDEO100 OK' 서명을 받은 뒤에만 송출한다.

사용:
  python3 video100.py <영상.mp4> --meta <meta.json> [--out 결과폴더] [--ledger 장부.json] [--asr 모델폴더]

meta.json (필요한 것만 채움, 없는 항목은 '확인 불가' 또는 '해당 없음'):
{
  "format": "short" | "long",
  "series": "두들 머니",
  "title": "...", "description": "...", "tags": [...], "category": "EDUCATION", "madeForKids": false,
  "money_topic": true,                       # 돈·투자 주제면 '투자 권유 아님' 필수
  "thumbnails": ["thumb_9x16.jpg", "thumb_16x9.jpg"], "thumb_text": ["줄1","줄2"],
  "srt": "epNN.srt", "script": "낭독 대본 전체", "transcript": "(선택) 받아쓰기",
  "sources": [{"value":"1%포인트","source":"한국은행","date":"2026-11-26"}],
  "scene_kinds": ["hook","sub",...], "text_only_scenes": 0, "chapters": [],
  "music": {"used": false, "license": ""}, "real_person_photo": false,
  "next_teaser": true, "publish_at": "2026-12-24T19:37:00+09:00"
}
"""
import argparse, datetime, hashlib, json, os, re, subprocess, sys, unicodedata

VERSION = "video100 v2 (2026-12-26)"
FORBIDDEN = ["최초", "최고", "유일", "1위", "보장", "100%", "무조건", "벤치마킹", "마감 임박", "공식 파트너", "미끼", "대박 확정"]
ADVICE = ["매수하세요", "매도하세요", "사세요", "파세요", "목표가", "수익 보장", "원금 보장", "확실한 수익", "따라 사", "급등 확정", "지금 사야"]
END_LINE = "thedailymoney"

# ---------- 글자 검사 (text_check.py 와 같은 내용) ----------
TEXT_SRC = r'''#!/usr/bin/env python3
"""영상 글자 검사: 작은 글씨가 깨져 보일 영상을 올리기 전에 막는다. (2026-12-26)
python3 text_check.py 영상.mp4 [--out 결과.json] [--shots 폴더]
다섯 가지를 모두 통과해야 한다.
 T1 화질을 묶지 않음: 만든 프로그램이 적어 둔 값(crf, 최고 비트레이트)을 읽는다
 T2 가장 작은 글자 높이: 짧은 변의 3.6% 이상 (1080이면 39픽셀, 글꼴 크기로는 44쯤)
 T3 글자와 바탕의 밝기 차이 4.5 이상
 T4 유튜브 단추와 제목이 덮는 자리에 글자 없음(세로 영상만)
 T5 휴대폰 낮은 화질(짧은 변 360)로 다시 눌러도 글자가 읽힘: 원본에서 읽은 글자의 95% 이상
글자는 tesseract(무료)로 찾는다. 그림이 복잡하면 놓칠 수 있으니 --shots 그림을 사람이 함께 본다."""
import sys,os,re,json,subprocess as sp,tempfile,difflib,shutil
import cv2,numpy as np
def sh(*a):return sp.run(a,capture_output=True)
def enc(f):
    d=open(f,'rb').read();m=re.search(rb'x26[45].{0,60}options: ([\x20-\x7e]{50,3000})',d,re.S);s=m.group(1).decode() if m else ''
    return {k:float(v) for k,v in re.findall(r'(crf|vbv_maxrate|bitrate|qp)=([\d.]+)',s)}
def frames(f,dur,n,flt=None):
    o=[]
    for i in range(n):
        t=dur*(i+.62)/n;r=sh('ffmpeg','-v','error','-ss',f'{t:.2f}','-i',f,'-frames:v','1','-f','image2pipe','-c:v','png','-');im=cv2.imdecode(np.frombuffer(r.stdout,np.uint8),1) if r.stdout else None
        if im is not None:o.append((t,im))
    return o
nz=lambda s:re.sub(r'[^가-힣A-Za-z0-9]','',s)
def again(im,b):
    _,x,y,w,h=b;q=im[max(0,y-14):y+h+14,max(0,x-14):x+w+14];fd,z=tempfile.mkstemp('.png');os.close(fd);cv2.imwrite(z,q);u=nz(sh('tesseract',z,'-','-l','kor+eng','--psm','7').stdout.decode('utf8','ignore'));os.remove(z);m=nz(b[0]);return sum(x.size for x in difflib.SequenceMatcher(None,m,u).get_matching_blocks())/max(1,len(m))
def words(im):
    fd,p=tempfile.mkstemp('.png');os.close(fd);cv2.imwrite(p,im);r=sh('tesseract',p,'-','-l','kor+eng','--psm','11','tsv').stdout.decode('utf8','ignore');os.remove(p);o=[]
    for l in r.splitlines()[1:]:
        c=l.split('\t')
        if len(c)<12 or float(c[10])<55:continue
        w=c[11].strip()
        if len(re.findall(r'[가-힣A-Za-z0-9]',w))<2:continue
        o.append((w,*map(int,c[6:10])))
    return [b for b in o if again(im,b)>=.9]
lum=lambda c:float(np.dot(np.where(np.array(c)/255<=.03928,np.array(c)/255/12.92,((np.array(c)/255+.055)/1.055)**2.4),[.0722,.7152,.2126]))
def contrast(im,b):
    w,x,y,W,H=b;g=im[max(0,y):y+H,max(0,x):x+W].reshape(-1,3).astype(float)
    if len(g)<20:return 9
    L=np.array([lum(c) for c in g[::max(1,len(g)//1500)]]);a,c=np.percentile(L,4),np.percentile(L,96);return (c+.05)/(a+.05)
def ink(im,b):
    w,x,y,W,H=b;q=max(3,H//5);y0=max(0,y-q);g=cv2.cvtColor(im[y0:y+H+q,max(0,x-2):x+W+2],6);_,t=cv2.threshold(g,0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU)
    if t.mean()>127:t=255-t
    r=np.where(t.any(1))[0];return int(r[-1]-r[0]+1) if len(r) else H
def check(f,shots=None,n=None):
    j=json.loads(sh('ffprobe','-v','error','-show_entries','format=duration:stream=codec_type,width,height,bit_rate','-of','json',f).stdout);v=next(s for s in j['streams'] if s['codec_type']=='video');W,H=v['width'],v['height'];S=min(W,H);dur=float(j['format']['duration']);br=int(v.get('bit_rate') or 0)/1000;e=enc(f);n=n or min(24,max(8,int(dur/4)))
    R=[];add=lambda k,t,ok,d:R.append(dict(no=k,item=t,ok=bool(ok),detail=d))
    mx=e.get('vbv_maxrate',0);need=5000*(S/1080)**2;ab=e.get('bitrate',0)
    if 'crf' in e:add('T1','화질을 묶지 않음',e['crf']<=20 and (not mx or mx>=need),f"crf {e['crf']:g}(20 이하), 최고 {'제한 없음' if not mx else f'{mx:.0f}kbps(적어도 {need:.0f})'}, 실제 {br:.0f}kbps")
    else:add('T1','화질을 묶지 않음',max(ab,br)>=need,f'만든 값을 읽지 못해 실제 {br:.0f}kbps 로 봄(적어도 {need:.0f})')
    F=frames(f,dur,n);small=[];low=[];cov=[];src=[];need_h=S*.036
    def later(t,b):
        r=sh('ffmpeg','-v','error','-ss',f'{min(dur-.1,t+.7):.2f}','-i',f,'-frames:v','1','-f','image2pipe','-c:v','png','-').stdout;return contrast(cv2.imdecode(np.frombuffer(r,np.uint8),1),b) if r else 0  # 나타나는 중인 글자는 0.7초 뒤에 다시 봄
    for t,im in F:
        ws=words(im);src.append(ws)
        for b in ws:
            h=ink(im,b);ko=re.search('[가-힣]',b[0])
            if ko and h<need_h:small.append((h,b[0],round(t,1)))
            c=contrast(im,b)
            if c<4.5 and later(t,b)<4.5:low.append((round(float(c),1),b[0],round(t,1)))
            if H>W:
                _,x,y,w,hh=b
                if y+hh>H*.81 or (x+w>W*.885 and y>H*.46):cov.append((b[0],round(t,1)))
    small.sort();low.sort();add('T2','가장 작은 글자 크기',not small,f"{need_h:.0f}픽셀보다 작은 낱말 {len(small)}개"+(f": {', '.join(f'{w}({h})' for h,w,_ in small[:5])}" if small else ''))
    add('T3','글자와 바탕의 밝기 차이',not low,f"4.5보다 낮은 낱말 {len(low)}개"+(f": {low[:3]}" if low else ''))
    add('T4','유튜브 단추와 제목에 가리지 않음',not cov,'가로 영상은 해당 없음' if W>=H else f"가려질 낱말 {len(cov)}개"+(f": {', '.join(dict.fromkeys(w for w,_ in cov))}"[:90] if cov else ''))
    d=tempfile.mkdtemp();p=d+'/p.mp4';k=360/S;sh('ffmpeg','-v','error','-y','-i',f,'-an','-vf',f'scale={int(W*k)//2*2}:{int(H*k)//2*2}','-c:v','libx264','-preset','fast','-b:v','400k','-maxrate','600k','-bufsize','1200k',p);P=frames(p,dur,n);tot=hit=0;worst=(2,)
    for (t,im),(_,q),ws in zip(F,P,src):
        if not ws:continue
        g=cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC);c=[]
        for b in ws:
            k=again(g,b);m=len(nz(b[0]));tot+=m;hit+=k*m;c.append((k,b[0],round(t,1)))
        worst=min(worst,min(c)) if len(worst)==3 else min(c)
    shutil.rmtree(d);r=hit/tot if tot else 0;add('T5','휴대폰 낮은 화질에서도 읽힘',tot and r>=.95,f'글자 {tot}개 가운데 {r*100:.0f}%가 다시 읽힘'+(f', 가장 나쁜 낱말 {worst[1]}({worst[2]}초)' if len(worst)==3 else ''))
    if shots:
        os.makedirs(shots,exist_ok=True)
        for (t,im),(_,q) in zip(F,P):cv2.imwrite(f'{shots}/{t:06.1f}.jpg',np.hstack([cv2.resize(im,(W//2,H//2),interpolation=3),cv2.resize(q,(W//2,H//2),interpolation=2)]))
    return dict(file=os.path.basename(f),size=f'{W}x{H}',words=sum(map(len,src)),ok=all(x['ok'] for x in R) and sum(map(len,src))>0,checks=R)
if __name__=='__main__':
    a=sys.argv[1:];g=lambda k:a[a.index(k)+1] if k in a else None;r=check(a[0],g('--shots'));print(r['file'],r['size'],'찾은 낱말',r['words'],'→','통과' if r['ok'] else '올리지 않음')
    for c in r['checks']:print(' ','통과' if c['ok'] else '막음',c['no'],c['item'],'|',c['detail'])
    if g('--out'):json.dump(r,open(g('--out'),'w'),ensure_ascii=False,indent=1)
    sys.exit(0 if r['ok'] else 1)
'''
_T = {'__name__': 'text_check'}
exec(compile(TEXT_SRC, 'text_check', 'exec'), _T)

# ---------- 공통 도구 ----------
def run(cmd, timeout=600):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
    return p.returncode, p.stdout, p.stderr

def ffprobe(path):
    rc, out, _ = run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", path])
    return json.loads(out) if rc == 0 else {}

def ff_filter(path, vf=None, af=None, extra=None):
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", path]
    if vf: cmd += ["-vf", vf]
    if af: cmd += ["-af", af]
    if not vf: cmd += ["-vn"]
    if not af: cmd += ["-an"]
    cmd += (extra or []) + ["-f", "null", "-"]
    return run(cmd)[2]

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def norm(s):
    s = unicodedata.normalize("NFKC", s or "")
    return re.sub(r"[^0-9A-Za-z가-힣]", "", s).lower()

def similarity(a, b):
    a, b = norm(a), norm(b)
    if not a or not b: return 0.0
    # 글자 단위 LCS 비율 (긴 대본은 앞 3000자)
    a, b = a[:3000], b[:3000]
    prev = [0] * (len(b) + 1)
    for ca in a:
        cur = [0]
        for j, cb in enumerate(b):
            cur.append(prev[j] + 1 if ca == cb else max(prev[j + 1], cur[-1]))
        prev = cur
    return prev[-1] / max(len(a), len(b))

def parse_srt(path):
    items = []
    txt = open(path, encoding="utf-8-sig").read().strip()
    for blk in re.split(r"\n\s*\n", txt):
        lines = blk.strip().splitlines()
        if len(lines) < 2: continue
        m = re.search(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)", lines[1] if "-->" in lines[1] else lines[0])
        if not m: return None
        g = list(map(int, m.groups()))
        s = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        e = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        body = lines[2:] if "-->" in lines[1] else lines[1:]
        items.append({"s": s, "e": e, "lines": [l for l in body if l.strip()]})
    return items

# ---------- 측정 ----------
class Probe:
    def __init__(self, video, meta, ledger, asr):
        self.video, self.meta, self.ledger_path, self.asr = video, meta, ledger, asr
        self.base = os.path.dirname(os.path.abspath(video))
        self.info = ffprobe(video)
        st = self.info.get("streams", [])
        self.v = next((s for s in st if s.get("codec_type") == "video"), {})
        self.a = next((s for s in st if s.get("codec_type") == "audio"), {})
        self.fmt = self.info.get("format", {})
        self.dur = float(self.fmt.get("duration", 0) or 0)
        self.short = meta.get("format", "short") == "short"
        self._measure()

    def path(self, p):
        if not p: return None
        return p if os.path.isabs(p) else os.path.join(self.base, p)

    def _measure(self):
        v = self.video
        e = ff_filter(v, af="ebur128=peak=true")
        m = re.findall(r"I:\s*(-?[\d.]+) LUFS", e); self.lufs = float(m[-1]) if m else None
        m = re.findall(r"Peak:\s*(-?[\d.]+|-inf) dBFS", e); self.tp = float(m[-1]) if m and m[-1] != "-inf" else None
        m = re.findall(r"LRA:\s*(-?[\d.]+) LU", e); self.lra = float(m[-1]) if m else None
        e = ff_filter(v, af="silencedetect=noise=-45dB:d=1") if self.a else ""
        self.silences = [float(x) for x in re.findall(r"silence_duration: ([\d.]+)", e)]
        e = ff_filter(v, af="astats=metadata=0:reset=0") if self.a else ""
        m = re.findall(r"Number of clipped samples:\s*(\d+)", e) or re.findall(r"Peak count:\s*(\d+)", e)
        self.clip = None
        m2 = re.findall(r"Peak level dB:\s*(-?[\d.]+|-inf)", e)
        self.peak_db = float(m2[-1]) if m2 and m2[-1] != "-inf" else None
        self.tone_ratio = self._tone()
        e = ff_filter(v, vf="freezedetect=n=0.003:d=3")
        self.freezes = len(re.findall(r"freeze_start", e))
        e = ff_filter(v, vf="blackdetect=d=0.5:pix_th=0.10")
        self.blacks = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", e)]
        e = ff_filter(v, vf="select='gt(scene,0.05)',showinfo")
        self.scene_cuts = len(re.findall(r"pts_time:", e))
        e = ff_filter(v, vf="fps=1,signalstats,metadata=print")
        self.yavg = [float(x) for x in re.findall(r"YAVG=([\d.]+)", e)]
        self.sat = [float(x) for x in re.findall(r"SATAVG=([\d.]+)", e)]
        e = ff_filter(v, vf="cropdetect=24:16:0", extra=["-frames:v", "300"])
        m = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", e); self.crop = tuple(map(int, m[-1])) if m else None
        rc, _, err = run(["ffmpeg", "-v", "error", "-i", v, "-f", "null", "-"])
        self.decode_err = len([l for l in err.splitlines() if l.strip()])
        with open(v, "rb") as f: head = f.read(1 << 16)
        self.faststart = head.find(b"moov") != -1 and (head.find(b"mdat") == -1 or head.find(b"moov") < head.find(b"mdat"))
        self.sha = sha256(v)
        self.size_mb = os.path.getsize(v) / 1e6
        srt = self.path(self.meta.get("srt"))
        self.srt = parse_srt(srt) if srt and os.path.exists(srt) else None
        self.srt_exists = bool(srt and os.path.exists(srt))
        self.transcript = self.meta.get("transcript") or self._asr()
        self.ledger = json.load(open(self.ledger_path)) if self.ledger_path and os.path.exists(self.ledger_path) else []
        self.first_audio = self._first_sound()

    def _tone(self):
        """전자음(순음) 비율: 0.5초 창마다 스펙트럼 최대 성분이 전체 에너지의 60% 이상인 창의 비율"""
        if not self.a: return None
        try:
            import numpy as np
            rc, _, _ = run(["ffmpeg", "-v", "error", "-y", "-i", self.video, "-ac", "1", "-ar", "16000", "-f", "s16le", "/tmp/_v100.pcm"])
            x = np.fromfile("/tmp/_v100.pcm", dtype=np.int16).astype(np.float32)
            # 같은 높이의 순음이 0.5초 창 두 개 이상 이어지면 전자음으로 셈(사람 목소리는 높이가 계속 바뀜)
            n, sust, tot, prev = 8000, 0, 0, None
            for i in range(0, len(x) - n, n):
                seg = x[i:i + n]
                if np.sqrt((seg ** 2).mean()) < 200: prev = None; continue
                sp = np.abs(np.fft.rfft(seg * np.hanning(n))) ** 2
                k = sp.argmax(); pure = sp[max(0, k - 3):k + 4].sum() / sp.sum() > 0.6
                tot += 1
                if pure and prev is not None and abs(prev - k) <= 2: sust += 1
                prev = k if pure else None
            return sust / tot if tot else 0.0
        except Exception:
            return None

    def _first_sound(self):
        if not self.a: return None
        e = ff_filter(self.video, af="silencedetect=noise=-40dB:d=0.2")
        starts = re.findall(r"silence_start: (-?[\d.]+)", e)
        ends = re.findall(r"silence_end: ([\d.]+)", e)
        if starts and float(starts[0]) <= 0.05 and ends: return float(ends[0])
        return 0.0

    def _asr(self):
        if not self.asr or not self.a: return None
        try:
            import sherpa_onnx, soundfile as sf
            d = self.asr
            rec = sherpa_onnx.OfflineRecognizer.from_sense_voice(model=os.path.join(d, "model.int8.onnx"),
                                                                 tokens=os.path.join(d, "tokens.txt"), language="ko", use_itn=True)
            run(["ffmpeg", "-v", "error", "-y", "-i", self.video, "-ac", "1", "-ar", "16000", "/tmp/_v100.wav"])
            audio, sr = sf.read("/tmp/_v100.wav", dtype="float32")
            out, step = [], sr * 25
            for i in range(0, len(audio), step):
                s = rec.create_stream(); s.accept_waveform(sr, audio[i:i + step]); rec.decode_stream(s)
                out.append(s.result.text)
            return " ".join(out)
        except Exception as ex:
            print("ASR 실패:", ex, file=sys.stderr)
            return None

# ---------- 100가지 항목 ----------
P, F, NA, UK = "통과", "미통과", "해당 없음", "확인 불가"

def checks(p):
    m, short = p.meta, p.short
    W, H = int(p.v.get("width", 0) or 0), int(p.v.get("height", 0) or 0)
    fps = eval(p.v.get("avg_frame_rate", "0/1")) if p.v.get("avg_frame_rate", "0/0") != "0/0" else 0
    title, desc = m.get("title", ""), m.get("description", "")
    tags = m.get("tags", []) or []
    script = m.get("script", "")
    alltext = " ".join([title, desc, script, " ".join(tags)] + ([" ".join(l for it in p.srt for l in it["lines"])] if p.srt else []))
    thumbs = [p.path(t) for t in m.get("thumbnails", [])]
    thumbs = [t for t in thumbs if t]
    srt = p.srt
    def b(cond, ok_info="", ng_info=""):
        return (P, ok_info) if cond else (F, ng_info or ok_info)
    def need(v): return v is not None
    R = []
    def add(i, g, name, req, fn):
        try: st, info = fn()
        except Exception as ex: st, info = UK, f"오류: {ex}"
        R.append({"no": i, "group": g, "name": name, "required": req, "status": st, "info": str(info)})

    # A 파일·형식
    G = "A 파일·형식"
    add(1, G, "MP4 컨테이너", True, lambda: b("mp4" in p.fmt.get("format_name", ""), p.fmt.get("format_name")))
    add(2, G, "영상 코덱 H.264", True, lambda: b(p.v.get("codec_name") == "h264", p.v.get("codec_name")))
    add(3, G, "음성 코덱 AAC", True, lambda: b(p.a.get("codec_name") == "aac", p.a.get("codec_name")) if p.a else (F, "음성 없음"))
    add(4, G, "빠른 재생(faststart)", False, lambda: b(p.faststart, "moov 앞", "moov 뒤"))
    add(5, G, "해상도(쇼츠 1080×1920·롱폼 1920×1080 이상)", True,
        lambda: b((W >= 1080 and H >= 1920) if short else (W >= 1920 and H >= 1080), f"{W}×{H}"))
    add(6, G, "화면 비율(쇼츠 9:16·롱폼 16:9)", True,
        lambda: b(abs(W / H - (9 / 16 if short else 16 / 9)) < 0.02 if H else False, f"{W}:{H}"))
    add(7, G, "초당 프레임 24~60", True, lambda: b(23.9 <= fps <= 60.1, f"{fps:.2f}fps"))
    add(8, G, "길이(쇼츠 15초~3분·롱폼 5~20분)", True,
        lambda: b((15 <= p.dur <= 180) if short else (300 <= p.dur <= 1200), f"{p.dur:.1f}초"))
    add(9, G, "픽셀 형식 yuv420p", False, lambda: b(p.v.get("pix_fmt") == "yuv420p", p.v.get("pix_fmt")))
    add(10, G, "디코딩 오류 0", True, lambda: b(p.decode_err == 0, f"{p.decode_err}건"))

    # B 소리
    G = "B 소리"
    add(11, G, "음성 트랙 있음", True, lambda: b(bool(p.a), p.a.get("codec_name", "")))
    add(12, G, "통합 음량 -16~-12 LUFS", True, lambda: b(need(p.lufs) and -16.5 <= p.lufs <= -11.5, f"{p.lufs} LUFS"))
    add(13, G, "최대 피크 -1 dB 이하", True, lambda: b(need(p.tp) and p.tp <= -0.9, f"{p.tp} dBFS"))
    add(14, G, "음량 변화폭(LRA) 15 LU 이하", False, lambda: b(need(p.lra) and p.lra <= 15, f"{p.lra} LU"))
    add(15, G, "1초 넘는 무음 0", True, lambda: b(len(p.silences) == 0, f"{len(p.silences)}구간 {p.silences[:5]}"))
    add(16, G, "무음 합계 5% 이하", False, lambda: b(sum(p.silences) <= 0.05 * p.dur, f"{sum(p.silences):.1f}초"))
    add(17, G, "전자음(순음) 비율 5% 이하", True,
        lambda: (UK, "측정 불가") if p.tone_ratio is None else b(p.tone_ratio <= 0.05, f"{p.tone_ratio*100:.1f}%"))
    add(18, G, "표본률 44.1k/48kHz", False, lambda: b(p.a.get("sample_rate") in ("44100", "48000"), p.a.get("sample_rate")) if p.a else (F, "없음"))
    add(19, G, "첫 소리 1초 이내", True, lambda: (UK, "") if p.first_audio is None else b(p.first_audio <= 1.0, f"{p.first_audio:.2f}초"))
    add(20, G, "배경음 라이선스 기록", True,
        lambda: (NA, "배경음 없음") if not (m.get("music") or {}).get("used") else b(bool(m["music"].get("license")), m["music"].get("license", "없음")))

    # C 화면
    G = "C 화면"
    add(21, G, "3초 넘는 정지 화면 0", True, lambda: b(p.freezes == 0, f"{p.freezes}회"))
    add(22, G, "검은 화면 구간 0(0.5초 이상)", True, lambda: b(len(p.blacks) == 0, f"{p.blacks[:3]}"))
    add(23, G, "장면 변화(평균 10초에 1번 이상)", True,
        lambda: (lambda n: b(n >= max(2, p.dur / 10), f"{n}회/{p.dur:.0f}초"))(max(p.scene_cuts + 1, len(m.get("scene_kinds") or []))))
    add(24, G, "첫 화면 검은 화면 아님", True, lambda: b(not (p.blacks and p.blacks[0][0] < 0.2), ""))
    add(25, G, "마지막 화면 검은 화면 아님", False, lambda: b(not (p.blacks and p.blacks[-1][1] >= p.dur - 0.3), ""))
    add(26, G, "평균 밝기 적정(40~235)", True,
        lambda: (UK, "") if not p.yavg else b(40 <= sum(p.yavg) / len(p.yavg) <= 235, f"{sum(p.yavg)/len(p.yavg):.0f}"))
    add(27, G, "너무 어두운 초 10% 이하", False,
        lambda: (UK, "") if not p.yavg else b(sum(y < 25 for y in p.yavg) <= 0.1 * len(p.yavg), f"{sum(y<25 for y in p.yavg)}초"))
    add(28, G, "색 정보 있음(흑백 영상 아님)", False,
        lambda: (UK, "") if not p.sat else b(max(p.sat) > 4, f"최대 채도 {max(p.sat):.1f}"))
    add(29, G, "위아래·좌우 검은 띠 없음", False,
        lambda: (UK, "") if not p.crop else b(p.crop[0] >= W * 0.95 and p.crop[1] >= H * 0.95, f"crop {p.crop}"))
    add(30, G, "장면 종류 3가지 이상", True,
        lambda: (UK, "scene_kinds 없음") if not m.get("scene_kinds") else b(len(set(m["scene_kinds"])) >= 3, f"{len(set(m['scene_kinds']))}종"))

    # D 자막
    G = "D 자막"
    add(31, G, "자막 파일 있음", True, lambda: b(p.srt_exists, m.get("srt", "")))
    add(32, G, "자막 형식 정상", True, lambda: b(srt is not None and len(srt) > 0, f"{len(srt) if srt else 0}개"))
    add(33, G, "자막이 영상 길이의 80% 이상 덮음", True,
        lambda: (F, "") if not srt else b(sum(i["e"] - i["s"] for i in srt) >= 0.8 * p.dur, f"{sum(i['e']-i['s'] for i in srt):.1f}초"))
    add(34, G, "한 화면 두 줄 이하", True, lambda: (F, "") if not srt else b(max(len(i["lines"]) for i in srt) <= 2, f"최대 {max(len(i['lines']) for i in srt)}줄"))
    add(35, G, "한 줄 길이(쇼츠 18자·롱폼 30자 이하)", False,
        lambda: (F, "") if not srt else (lambda mx: b(mx <= (18 if short else 30), f"최대 {mx}자"))(max(len(l) for i in srt for l in i["lines"])))
    add(36, G, "자막 겹침 0", True, lambda: (F, "") if not srt else b(all(srt[k]["s"] >= srt[k - 1]["e"] - 0.05 for k in range(1, len(srt))), ""))
    add(37, G, "자막 최소 표시 0.7초", False, lambda: (F, "") if not srt else b(min(i["e"] - i["s"] for i in srt) >= 0.7, f"최소 {min(i['e']-i['s'] for i in srt):.2f}초"))
    add(38, G, "읽기 속도 초당 20자 이하", False,
        lambda: (F, "") if not srt else (lambda r: b(r <= 20, f"최대 {r:.1f}자/초"))(max(len(norm("".join(i["lines"]))) / max(0.1, i["e"] - i["s"]) for i in srt)))
    add(39, G, "자막 시간이 영상 안", True, lambda: (F, "") if not srt else b(srt[-1]["e"] <= p.dur + 0.3, f"끝 {srt[-1]['e']:.1f}초"))
    add(40, G, "빈 자막 0", True, lambda: (F, "") if not srt else b(all(i["lines"] for i in srt), ""))

    # E 대본·음성 일치
    G = "E 대본·음성"
    tr = p.transcript
    add(41, G, "받아쓰기 확보", True, lambda: b(bool(tr), "", "ASR 없음"))
    add(42, G, "대본과 받아쓰기 일치 80% 이상", True,
        lambda: (UK, "대본·받아쓰기 없음") if not (tr and script) else (lambda s: b(s >= 0.80, f"{s*100:.0f}%"))(similarity(script, tr)))
    add(43, G, "대본과 자막 일치 90% 이상", True,
        lambda: (UK, "") if not (srt and script) else (lambda s: b(s >= 0.90, f"{s*100:.0f}%"))(similarity(script, " ".join(l for i in srt for l in i["lines"]))))
    def nums_ok():
        ns = set(re.findall(r"\d+", script))
        if not ns: return (NA, "숫자 없음")
        if not tr: return (UK, "")
        trn = set(re.findall(r"\d+", tr))
        miss = [n for n in ns if n not in trn and len(n) <= 4]
        return b(len(miss) <= max(1, len(ns) // 5), f"대본 숫자 {sorted(ns)} · 받아쓰기에서 못 찾은 것 {miss}")
    add(44, G, "숫자 읽기 확인", False, nums_ok)
    add(45, G, "받아쓰기에 금지 표현 0", True,
        lambda: (UK, "") if not tr else b(not [w for w in FORBIDDEN + ADVICE if w in tr], [w for w in FORBIDDEN + ADVICE if w in tr]))
    add(46, G, "말 속도(분당 220~420자)", False,
        lambda: (UK, "") if not script else (lambda r: b(220 <= r <= 420, f"{r:.0f}자/분"))(len(norm(script)) / max(0.1, p.dur / 60)))
    add(47, G, "대본 길이와 영상 길이 맞음", True,
        lambda: (UK, "") if not script else (lambda est: b(0.6 <= p.dur / est <= 1.6, f"예상 {est:.0f}초·실제 {p.dur:.0f}초"))(len(norm(script)) / 5.5))
    add(48, G, "대본 문장 60자 안팎(90자 이하)", False,
        lambda: (UK, "") if not script else (lambda mx: b(mx <= 90, f"최대 {mx}자"))(max(len(s) for s in re.split(r"(?<=[.?!。])\s*", script) if s)))
    add(49, G, "관점 한 줄(조찬우·데스크·한 줄 정리)", False,
        lambda: (NA, "두들·상품 쇼츠") if m.get("series") in ("두들 머니", "상품 쇼츠") else b(any(k in script for k in ["조찬우", "직설", "한 줄", "제 생각"]), ""))
    add(50, G, "대본에 끝 문구(thedailymoney·데일리머니)", True,
        lambda: (UK, "") if not script else b(any(k in script.replace(" ", "") for k in ["데일리머니닷컴", "thedailymoney", "데일리머니"]), ""))

    # F 메타데이터
    G = "F 제목·설명"
    add(51, G, "제목 있음", True, lambda: b(bool(title.strip()), title))
    add(52, G, "제목 100자 이하", True, lambda: b(len(title) <= 100, f"{len(title)}자"))
    add(53, G, "쇼츠 제목·설명에 #shorts", False, lambda: (NA, "롱폼") if not short else b("#shorts" in (title + desc).lower(), ""))
    add(54, G, "설명 있음(50자 이상)", True, lambda: b(len(desc) >= 50, f"{len(desc)}자"))
    add(55, G, "설명 끝 문구 thedailymoney.com", True, lambda: b(END_LINE in desc, ""))
    add(56, G, "'지팍스 오르빗으로 이동' 안내", False, lambda: b("지팍스" in desc, "", "설명에 지팍스 이동 안내 없음"))
    add(57, G, "AI 사용 표시(음성·이미지)", True, lambda: b("AI" in desc or "인공지능" in desc, ""))
    add(58, G, "돈 주제면 '투자 권유 아님'", True,
        lambda: (NA, "돈 주제 아님") if not m.get("money_topic", True) else b("투자 권유 아님" in desc or "투자 권유가 아닌" in desc, ""))
    add(59, G, "태그 3~15개", False, lambda: b(3 <= len(tags) <= 15, f"{len(tags)}개"))
    add(60, G, "아동용 아님·카테고리 지정", True, lambda: b(m.get("madeForKids") is False and bool(m.get("category")), f"{m.get('category')}"))

    # G 준법
    G = "G 준법·금지"
    add(61, G, "금지 표현 0(최초·최고·유일·1위·보장·100% 등)", True,
        lambda: (lambda hit: b(not hit, "", f"{hit}"))([w for w in FORBIDDEN if w in alltext]))
    add(62, G, "매수·매도 권유 0", True, lambda: (lambda hit: b(not hit, "", f"{hit}"))([w for w in ADVICE if w in alltext]))
    add(63, G, "목표가·수익률 약속 0", True, lambda: b(not re.search(r"(목표가|수익률\s*\d+\s*%\s*(보장|확정)|\d+배\s*(오른다|간다))", alltext), ""))
    def src_ok():
        ns = re.findall(r"\d[\d,.]*\s*(%|퍼센트|%포인트|원|만 원|억|조|배|명|건)", script)
        if not ns: return (NA, "통계 숫자 없음")
        return b(len(m.get("sources", [])) >= 1, f"숫자 {len(ns)}개 · 출처 {len(m.get('sources', []))}건")
    add(64, G, "숫자에 출처 기록", True, src_ok)
    add(65, G, "출처에 기준일", False,
        lambda: (NA, "출처 없음") if not m.get("sources") else b(all(s.get("date") for s in m["sources"]), ""))
    add(66, G, "실존 인물 사진 없음", True, lambda: b(m.get("real_person_photo") is False, "", "기록 없음 또는 사용"))
    add(67, G, "남의 채널·상표 이름 홍보 문구 없음", False,
        lambda: (lambda hit: b(not hit, "", hit))([w for w in ["졸라맨", "Oversimplified", "TheOdd1sOut", "Alan Becker"] if w in title + desc]))
    add(68, G, "'미끼' 대신 '무료 상품'", True, lambda: b("미끼" not in alltext, ""))
    add(69, G, "의료·법률·세무 단정 없음", False,
        lambda: b(not re.search(r"(완치|무조건 승소|세금 0원 확정|처벌 면제)", alltext), ""))
    add(70, G, "가짜 후기·이용자 수 없음", True, lambda: b(not re.search(r"(\d[\d,]*\s*명이\s*(선택|이용|구매)|후기\s*★)", alltext), ""))

    # H 썸네일
    G = "H 썸네일"
    def th_info():
        from PIL import Image, ImageStat
        out = []
        for t in thumbs:
            if os.path.exists(t):
                im = Image.open(t); g = im.convert("L"); st = ImageStat.Stat(g)
                out.append({"path": os.path.basename(t), "w": im.width, "h": im.height, "fmt": im.format,
                            "kb": os.path.getsize(t) / 1024, "mean": st.mean[0], "std": st.stddev[0]})
        return out
    TI = th_info()
    add(71, G, "썸네일 파일 있음", True, lambda: b(len(TI) >= 1, f"{len(TI)}장"))
    add(72, G, "쇼츠 9:16 썸네일", False, lambda: (NA, "롱폼") if not short else b(any(abs(t["w"] / t["h"] - 9 / 16) < 0.02 for t in TI), ""))
    add(73, G, "16:9 썸네일(1280×720 이상)", True, lambda: b(any(abs(t["w"] / t["h"] - 16 / 9) < 0.02 and t["w"] >= 1280 for t in TI), [f"{t['w']}×{t['h']}" for t in TI]))
    add(74, G, "썸네일 2MB 이하", True, lambda: b(TI and all(t["kb"] <= 2048 for t in TI), [f"{t['kb']:.0f}KB" for t in TI]))
    add(75, G, "JPG·PNG 형식", True, lambda: b(TI and all(t["fmt"] in ("JPEG", "PNG") for t in TI), [t["fmt"] for t in TI]))
    add(76, G, "썸네일 대비(밝기 편차 30 이상)", False, lambda: b(TI and all(t["std"] >= 30 for t in TI), [f"{t['std']:.0f}" for t in TI]))
    add(77, G, "썸네일 빈 화면 아님", True, lambda: b(TI and all(10 < t["mean"] < 245 for t in TI), [f"{t['mean']:.0f}" for t in TI]))
    add(78, G, "썸네일 글자 두 줄 이하", True, lambda: (UK, "thumb_text 없음") if not m.get("thumb_text") else b(len(m["thumb_text"]) <= 2, f"{len(m['thumb_text'])}줄"))
    add(79, G, "썸네일 줄당 12자 이하", False, lambda: (UK, "") if not m.get("thumb_text") else b(max(len(x) for x in m["thumb_text"]) <= 12, f"최대 {max(len(x) for x in m['thumb_text'])}자"))
    add(80, G, "썸네일 약속이 제목과 이어짐", True,
        lambda: (UK, "") if not m.get("thumb_text") else b(any(w in norm(title) for x in m["thumb_text"] for w in re.findall(r"[가-힣]{2,}", x)), ""))

    # I 구성·훅
    G = "I 구성·훅"
    add(81, G, "첫 자막 0.5초 이내 시작", True, lambda: (F, "") if not srt else b(srt[0]["s"] <= 0.5, f"{srt[0]['s']:.2f}초"))
    def hook():
        if not srt: return (F, "")
        if srt[0]["s"] > 2.0: return (F, f"첫 말 {srt[0]['s']:.1f}초")
        allt = " ".join(l for i in srt for l in i["lines"])
        first = re.split(r"(?<=[?!.。])\s", allt, maxsplit=1)[0]
        return b(any(k in first for k in ["?", "!", "왜", "1분", "몰랐", "진짜", "딱", "어떻게", "지금"]), first[:50])
    add(82, G, "첫 문장(2초 안 시작)이 질문·약속(훅)", True, hook)
    add(83, G, "글자만 있는 장면 1/3 이하", True,
        lambda: (UK, "") if m.get("text_only_scenes") is None or not m.get("scene_kinds") else b(m["text_only_scenes"] <= len(m["scene_kinds"]) / 3, f"{m['text_only_scenes']}/{len(m['scene_kinds'])}"))
    add(84, G, "행동 유도 하나(무료 상품·링크)", False, lambda: b(1 <= len(re.findall(r"https?://", desc)) <= 4, f"링크 {len(re.findall(r'https?://', desc))}개"))
    add(85, G, "마지막 자막에 끝 문구", False,
        lambda: (F, "") if not srt else b(any(k in "".join(" ".join(i["lines"]) for i in srt[-2:]).replace(" ", "") for k in ["데일리머니", "thedailymoney"]), ""))
    add(86, G, "롱폼 챕터 3개 이상", True, lambda: (NA, "쇼츠") if short else b(len(m.get("chapters", [])) >= 3, f"{len(m.get('chapters', []))}개"))
    add(87, G, "시리즈 다음 편 예고", False, lambda: (NA, "시리즈 아님") if not m.get("series") else b(bool(m.get("next_teaser")) or "다음 편" in script, ""))
    add(88, G, "장면 수(쇼츠 5개·롱폼 8개 이상)", False,
        lambda: (UK, "") if not m.get("scene_kinds") else b(len(m["scene_kinds"]) >= (5 if short else 8), f"{len(m['scene_kinds'])}개"))
    add(89, G, "같은 구성 반복 아님(직전 편과 장면 순서 다름)", False,
        lambda: (NA, "비교 기록 없음") if not p.ledger else b(m.get("scene_kinds") != p.ledger[-1].get("scene_kinds"), ""))
    add(90, G, "쇼츠 75초 이하 권장 / 롱폼 8분 이상(중간 광고)", False,
        lambda: b(p.dur <= 75 if short else p.dur >= 480, f"{p.dur:.0f}초"))

    # J 운영·기록
    G = "J 운영·기록"
    add(91, G, "같은 영상 재송출 아님(SHA-256)", True, lambda: b(p.sha not in [x.get("sha") for x in p.ledger], p.sha[:12]))
    add(92, G, "같은 제목 재송출 아님", True, lambda: b(norm(title) not in [norm(x.get("title", "")) for x in p.ledger], ""))
    add(93, G, "예약 시각 지정", False, lambda: b(bool(m.get("publish_at")), m.get("publish_at", "")))
    add(94, G, "예약 시각이 미래", False,
        lambda: (NA, "") if not m.get("publish_at") else b(datetime.datetime.fromisoformat(m["publish_at"]) > datetime.datetime.now(datetime.timezone.utc), m["publish_at"]))
    add(95, G, "같은 날 같은 채널 송출 1편 이하", False,
        lambda: (NA, "") if not m.get("publish_at") else b(sum(1 for x in p.ledger if (x.get("publish_at") or "")[:10] == m["publish_at"][:10] and x.get("series") == m.get("series")) == 0, ""))
    add(96, G, "파일 크기(쇼츠 50MB·롱폼 2GB 이하)", True, lambda: b(p.size_mb <= (50 if short else 2000), f"{p.size_mb:.1f}MB"))
    add(97, G, "영상 사용 출처·제작 방식 기록", False, lambda: b(bool(m.get("made_with")), m.get("made_with", "")))
    add(98, G, "메타 필수 칸 모두 채움", True,
        lambda: (lambda miss: b(not miss, "", f"빠짐 {miss}"))([k for k in ["format", "title", "description", "srt", "script", "thumbnails"] if not m.get(k)]))
    add(99, G, "앞 단계 검사 통과 기록(제작기·TOP10 등)", False,
        lambda: (NA, "앞 단계 없음") if not m.get("prior_gates") else b(all(v in (True, "OK", "pass") for v in m["prior_gates"].values()), m["prior_gates"]))
    add(100, G, "검증기 버전 기록", True, lambda: (P, VERSION))
    return R

def verdict(R):
    fails = [r for r in R if r["status"] == F]
    req_fail = [r for r in fails if r["required"]]
    req_uk = [r for r in R if r["required"] and r["status"] == UK]
    opt_uk = [r for r in R if not r["required"] and r["status"] == UK]
    opt_fail = [r for r in fails if not r["required"]]
    # 통과 기준: 필수 항목 전부 통과(확인 불가 0) + 선택 항목 미통과·확인 불가 합계 5개 이하(= 95점 이상)
    ok = not req_fail and not req_uk and len(opt_fail) + len(opt_uk) <= 5
    return ok, fails, req_fail, req_uk, opt_uk

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--meta", required=True)
    ap.add_argument("--fix-audio", action="store_true", help="음량만 -14 LUFS·-1.5dBTP로 맞춘 <이름>_fixed.mp4 를 만들고 그 파일을 검사")
    ap.add_argument("--out", default=None); ap.add_argument("--ledger", default=None); ap.add_argument("--asr", default=None)
    a = ap.parse_args()
    meta = json.load(open(a.meta, encoding="utf-8"))
    if a.fix_audio:
        fixed = os.path.splitext(a.video)[0] + "_fixed.mp4"
        rc, _, err = run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                          "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", fixed])
        if rc == 0: print("음량 보정:", fixed); a.video = fixed
        else: print("음량 보정 실패:", err[:300])
    p = Probe(a.video, meta, a.ledger, a.asr)
    R = checks(p)
    ok, fails, req_fail, req_uk, opt_uk = verdict(R)
    try: T = _T['check'](a.video)
    except Exception as e: T = {"ok": False, "checks": [dict(no="T0", item="글자 검사를 돌리지 못함", ok=False, detail=str(e)[:160])]}
    ok = ok and T["ok"]; tbad = [c for c in T["checks"] if not c["ok"]]
    passed = sum(r["status"] in (P, NA) for r in R)
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y-%m-%d %H:%M KST")
    sig = f"CLAUDE VIDEO100 OK · {p.sha} · {now}" if ok else f"CLAUDE VIDEO100 보류 · 미통과 {len(fails)} · 글자 {len(tbad)} · 필수 확인 불가 {len(req_uk)} · {now}"
    out = a.out or os.path.dirname(os.path.abspath(a.video))
    os.makedirs(out, exist_ok=True)
    stem = os.path.splitext(os.path.basename(a.video))[0]
    res = {"version": VERSION, "video": os.path.basename(a.video), "sha256": p.sha, "duration": p.dur, "ok": ok,
           "signature": sig, "score": f"{passed}/100", "fails": [r["no"] for r in fails],
           "required_unknown": [r["no"] for r in req_uk], "optional_unknown": [r["no"] for r in opt_uk],
           "transcript": p.transcript, "text": T, "items": R, "checked_at": now}
    jp = os.path.join(out, f"{stem}.video100.json")
    json.dump(res, open(jp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    md = [f"# 영상 100가지 검증 — {res['video']}", "", f"- 판정: **{'클로드 OK ✅' if ok else '보류 ⛔'}** · 점수 {res['score']}",
          f"- 서명: `{sig}`", f"- 길이 {p.dur:.1f}초 · SHA-256 앞 12자리 {p.sha[:12]} · {VERSION}", ""]
    md += ["## 글자 검사 5가지(모두 필수)", ""] + [f"- {'통과' if c['ok'] else '막음'} {c['no']} {c['item']}: {c['detail']}" for c in T["checks"]] + [""]
    if fails: md += ["## 미통과", ""] + [f"- {r['no']:>3}. [{r['group']}] {r['name']} — {r['info']}" for r in fails] + [""]
    if req_uk or opt_uk: md += ["## 확인 불가", ""] + [f"- {r['no']:>3}. {r['name']}{' (필수)' if r['required'] else ''} — {r['info']}" for r in req_uk + opt_uk] + [""]
    md += ["## 전체 100항목", "", "| 번호 | 분야 | 항목 | 필수 | 결과 | 값 |", "|---|---|---|---|---|---|"]
    md += [f"| {r['no']} | {r['group']} | {r['name']} | {'●' if r['required'] else ''} | {r['status']} | {r['info'][:60].replace('|','/')} |" for r in R]
    mp = os.path.join(out, f"{stem}.video100.md")
    open(mp, "w", encoding="utf-8").write("\n".join(md) + "\n")
    if ok:
        open(os.path.join(out, f"{stem}.ok100"), "w").write(sig + "\n")
    print(sig); print("점수", res["score"], "· 미통과", res["fails"], "· 필수 확인 불가", res["required_unknown"])
    for c in tbad: print("글자 막음:", c["no"], c["item"], "|", c["detail"])
    print("보고서:", mp)
    sys.exit(0 if ok else 2)

if __name__ == "__main__":
    main()
