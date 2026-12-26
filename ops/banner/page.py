import json,base64,zipfile,os,shutil,sys
L=json.load(open('list.json'));new=sum(x['new'] for x in L);n=len(L)
sp=base64.b64encode(open('sprite.webp','rb').read()).decode()
data=json.dumps(L,ensure_ascii=False).replace('<','\\u003c')
def page(local):
    return '''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>GIP 홈 배너 모음</title>
<style>
:root{color-scheme:light}*{box-sizing:border-box;min-width:0}
body{margin:0;background:#fff;color:#111;font:16px/1.45 "Pretendard","Malgun Gothic","Apple SD Gothic Neo","Noto Sans KR","Noto Sans CJK KR",sans-serif;word-break:keep-all}
header{position:sticky;top:0;z-index:2;background:#fff;border-bottom:3px solid #0F2A6B;padding:12px 16px;display:grid;gap:10px}
h1{margin:0;font-size:22px;color:#0F2A6B}h1 small{font-size:14px;color:#444;font-weight:500;margin-left:8px}
.r{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
input,select,button{font:inherit;font-size:15px;min-height:44px;border:1px solid #9aa6bd;border-radius:6px;background:#fff;color:#111;padding:0 12px}
input{flex:1 1 200px}#nm{flex:1 1 220px}button{cursor:pointer;font-weight:700}
.go{background:#D7263D;border-color:#D7263D;color:#fff}.g2{background:#0F2A6B;border-color:#0F2A6B;color:#fff}
:focus-visible{outline:3px solid #D7263D;outline-offset:2px}
output{font-weight:700;font-size:14px;flex-basis:100%}output:empty{display:none}
ul{list-style:none;margin:0;padding:12px;display:grid;grid-template-columns:repeat(auto-fill,minmax(max(250px,calc((100% - 32px)/5)),1fr));gap:8px}ul.five{grid-template-columns:repeat(5,minmax(270px,1fr));width:max(100%,1406px)}#w{overflow-x:auto}
li{position:relative;background:#fff;border:1px solid #cfd6e3;border-radius:4px}
li:hover{border-color:#0F2A6B;box-shadow:0 0 0 1px #0F2A6B}
a{display:flex;align-items:center;gap:12px;padding:8px 10px;height:100%;text-decoration:none;color:#111}
i{flex:none;width:64px;height:64px;background-image:url(data:image/webp;base64,'''+sp+''');background-size:960px 960px}
.e{display:block;padding-right:52px;color:#C81E35;font-weight:800;font-size:11px;line-height:1.25;overflow-wrap:anywhere}.k{display:block;color:#0F2A6B;font-weight:800;font-size:17px;line-height:1.25;margin:2px 0 3px}.d{display:block;font-size:13.5px;font-weight:600;line-height:1.35}
.s{position:absolute;right:4px;top:4px;min-height:32px;font-size:12px;padding:0 8px;border-color:#cfd6e3;color:#0F2A6B}
@media(max-width:560px){header{position:static}}
[hidden]{display:none!important}
</style></head><body>
<header><h1>GIP 홈 배너 모음<small>홈 '''+str(n)+'''곳, 새로 넣은 곳 '''+str(new)+'''곳. 누르면 그 홈이 열립니다.</small></h1>
<div class="r"><input id="q" type="search" placeholder="홈 이름 찾기" aria-label="홈 이름 찾기"><select id="c" aria-label="분야"><option value="">모든 분야</option><option value="new">새로 넣은 홈</option></select><button type="button" id="v" aria-pressed="false">한 줄에 5개씩 보기</button></div>
'''+('' if local else '''<form class="r" id="f"><input id="nm" aria-label="저장할 파일 이름" value="GIP 홈 배너 전체" maxlength="80"><button class="go" value="zip">전체 '''+str(n)+'''장 다른 이름으로 저장</button><button class="g2" value="png">한 장 그림으로 저장</button><output id="o" aria-live="polite"></output></form>''')+'''</header>
<div id="w"><ul id="u"></ul></div><p id="no" hidden style="padding:24px">찾는 홈이 없습니다. 다른 낱말로 찾아 보세요.</p>
<script>
const D='''+data+''',local='''+('true' if local else 'false')+''';
const u=document.getElementById('u'),q=document.getElementById('q'),c=document.getElementById('c'),o=document.getElementById('o');
const el=(t,k,x)=>{const e=document.createElement(t);if(k)e.className=k;if(x)e.textContent=x;return e};
[...new Set(D.map(x=>x.c))].forEach(t=>{const p=el('option','',t);p.value=t;c.append(p)});
let dl=null;if(!local&&window.claude)claude.use('downloads').then(d=>{dl=d}).catch(()=>{});
const clean=s=>s.replace(/[\\\\/:*?"<>|#%&{}$!'@+`=]/g,' ').replace(/\\s+/g,' ').trim();
async function save(url,name,x){if(!dl){o.textContent='아직 저장할 준비가 안 됐습니다. 잠시 뒤 다시 누르시거나 claude.ai에서 열어 주세요.';return}
 o.textContent='준비하고 있습니다.';try{const r=await fetch(url);if(!r.ok)throw 0;await dl.save({filename:name,data:x?new Blob([(await r.arrayBuffer()).slice(x.o,x.o+x.z)],{type:'image/png'}):await r.blob()});o.textContent='저장했습니다: '+name}
 catch(e){o.textContent=e&&e.code==='declined'?'저장을 취소했습니다.':'저장하지 못했습니다. 잠시 뒤 다시 눌러 주세요.'}}
for(const x of D){const l=el('li'),a=el('a'),m=el('i'),t=el('span'),k=x.i-1;a.href=x.u;a.target='_blank';a.rel='noopener';
 m.style.backgroundPosition=-(k%15*64)+'px '+-(Math.floor(k/15)*64)+'px';const e=el('span','e',x.e);e.lang='en';t.append(e,el('span','k',x.n),el('span','d',x.d));a.append(m,t);l.append(a);
 if(!local){const b=el('button','s','저장');b.type='button';b.setAttribute('aria-label',x.n+' 배너 그림 저장');b.onclick=()=>save('all.zip',clean(x.n+' 배너')+'.png',x);l.append(b)}else e.style.paddingRight='0';
 x.l=l;u.append(l)}
const go=()=>{const s=q.value.replace(/\\s/g,'').toLowerCase();let n=0;for(const x of D){const v=(!c.value||(c.value==='new'?x.new:x.c===c.value))&&(x.n+x.e+x.d).replace(/\\s/g,'').toLowerCase().includes(s);x.l.hidden=!v;n+=v}document.getElementById('no').hidden=n>0};
q.oninput=c.onchange=go;const v=document.getElementById('v');v.onclick=()=>{const f=u.classList.toggle('five');v.setAttribute('aria-pressed',f);v.textContent=f?'화면 폭에 맞춰 보기':'한 줄에 5개씩 보기'};
if(!local)document.getElementById('f').onsubmit=e=>{e.preventDefault();const z=!e.submitter||e.submitter.value!=='png';const n=(clean(document.getElementById('nm').value)||'GIP 홈 배너 전체').replace(/\\.(zip|png)$/i,'');save(z?'all.zip':'sheet.png',n+(z?'.zip':'.png'))};
</script></body></html>'''
shutil.rmtree('site',ignore_errors=True);os.makedirs('site')
open('00 배너 모음 열기.html','w').write(page(True))
shutil.copy('sheet.png','site/sheet.png')
with zipfile.ZipFile('site/all.zip','w',zipfile.ZIP_STORED) as z:
    z.write('00 배너 모음 열기.html');z.write('sheet.png','000 전체 배너 한 장.png')
    for x in L: z.write('b/'+x['f'],x['f'])
raw=open('site/all.zip','rb').read()
for e in zipfile.ZipFile('site/all.zip').infolist():
    for x in L:
        if x['f']==e.filename:
            h=e.header_offset;x['o']=h+30+int.from_bytes(raw[h+26:h+28],'little')+int.from_bytes(raw[h+28:h+30],'little');x['z']=e.file_size
            assert raw[x['o']:x['o']+4]==b'\x89PNG'
data=json.dumps(L,ensure_ascii=False).replace('<','\\u003c')
open('site/index.html','w').write(page(False))
