"""GIP 추천 파트너 블록(2026-12-11).

카카오톡 선물하기 '큐레이터'(2026-10-13 출시)의 강점을 GIP 24개 홈에 옮긴 블록.
- 누구나 추천인 코드 하나로 상품별 추천 링크를 만든다.
- 카카오톡·블로그·유튜브에 붙여 넣을 공유 문구를 바로 만든다.
- 링크로 들어온 방문은 24시간 동안 추천 실적 후보로 기억하고, 예약 센터 링크에 추천인 코드를 붙여 넘긴다.
- 보상률은 지어내지 않는다: '상품별로 결제 개통 때 공지'.
교차 추천 띠(<!--gip-cross-->)가 있는 상품 페이지에만, 그 바로 앞에 넣는다. 다시 실행해도 같은 결과(멱등).
"""
import re

CSS = (
    '.gcu{padding:clamp(28px,4vw,48px) max(5vw,16px)}'
    '.gcu-in{max-width:1180px;margin:0 auto;border:1px solid rgba(127,127,127,.28);border-radius:16px;'
    'padding:clamp(18px,2.6vw,30px);background:rgba(127,127,127,.05)}'
    '.gcu-k{font-size:12.5px;font-weight:700;letter-spacing:.12em;opacity:.75;margin:0 0 6px}'
    '.gcu h2{margin:0 0 8px;font-size:clamp(22px,2.6vw,30px);line-height:1.25}'
    '.gcu p{margin:0 0 12px;max-width:68ch;line-height:1.65}'
    '.gcu-g{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:clamp(16px,3vw,36px);margin-top:14px}'
    '.gcu ol{margin:0;padding-left:1.3em;display:grid;gap:10px;align-content:start;line-height:1.55}'
    '.gcu-f{display:grid;gap:10px}'
    '.gcu-f label{display:grid;gap:5px;font-size:14px;opacity:.85}'
    '.gcu-f input,.gcu-f textarea{font:inherit;font-size:16px;min-height:46px;border:1px solid rgba(127,127,127,.4);'
    'border-radius:8px;padding:8px 12px;background:transparent;color:inherit;width:100%;box-sizing:border-box}'
    '.gcu-f textarea{min-height:96px;resize:vertical}'
    '.gcu-b{display:flex;flex-wrap:wrap;gap:8px}'
    '.gcu-b button{font:inherit;font-size:15px;font-weight:700;min-height:46px;padding:0 18px;border-radius:10px;'
    'border:1.5px solid currentColor;background:transparent;color:inherit;cursor:pointer}'
    '.gcu-b button.p{background:#FEE500;color:#191919;border-color:#FEE500}'
    '.gcu-m{min-height:1.4em;font-size:14px;opacity:.85}'
    '.gcu-r{list-style:none;padding:0;margin:14px 0 0;display:flex;flex-wrap:wrap;gap:6px 18px;font-size:13.5px;opacity:.8}'
    '.gcu-r li::before{content:"·";margin-right:6px}'
    '.gcu-in-ref{display:none;margin:0 0 14px;padding:10px 14px;border-radius:10px;background:rgba(254,229,0,.22);font-size:15px}'
    '.gcu-in-ref.on{display:block}'
    '@media(max-width:820px){.gcu-g{grid-template-columns:minmax(0,1fr)}}'
)

HTML = (
    '<section class="gcu" id="gip-curator" aria-labelledby="gcu-h"><div class="gcu-in">'
    '<div class="gcu-in-ref" id="gcu-came" role="status"></div>'
    '<p class="gcu-k">GIP 추천 파트너</p>'
    '<h2 id="gcu-h">좋았던 상품, 카카오톡으로 소개하고 함께 키워요</h2>'
    '<p>누구나 추천인 코드 하나로 이 상품의 추천 링크를 만들 수 있습니다. 링크를 카카오톡 대화방, 블로그, 유튜브 설명란에 붙여 넣으면 됩니다.</p>'
    '<div class="gcu-g"><ol>'
    '<li>추천인 코드를 정합니다. 이름이나 별명처럼 기억하기 쉬운 말이면 됩니다.</li>'
    '<li>추천 링크와 공유 문구를 만들어 카카오톡·블로그·유튜브에 붙여 넣습니다.</li>'
    '<li>링크로 들어온 분이 24시간 안에 예약·구매를 확정하면 추천 실적으로 인정됩니다.</li>'
    '</ol><div class="gcu-f">'
    '<label for="gcu-code">내 추천인 코드(한글·영문·숫자 2~12자)</label>'
    '<input id="gcu-code" maxlength="12" autocomplete="off" placeholder="예: 영순맘, minsu77">'
    '<div class="gcu-b"><button class="p" type="button" id="gcu-share">카카오톡으로 공유</button>'
    '<button type="button" id="gcu-copy">링크 복사</button></div>'
    '<label for="gcu-text">공유 문구(고쳐 써도 됩니다)</label>'
    '<textarea id="gcu-text" readonly></textarea>'
    '<div class="gcu-m" id="gcu-msg" role="status"></div>'
    '</div></div>'
    '<ul class="gcu-r"><li>실적 인정: 링크 접속 후 24시간 안에 예약·구매 확정</li><li>취소·환불·본인 구매는 제외</li>'
    '<li>수익 보장·투자 권유 같은 과장 홍보 금지</li><li>보상 기준은 상품별로 결제 개통(2026-12-15) 때 공지</li>'
    '<li>내 실적 확인 화면은 결제 개통 후 제공</li></ul>'
    '</div></section>'
)

