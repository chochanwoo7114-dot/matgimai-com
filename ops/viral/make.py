#!/usr/bin/env python3
"""상품 영상 자동 제작: 실제 화면을 찍고, 큰 글씨와 목소리를 얹고, 검증까지 돌린다.
python3 make.py 기획.json 나올폴더 [--base http://localhost:8124]
기획.json: {id,title,desc,tags,category,color,ink,accent,thumb:[두 줄],sources:[],scenes:[{cap:[한두 줄],say,do:[화면에서 할 일],view:[너비,높이],zoom?:css,sel?:찍을 자리}]}
do 에 쓰는 말: goto 주소 / js 코드 / wait 밀리초 / click 선택자. 마지막 장면의 end 가 참이면 글만 있는 끝 화면."""
import sys,os,json,subprocess as sp,io,re
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from playwright.sync_api import sync_playwright
A=sys.argv;J=json.load(open(A[1]));O=A[2];BASE=A[A.index('--base')+1] if '--base' in A else 'https://www.gipax.kr';os.makedirs(O,exist_ok=True)
W,H,FPS=1080,1920,30;f=lambda w,z:ImageFont.truetype(f'/usr/share/fonts/opentype/noto/NotoSansCJK-{w}.ttc',z,index=1);hx=lambda h:tuple(int(h[i:i+2],16) for i in(1,3,5));BG,INK,AC=hx(J['color']),hx(J['ink']),hx(J['accent'])
sys.path.insert(0,os.environ.get('TTS','/home/claude/tts'));import say,soundfile as sf
# 1. 목소리
T=say.make();V=[];tm=[];t=0
for s in ([] if '--shots' in A else J['scenes']):
    say.say(T,s.get('read',s['say']),O+'/t.wav',sid=J.get('voice',4),speed=1.08);y,sr=sf.read(O+'/t.wav');q=np.where(np.abs(y)>.012)[0];V.append(y[max(0,q[0]-int(.03*sr)):q[-1]+int(.09*sr)])
if V:  # 15초보다 짧으면 장면 사이 쉼을 고르게 늘린다
    g=max(.22,(15.3-sum(map(len,V))/sr)/len(V))
    for y in V:n=len(y)/sr+g;tm.append((t,t+n));t+=n
    D=round(t+.05,2);tm[-1]=(tm[-1][0],D);vv=np.concatenate([z for y in V for z in(y,np.zeros(int(sr*g)))])
    # 우리가 지은 음악(MUSIC 파일)을 말할 때 더 작게 깐다
    if os.environ.get('MUSIC'):
        mu,ms=sf.read(os.environ['MUSIC']);mu=mu.mean(1) if mu.ndim>1 else mu;n=len(vv);q=np.interp(np.arange(n)/sr,np.arange(len(mu))/ms,mu);k=int(sr*.3);e=np.convolve((np.abs(vv)>.02).astype(float),np.ones(k)/k,'same');q=q/np.sqrt((q**2).mean()+1e-9)*np.sqrt((vv**2).mean())*(.30-.16*np.clip(e*2,0,1));z0=int(sr*.6);q[-z0:]*=np.linspace(1,0,z0);vv=np.clip(vv+q,-.98,.98)
    sf.write(O+'/v.wav',vv,sr)
# 2. 화면 찍기
CUT="""()=>{document.querySelectorAll('.zz').forEach(e=>e.remove());const H=innerHeight,w=document.createTreeWalker(document.body,4),out=[];let n;const put=(r,e)=>{if(r.height&&(r.top<0&&r.bottom>0||r.top<H&&r.bottom>H)){let c='#fff';for(;e;e=e.parentElement){const b=getComputedStyle(e).backgroundColor;if(b!='rgba(0, 0, 0, 0)'&&b!='transparent'){c=b;break}}out.push([r,c])}};
while(n=w.nextNode())if(n.data.trim()&&!/SCRIPT|STYLE/.test(n.parentElement.tagName)){const g=document.createRange();g.selectNodeContents(n);for(const r of g.getClientRects())put(r,n.parentElement)}
document.querySelectorAll('input,select,textarea').forEach(e=>{const r=e.getBoundingClientRect(),m=(r.top+r.bottom)/2;if(r.top<H&&m+9>H||r.bottom>0&&m-9<0)out.push([{left:r.left+4,top:r.top+3,width:r.width-8,height:r.height-6},'#fff'])});
for(const [r,c] of out){const d=document.createElement('div');d.className='zz';d.style.cssText=`position:fixed;z-index:99999;left:${r.left-1}px;top:${r.top-1}px;width:${r.width+2}px;height:${r.height+2}px;background:${c}`;document.body.append(d)}}"""
def snap(g):
    if J.get('trim'):g.evaluate(CUT)
    return g.screenshot()
