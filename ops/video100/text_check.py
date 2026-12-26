#!/usr/bin/env python3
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
