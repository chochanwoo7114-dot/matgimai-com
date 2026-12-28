// 유튜브 스튜디오 [언어] 화면에 번역 제목·설명·썸네일·자막을 넣는 도구.
// 1) https://studio.youtube.com/video/<영상ID>/translations 열기  2) input() 실행 → 파일 올리기(meta.json, <k>.<언어>.jpg, <k>.<언어>.srt)
// 3) 아래 전체 실행 → G.go('<영상ID>')  4) G.log, G.rows() 로 확인
const S=ms=>new Promise(r=>setTimeout(r,ms));
window.G={S,F:{},log:[],deep(r=document,o=[]){for(const e of r.querySelectorAll('*')){o.push(e);if(e.shadowRoot)G.deep(e.shadowRoot,o)}return o},vis(e){const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).visibility!=='hidden'},
btn(t){return G.deep().filter(e=>(e.tagName==='BUTTON'||e.getAttribute('role')==='button')&&G.vis(e)&&(e.innerText||e.getAttribute('aria-label')||'').trim()===t)},
opt(t){return G.deep().find(e=>e.getAttribute('role')==='option'&&(e.innerText||'').trim()===t)},
async w(f,n=80){for(let i=0;i<n;i++){const x=f();if(x&&(x.length===undefined||x.length))return x;await S(500)}return null}};
for(const f of document.getElementById('gipf').files)G.F[f.name]=f;document.getElementById('gipf').style.display='none';
G.M=JSON.parse(await G.F['meta.json'].text());
const oc=HTMLInputElement.prototype.click;HTMLInputElement.prototype.click=function(){if(this.type==='file'){G.fi=this;return}return oc.call(this)};
G.put=f=>{const d=new DataTransfer();d.items.add(f);G.fi.files=d.files;G.fi.dispatchEvent(new Event('change',{bubbles:true,composed:true}))};
G.type=(el,t)=>{el.focus();getSelection().selectAllChildren(el);document.execCommand('insertText',false,t)};
G.tb=()=>G.deep().filter(e=>e.id==='textbox'&&G.vis(e));
G.rows=()=>G.deep().filter(e=>e.tagName==='YTGN-VIDEO-TRANSLATION-ROW'&&G.vis(e)).map(e=>e.innerText.replace(/\s+/g,' ').slice(0,60));
G.row=n=>{const r=G.deep().find(e=>e.tagName==='YTGN-VIDEO-TRANSLATION-ROW'&&G.vis(e)&&(e.innerText||'').trim().startsWith(n));return r&&G.deep(r).find(e=>(e.tagName==='A'||e.tagName==='BUTTON'||e.getAttribute('role')==='button')&&(e.innerText||e.getAttribute('aria-label')||'').trim()===n)};
G.sub=async(n,f)=>{(await G.w(()=>G.row(n))).click();await S(3500);const ad=await G.w(()=>G.btn('추가'));ad[ad.length-1].click();await S(2000);(await G.w(()=>G.deep().find(e=>e.id==='choose-upload-file'&&G.vis(e)))).click();await S(2000);G.fi=null;const c=await G.w(()=>G.btn('계속'),6);if(c){c[0].click();await S(1500)}if(!G.fi)return 'no fi';G.put(G.F[f]);await S(4000);const ta=await G.w(()=>G.deep().filter(e=>e.tagName==='TEXTAREA'&&G.vis(e)&&e.value));if(!ta)return 'no ta';const s=ta[0].value.slice(0,30);G.btn('게시')[0].click();await S(6000);return s};
G.all=async(v,name,l)=>{const k=G.M[v].k,m=G.M[v][l];G.btn('언어 추가')[0].click();await S(1500);(await G.w(()=>G.opt(name))).click();await S(2500);const tb=await G.w(()=>G.tb().length===2?G.tb():null);G.type(tb[0],m.title);await S(400);G.type(tb[1],m.desc);await S(800);if(tb[0].innerText.trim()!==m.title)throw Error('제목 다름');const j=G.F[k+'.'+l+'.jpg'];if(j){G.fi=null;G.btn('추가')[0].click();await S(1500);G.put(j);await S(4000)}G.btn('업데이트')[0].click();await S(8000);await G.w(()=>G.row(name));if(G.F[k+'.'+l+'.srt'])G.log.push(await G.sub(name,k+'.'+l+'.srt'));G.log.push(name+' 끝')};
G.go=async v=>{for(const [n,l] of [['영어','en'],['일본어','ja'],['인도네시아어','id']]){if(!G.M[v][l]||G.row(n))continue;try{await G.all(v,n,l)}catch(e){G.log.push('ERR '+n+' '+e.message);break}await S(2000)}G.log.push('FIN')};