BX,BY,BW,BH=60,520,880,980;SH=[]
with sync_playwright() as p:
    b=p.chromium.launch();g=None
    for i,s in enumerate(J['scenes']):
        if s.get('end'):SH.append(None);continue
        vw,vh=s.get('view',[320,356])
        if s.get('fresh') or g is None:
            c=b.new_context(viewport={'width':vw,'height':vh},device_scale_factor=BW/vw,locale='ko-KR');c.route('**/*',lambda r:r.continue_() if BASE.split('/')[2] in r.request.url or r.request.url[:5] in('data:','blob:') else r.abort());g=c.new_page()
        sh=[]
        for a in s.get('do',[]):
            k,x=a.split(' ',1)
            if k=='goto':g.goto(BASE+x,wait_until='load');g.wait_for_timeout(600)
            elif k=='js':g.evaluate(x)
            elif k=='click':g.click(x)
            elif k=='wait':g.wait_for_timeout(int(x))
            elif k=='shot':sh.append(snap(g))
        sh.append(snap(g));z=[Image.open(io.BytesIO(z)).convert('RGB') for z in sh];SH.append([x.resize((BW,round(BW*x.height/x.width)),Image.LANCZOS) for x in z])
    b.close()
if '--shots' in A:
    L=[z for x in SH if x for z in x];w=Image.new('RGB',(300*len(L),340),'#888')
    for k,z in enumerate(L):w.paste(z.resize((290,round(290*z.height/z.width))),(300*k,0))
    w.save(O+'/shots.png');sys.exit()
# 3. 얹기
def fit(d,t,z,mw,w='Black'):
    while d.textlength(t,font=f(w,z))>mw:z-=4
    return f(w,z)
def card(im):
    h=min(BH,im.height);c=Image.new('RGBA',(BW+24,h+24),(0,0,0,0));d=ImageDraw.Draw(c);d.rounded_rectangle((0,0,BW+23,h+23),34,fill=INK+(255,));m=Image.new('L',(BW,h),0);ImageDraw.Draw(m).rounded_rectangle((0,0,BW-1,h-1),24,fill=255);c.paste(im.crop((0,0,BW,h)),(12,12),m);return c
BGS=[];CD=[]
for i,s in enumerate(J['scenes']):
    im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
    if s.get('end'):
        y=430
        for k,x in enumerate(s['cap']):ft=fit(d,x,150 if k==0 else 104,880);d.text((60,y),x,font=ft,fill=AC if k==1 else INK);y+=int(ft.size*1.4)
        d.rounded_rectangle((60,y+40,940,y+190),22,fill=INK);ft=fit(d,s['url'],76,800);d.text((100,y+115),s['url'],font=ft,fill=BG,anchor='lm');d.text((60,y+240),'더 자세한 기사는',font=f('Bold',54),fill=INK);d.text((60,y+312),'thedailymoney.com에서 확인',font=f('Bold',54),fill=INK);d.text((60,y+420),'화면은 실제 앱, 음성은 AI',font=f('Bold',50),fill=INK)
    else:
        z=[fit(d,x,104,880) for x in s['cap']];y=150+(330-sum(int(q.size*1.28) for q in z))//2
        for k,(x,ft) in enumerate(zip(s['cap'],z)):d.text((60,y),x,font=ft,fill=AC if k==len(z)-1 and len(z)>1 else INK);y+=int(ft.size*1.28)
    BGS.append(np.array(im));CD.append([np.array(card(x)) for x in SH[i]] if SH[i] else None)
