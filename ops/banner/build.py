from data import A
import base64,io,os,json,html,zipfile,re,shutil,subprocess
from PIL import Image
import numpy as np
from playwright.sync_api import sync_playwright
N='#0F2A6B';R='#D7263D';Y='#F2B632';T='#14807A'
def sv(b): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="400" height="400" fill="none" stroke-linejoin="round" stroke-linecap="round">{b}</svg>'
p=lambda d,c,w=14,f='none':f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="{f}"/>'
r=lambda x,y,w,h,f,q=8:f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{q}" fill="{f}"/>'
c=lambda x,y,q,f:f'<circle cx="{x}" cy="{y}" r="{q}" fill="{f}"/>'
DR=dict(
global_=p('M100 22a78 78 0 1 0 .1 0M22 100H178M100 22C55 65 55 135 100 178C145 135 145 65 100 22',N,12)+c(146,56,24,R),
aitools=r(36,20,128,160,N,18)+r(54,38,92,34,'#fff',6)+''.join(r(54+34*i,88+28*j,24,18,Y if (i,j)==(2,2) else '#fff',4) for i in range(3) for j in range(3)),
biz=r(30,64,140,110,T,14)+p('M74 62V40H126V62',N,12)+r(30,104,140,12,'#fff',0)+r(86,94,28,32,Y,6),
buy=r(40,28,120,152,N,14)+r(72,16,56,28,Y,8)+p('M66 104L90 128L136 78','#fff',16),
ideas=p('M100 22a56 56 0 0 0-32 102c8 7 10 14 10 24h44c0-10 2-17 10-24a56 56 0 0 0-32-102Z',Y,1,Y)+r(76,154,48,12,N,5)+r(84,170,32,12,N,5)+p('M100 128V86M82 78L100 92L118 78',N,8),
brief=r(26,34,148,132,'#22409a',12)+r(42,50,116,20,'#fff',3)+r(42,82,50,66,Y,3)+''.join(r(104,84+22*i,54,10,'#fff',3) for i in range(3)),
branch=p('M100 182C60 134 42 108 42 80a58 58 0 0 1 116 0c0 28-18 54-58 102Z',R,1,R)+c(100,80,26,'#fff')+c(100,80,12,N),
partner=c(66,62,28,N)+c(134,62,28,R)+p('M22 164c0-36 18-56 44-56s44 20 44 56Z',N,1,N)+p('M118 164c0-26-6-38-14-48c8-6 18-8 30-8c26 0 44 20 44 56Z',R,1,R),
salim=p('M40 84H160L146 172H54Z','#2FA37A',1,'#2FA37A')+p('M62 84C62 34 138 34 138 84',N,12)+''.join(p(f'M{76+24*i} 104V152','#fff',8) for i in range(3)),
jip=p('M24 98L100 32L176 98',N,18)+p('M46 104V170H154V104L100 56Z',Y,1,Y)+r(84,120,32,50,N,4),
local=p('M24 40H132V112H74L46 138V112H24Z',N,1,N)+p('M92 88H178V148H160V172L134 148H92Z',R,1,R)+p('M50 66H106M50 86H80','#fff',9),
music=c(62,146,28,N)+c(146,128,28,R)+p('M84 146V46L168 28V128',N,13))
DR['global']=DR['global_']
os.makedirs('m',exist_ok=True)
def norm(im,box=300):
    im=im.convert('RGBA');bg=Image.new('RGBA',im.size,'white');bg.alpha_composite(im);g=bg.convert('RGB')
    a=np.asarray(g).astype(int);m=(abs(a-255).sum(2)>36);ys,xs=np.where(m)
    g=g.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1));k=min(box/g.width,box/g.height)
    g=g.resize((max(1,round(g.width*k)),max(1,round(g.height*k))),Image.LANCZOS)
    o=Image.new('RGB',(box,box),'white');o.paste(g,((box-g.width)//2,(box-g.height)//2));return o
esc=html.escape
CSS='''*{box-sizing:border-box}body{margin:0;background:#fff;word-break:keep-all;font-family:"Noto Sans CJK KR"}
.b{width:1500px;height:300px;background:#fff;border:3px solid #cfd6e3;display:flex;align-items:center;gap:42px;padding:0 40px 0 36px;overflow:hidden}
.b img{width:240px;height:240px;flex:none}.t{min-width:0;flex:1}.e{color:#D7263D;font-weight:900;font-size:38px;line-height:1.15;letter-spacing:.01em}.k{color:#0F2A6B;font-weight:900;font-size:82px;line-height:1.14;letter-spacing:-.03em;margin:2px 0 6px}.d{color:#111;font-weight:700;font-size:46px;line-height:1.35}'''
bad=re.compile(r'[\\/:*?"<>|]')
for i,x in enumerate(A,1):
    x['i']=i;x['f']=f"{i:03d} {bad.sub(' ',x['n'])}.png"
shutil.rmtree('b',ignore_errors=True);os.makedirs('b')
with sync_playwright() as pw:
    br=pw.chromium.launch();pg=br.new_page(viewport=dict(width=1500,height=300))
    for x in A:
        pg.set_viewport_size(dict(width=1500,height=420));s=x['src'];o=f"m/{x['i']:03d}.png"
        if s.startswith('draw') or s.endswith('.svg'):
            t=sv(DR[s[5:]]) if s.startswith('draw') else open(s).read()
            b=base64.b64encode(t.encode()).decode()
            pg.set_content(f'<body style="margin:0;background:#fff"><img src="data:image/svg+xml;base64,{b}" style="width:400px;height:400px;object-fit:contain">');pg.wait_for_timeout(60)
            im=Image.open(io.BytesIO(pg.screenshot(clip=dict(x=0,y=0,width=400,height=400))))
        else: im=Image.open(s)
        norm(im).save(o)
    pg.set_viewport_size(dict(width=1500,height=300))
    for x in A:
        b=base64.b64encode(open(f"m/{x['i']:03d}.png",'rb').read()).decode()
        pg.set_content(f'<style>{CSS}</style><div class="b"><img src="data:image/png;base64,{b}"><div class="t"><div class="e">{esc(x["e"])}</div><div class="k">{esc(x["n"])}</div><div class="d">{esc(x["d"])}</div></div></div>')
        r_=pg.evaluate('''async()=>{await document.fonts.ready;const k=document.querySelector('.k'),e=document.querySelector('.e'),d=document.querySelector('.d'),t=document.querySelector('.t');
        const L=q=>Math.round(q.getBoundingClientRect().height/parseFloat(getComputedStyle(q).lineHeight));
        const one=(q,s,m)=>{while((L(q)>1||q.scrollWidth>t.clientWidth)&&s>m){s-=2;q.style.fontSize=s+'px'}return L(q)};
        const a=[one(e,38,30),one(k,82,60),one(d,46,40)];return [a,t.getBoundingClientRect().height,t.scrollWidth-t.clientWidth]}''')
        if r_[1]>285 or r_[2]>0 or max(r_[0])>1: print('!!',x['n'],r_)
        Image.open(io.BytesIO(pg.screenshot())).convert('RGB').save('b/'+x['f'])
    br.close()
# 한 장
W=Image.new('RGB',(5*770+20,-(-len(A)//5)*170+20),'white')
for x in A:
    k=x['i']-1;W.paste(Image.open('b/'+x['f']).convert('RGB').resize((750,150),Image.LANCZOS),(20+k%5*770,20+k//5*170))
W.save('sheet.png')
# 마크 묶음
S=Image.new('RGB',(15*150,15*150),'white')
for x in A:
    k=x['i']-1;S.paste(Image.open(f"m/{x['i']:03d}.png").resize((150,150),Image.LANCZOS),(k%15*150,k//15*150))
S.save('sprite.webp',quality=88,method=6)
json.dump([{k:x[k] for k in('i','c','n','e','d','u','f')}|{'new':x.get('new',0)} for x in A],open('list.json','w'),ensure_ascii=False)