JS = r'''(()=>{if(window.__gcu)return;window.__gcu=1;
const $=i=>document.getElementById(i),DAY=864e5,KEY='gip-ref';
const ok=c=>/^[0-9A-Za-z가-힣_-]{2,12}$/.test(c);
const name=(document.title||'').split(/\s[—|·-]\s|\s\|\s/)[0].trim()||'이 상품';
const base=location.origin&&location.origin!=='null'?location.origin+location.pathname:location.href.split(/[?#]/)[0];
let came=null;
try{const q=new URLSearchParams(location.search).get('ref');if(q&&ok(q)){localStorage.setItem(KEY,JSON.stringify({ref:q,t:Date.now()}))}
const s=JSON.parse(localStorage.getItem(KEY)||'null');if(s&&ok(s.ref)&&Date.now()-s.t<DAY)came=s.ref;else localStorage.removeItem(KEY)}catch(e){}
window.__gipRef=came;
if(came){const b=$('gcu-came');if(b){b.textContent=`추천인 '${came}'님의 소개로 오셨습니다. 예약·문의 때 추천인 코드를 말씀해 주세요(24시간 유효).`;b.classList.add('on')}
const tag=()=>document.querySelectorAll('a[href*="gip-reserve"]').forEach(a=>{try{const u=new URL(a.href,location.href);if(!u.searchParams.get('ref')){u.searchParams.set('ref',came);a.href=u.toString()}}catch(e){}});
tag();if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',tag);window.addEventListener('load',tag);document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a[href*="gip-reserve"]');if(a)tag()},true)}
const code=$('gcu-code'),txt=$('gcu-text'),msg=$('gcu-msg');
try{const mine=localStorage.getItem('gip-my-ref');if(mine&&ok(mine))code.value=mine}catch(e){}
const link=()=>{const c=code.value.trim();return ok(c)?base+'?ref='+encodeURIComponent(c):''};
const draw=()=>{const l=link();txt.value=l?`[추천] ${name}\n제가 직접 보고 좋아서 소개합니다. 무료로 먼저 둘러볼 수 있어요.\n${l}`:'';msg.textContent=code.value.trim()&&!l?'추천인 코드는 한글·영문·숫자 2~12자로 정해 주세요.':''};
code.addEventListener('input',()=>{draw();try{if(ok(code.value.trim()))localStorage.setItem('gip-my-ref',code.value.trim())}catch(e){}});
const copy=async t=>{try{await navigator.clipboard.writeText(t);return true}catch(e){try{txt.removeAttribute('readonly');txt.select();const r=document.execCommand('copy');txt.setAttribute('readonly','');return r}catch(e2){return false}}};
$('gcu-copy').addEventListener('click',async()=>{const l=link();if(!l){msg.textContent='먼저 추천인 코드를 정해 주세요.';code.focus();return}msg.textContent=await copy(l)?'추천 링크를 복사했습니다. 카카오톡 대화방에 붙여 넣으세요.':'복사가 막혀 있습니다. 공유 문구 칸을 길게 눌러 복사해 주세요.'});
$('gcu-share').addEventListener('click',async()=>{const l=link();if(!l){msg.textContent='먼저 추천인 코드를 정해 주세요.';code.focus();return}
if(navigator.share){try{await navigator.share({title:name,text:txt.value.replace(l,'').trim(),url:l});msg.textContent='공유 창을 열었습니다. 카카오톡을 고르세요.';return}catch(e){if(e&&e.name==='AbortError')return}}
msg.textContent=await copy(txt.value)?'공유 문구를 복사했습니다. 카카오톡 대화방에 붙여 넣으세요.':'복사가 막혀 있습니다. 공유 문구 칸을 길게 눌러 복사해 주세요.'});
draw();})();'''


def add_curator(s):
    s = re.sub(r'<!--gip-curator-->.*?<!--/gip-curator-->', '', s, flags=re.S)
    if re.search(r'<link rel="canonical" href="[^"]*(kidsmoneyai|fingame)', s):
        return s  # 어린이 대상 사이트에는 추천 보상 블록을 넣지 않는다
    b = ('<!--gip-curator--><style id="gcu-css">' + CSS + '</style>' + HTML
         + '<script id="gcu-js">' + JS + '</script><!--/gip-curator-->')
    i = s.find('<!--gip-cross-->')
    if i >= 0:
        return s[:i] + b + s[i:]
    if re.search(r'<link rel="canonical" href="[^"]*gip-reserve', s):  # 예약 센터: 추천인 코드를 받는 곳
        for mark in ('<!--gip-fambanner-->', '<section id="gip-fambanner"', '<footer'):
            j = s.find(mark)
            if j >= 0:
                return s[:j] + b + s[j:]
    return s