# 첫 장면 사진(HOOK 폴더의 홈이름.jpg): 화면을 꽉 채워 천천히 다가가고, 위쪽을 어둡게 해 글자를 얹는다. 끝 장면에는 같은 사진을 어둡게 깐다
import cv2
HK=os.path.join(os.environ.get('HOOK',''),J['id'].rsplit('-',1)[0]+'.jpg');HK=HK if os.environ.get('HOOK') and os.path.exists(HK) else None
if HK:
    ph=np.array(Image.open(HK).convert('RGB').resize((1240,round(1240*Image.open(HK).height/Image.open(HK).width)),Image.LANCZOS))
    def over(s,end):
        im=Image.new('RGBA',(W,H),(0,0,0,0));g=np.zeros((H,W,4),np.uint8);yy=np.arange(H);al=np.full(H,196) if end else np.where(yy<300,215,np.clip(215-(yy-300)*.36,0,215));g[:,:,3]=al[:,None].astype(np.uint8);g[:,:,:3]=(10,12,16);im=Image.fromarray(g);d=ImageDraw.Draw(im);HI=(255,214,102)
        y=430 if end else 190
        for k,x in enumerate(s['cap']):ft=fit(d,x,(150 if k==0 else 104) if end else 128,880);d.text((60,y),x,font=ft,fill=HI if k==len(s['cap'])-1 and len(s['cap'])>1 else (255,255,255));y+=int(ft.size*(1.4 if end else 1.28))
        if end:
            d.rounded_rectangle((60,y+40,940,y+190),22,fill=(255,255,255));ft=fit(d,s['url'],76,800);d.text((100,y+115),s['url'],font=ft,fill=(16,20,28),anchor='lm')
            for k,x in enumerate(('더 자세한 기사는','thedailymoney.com에서 확인','','앱 화면은 실제 화면,','사진과 음성은 AI')):d.text((60,y+240+k*66),x,font=f('Bold',52),fill=(255,255,255))
        z=np.array(im);return z[:,:,:3].astype(np.uint16),z[:,:,3:].astype(np.uint16)
    OV={0:over(J['scenes'][0],False),len(J['scenes'])-1:over(J['scenes'][-1],True)}
    def shot(i,u):
        s=(.90+.012*u) if i==0 else .92;w0=1240;M=np.float32([[s,0,W/2-s*w0/2-6*u],[0,s,H-s*ph.shape[0]+(s*ph.shape[0]-H)*.5]]);b=cv2.warpAffine(ph,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.uint16);c,al=OV[i];e=min(1,u/.25) if i==0 else 1
        return ((c*al+b*(255-al))//255).astype(np.uint8)
mp4=f"{O}/{J['id']}.mp4";P=sp.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',O+'/v.wav','-filter_complex','[1:a]loudnorm=I=-14.5:TP=-1.5:LRA=9,aresample=48000,apad[a]','-map','0:v','-map','[a]','-t',str(D),'-c:v','libx264','-preset','medium','-crf','15','-tune','animation','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',mp4],stdin=sp.PIPE)
for n in range(int(D*FPS)):
    t=n/FPS;i=next(k for k,(a,b) in enumerate(tm) if a<=t<b or k==len(tm)-1);a,b=tm[i];u=t-a;fr=BGS[i].copy() if CD[i] else np.roll(BGS[i],int(round(11*np.sin(u*2.2))),axis=0)
    if HK and i in OV:fr=shot(i,u)
    elif CD[i]:
        c=CD[i][min(len(CD[i])-1,int(u/(b-a)*len(CD[i])))];e=1 if i==0 else 1-(1-min(1,u/.3))**3;y=BY-12+int((1-e)*120)+int(round(10*np.sin(u*1.9)));h=min(c.shape[0],H-y);al=c[:h,:,3:].astype(np.uint16);r=fr[y:y+h,BX-12:BX-12+c.shape[1]];r[:]=((c[:h,:,:3].astype(np.uint16)*al+r.astype(np.uint16)*(255-al))//255).astype(np.uint8)
    fr[H-16:,:int(W*t/D)]=AC;P.stdin.write(fr.tobytes())
P.stdin.close();P.wait()
# 4. 자막, 표지, 검증 자료
z=lambda t:f'{int(t//3600):02d}:{int(t//60%60):02d}:{t%60:06.3f}'.replace('.',',');o=[]
for s,(a,b) in zip(J['scenes'],tm):
    G=[];c=''
    for x in s['say'].split(' '):
        if len(c+' '+x)>17 and c:G.append(c);c=x
        else:c=(c+' '+x).strip()
    G.append(c);G=['\n'.join(G[k:k+2]) for k in range(0,len(G),2)];m=sum(map(len,G));q=a
    for x in G:
        e=q+max(.74,(b-a)*len(x)/m) if x is not G[-1] else b;o.append((q,e-.02,x));q=e
open(f"{O}/{J['id']}.srt",'w').write('\n'.join(f'{k+1}\n{z(a)} --> {z(b)}\n{x}\n' for k,(a,b,x) in enumerate(o)))
for nm,(w,h) in dict(t9=(1080,1920),t16=(1280,720)).items():
    im=Image.new('RGB',(w,h),BG);d=ImageDraw.Draw(im);y=190 if h>w else 60
    for k,x in enumerate(J['thumb']):ft=fit(d,x,190 if h>w else 140,w-120);d.text((60,y),x,font=ft,fill=AC if k else INK);y+=int(ft.size*1.3)
    if HK:
        q=Image.open(HK).convert('RGB');r=max(w/q.width,h/q.height) if h>w else 0
        if h>w:q=q.resize((round(q.width*r),round(q.height*r)),Image.LANCZOS);im=Image.composite(Image.new('RGB',(w,h),(10,12,16)),q.crop(((q.width-w)//2,0,(q.width-w)//2+w,h)),Image.fromarray(np.repeat(np.clip(225-np.arange(h)*.2,0,225).astype(np.uint8)[:,None],w,1)))
        else:im=Image.new('RGB',(w,h),(14,17,23));q=q.resize((520,round(q.height*520/q.width)),Image.LANCZOS);im.paste(q,(760,(h-q.height)//2))
        d=ImageDraw.Draw(im);y=190 if h>w else 170
        for k,x in enumerate(J['thumb']):ft=fit(d,x,190 if h>w else 130,w-120 if h>w else 660);d.text((60,y),x,font=ft,fill=(255,214,102) if k else (255,255,255));y+=int(ft.size*1.3)
    elif SH[0]:c=card(SH[0][-1]);k=1 if h>w else .62;c=c.resize((int(c.width*k),int(c.height*k)),Image.LANCZOS);im.paste(c,((w-c.width)//2 if h>w else w-c.width-50,y+50 if h>w else y-20),c)
    im.save(f'{O}/{nm}.jpg',quality=93)
desc=J['desc']+f"\n\n{J['scenes'][-1]['url']}\n더 자세한 기사는 thedailymoney.com에서 확인\n더 자세한 내용은 지팍스 오르빗으로 이동 https://www.gipax.kr\n\n국회일보사 자사 상품 안내입니다. "+("첫 사진과 음성은 AI로 만들었습니다." if HK else "음성은 AI가 읽었습니다.")+" #shorts"
import sherpa_onnx as so
wd=os.environ.get('ASR','/home/claude/tts/sherpa-onnx-whisper-small')+'/';rc=so.OfflineRecognizer.from_whisper(encoder=wd+'small-encoder.int8.onnx',decoder=wd+'small-decoder.int8.onnx',tokens=wd+'small-tokens.txt',language='ko',num_threads=2);sp.run(['ffmpeg','-v','error','-y','-i',mp4,'-ac','1','-ar','16000',O+'/a.wav']);au,sr=sf.read(O+'/a.wav',dtype='float32');tr=[]
for (a,b) in tm:x=rc.create_stream();x.accept_waveform(sr,au[int(a*sr):int(b*sr)]);rc.decode_stream(x);tr.append(x.result.text)
m=dict(format='short',series='',title=J['title']+' #shorts',description=desc,tags=J['tags'],category=J.get('category','HOWTO_STYLE'),madeForKids=False,money_topic=False,thumbnails=[O+'/t9.jpg',O+'/t16.jpg'],thumb_text=J['thumb'],srt=f"{O}/{J['id']}.srt",script=' '.join(s['say'] for s in J['scenes'])+' 데일리머니',transcript=' '.join(tr),sources=J['sources'],scene_kinds=[f"screen{i}" if CD[i] else 'end' for i in range(len(CD))],text_only_scenes=sum(c is None for c in CD),music=dict(used=bool(os.environ.get('MUSIC')),license='지팍스가 프로그램으로 직접 지은 곡' if os.environ.get('MUSIC') else ''),real_person_photo=False,made_with='실제 화면을 찍어 만듦, 음성 Supertonic(AI)'+(', 첫 사진 AI 생성' if HK else ''));json.dump(m,open(O+'/meta.json','w'),ensure_ascii=False,indent=1)
print(J['id'],D,'초');print(' '.join(tr))
sys.exit(sp.run([sys.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../video100/video100.py'),mp4,'--meta',O+'/meta.json','--out',O]).returncode)
