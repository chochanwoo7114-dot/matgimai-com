# -*- coding: utf-8 -*-
"""두 사이트(보조24·주식도장) 공통 격상 모듈. 다시 실행해도 같은 결과가 나오도록 표시(upg-v1)로 감싼다."""
import json, re

FONT_LINKS = (
    '<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>'
    '<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">'
    '<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/montserrat@5.0.8/800.css">'
)

COMMON_CSS = r"""
/* upg-v1 공통: 서체·편집·접근성·인쇄 */
body{font-family:"Pretendard Variable","Pretendard","Noto Sans KR",system-ui,sans-serif;word-break:keep-all;overflow-wrap:break-word;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
h1,h2,h3{letter-spacing:-.015em;line-height:1.3;text-wrap:balance}
h1{font-size:clamp(1.6rem,1.1rem + 2.2vw,2.5rem)}
h2{font-size:clamp(1.3rem,1.05rem + 1.1vw,1.8rem)}
p,li{text-wrap:pretty}
.num,table td,input[type=number]{font-variant-numeric:tabular-nums}
.en,.brand-en{font-family:Montserrat,"Pretendard Variable",Arial,sans-serif}
:focus-visible{outline:3px solid var(--upg-focus,#2563eb);outline-offset:2px;border-radius:4px}
.upg-skip{position:absolute;left:-9999px;top:8px;z-index:9999;background:#111;color:#fff;padding:10px 14px;border-radius:8px;text-decoration:none}
.upg-skip:focus{left:8px}
#upg-progress{position:fixed;top:0;left:0;height:3px;width:0;background:var(--upg-accent);z-index:9998;transition:width .1s linear}
#upg-top{position:fixed;right:16px;bottom:84px;z-index:900;width:44px;height:44px;border-radius:50%;border:1px solid var(--line,#ddd);background:#fff;color:#111;font-size:20px;cursor:pointer;box-shadow:0 4px 14px rgba(0,0,0,.12);display:none}
#upg-top.on{display:block}
:target,section[id],[id^=upg-i]{scroll-margin-top:120px}
.upg-sec{padding:44px 0;border-top:1px solid var(--line,#e5e7eb)}
.upg-sec h2{margin:0 0 6px}
.upg-lead{color:var(--muted,#5a6570);margin:0 0 18px}
.upg-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}
.upg-card{background:var(--card,#fff);border:1px solid var(--line,#e5e7eb);border-radius:14px;padding:18px}
.upg-card h3{margin:0 0 6px;font-size:1.05rem}
.upg-card p{margin:0;color:var(--muted,#5a6570);font-size:.95rem}
.upg-btn{display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:0 16px;border-radius:10px;border:1px solid var(--upg-accent);background:var(--upg-accent);color:#fff;font-weight:700;font-size:.95rem;cursor:pointer;text-decoration:none}
.upg-btn.ghost{background:transparent;color:var(--upg-accent)}
.upg-in{min-height:44px;padding:0 12px;border:1px solid var(--line,#cfd6dd);border-radius:10px;font:inherit;background:#fff;color:inherit;width:100%}
.upg-row{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
.upg-chip{min-height:36px;padding:0 14px;border-radius:999px;border:1px solid var(--line,#cfd6dd);background:#fff;cursor:pointer;font:inherit;font-size:.9rem}
.upg-chip[aria-pressed=true]{background:var(--upg-accent);border-color:var(--upg-accent);color:#fff}
.upg-faq details{border:1px solid var(--line,#e5e7eb);border-radius:12px;padding:12px 16px;background:var(--card,#fff);margin-bottom:10px}
.upg-faq summary{font-weight:700;cursor:pointer;list-style:none}
.upg-faq summary::-webkit-details-marker{display:none}
.upg-faq summary::before{content:"Q. ";color:var(--upg-accent)}
.upg-faq details p{margin:10px 0 0;color:var(--muted,#5a6570)}
.upg-note{font-size:.88rem;color:var(--muted,#5a6570)}
.upg-share{display:flex;gap:8px;flex-wrap:wrap}
#upg-bar{position:fixed;left:0;right:0;bottom:0;z-index:890;display:none;gap:8px;padding:10px 12px calc(10px + env(safe-area-inset-bottom));background:rgba(255,255,255,.96);border-top:1px solid var(--line,#e5e7eb);backdrop-filter:blur(6px)}
#upg-bar a{flex:1;justify-content:center}
@media (max-width:720px){#upg-bar{display:flex}body{padding-bottom:72px}}
.upg-hl{animation:upghl 2.2s ease}
@keyframes upghl{0%{background:#fff3a3}100%{background:transparent}}
@media (max-width:720px){main table{display:block;max-width:100%;overflow-x:auto;-webkit-overflow-scrolling:touch}}
.upg-toast{position:fixed;left:50%;bottom:96px;transform:translateX(-50%);background:#111;color:#fff;padding:10px 16px;border-radius:10px;z-index:9999;font-size:.92rem}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
@media print{#upg-top,#upg-bar,#upg-progress,.upg-share,#gbr,.gbw-row,[id^=gip-banners]{display:none!important}body{padding:0}a{color:#000}}
"""

COMMON_JS = r"""
(function(){
 var bar=document.getElementById('upg-progress'),top=document.getElementById('upg-top');
 function onS(){var h=document.documentElement,m=h.scrollHeight-h.clientHeight,y=h.scrollTop||document.body.scrollTop;if(bar)bar.style.width=(m>0?y/m*100:0)+'%';if(top)top.classList.toggle('on',y>600)}
 window.addEventListener('scroll',onS,{passive:true});onS();
 if(top)top.addEventListener('click',function(){window.scrollTo({top:0,behavior:'smooth'})});
 window.upgToast=function(t){var d=document.createElement('div');d.className='upg-toast';d.setAttribute('role','status');d.textContent=t;document.body.appendChild(d);setTimeout(function(){d.remove()},2200)};
 window.upgCopy=function(t,msg){function ok(){upgToast(msg||'복사했습니다')}
  if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).then(ok,function(){fb()})}else fb();
  function fb(){var a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();try{document.execCommand('copy');ok()}catch(e){upgToast('복사하지 못했습니다. 직접 선택해 복사해 주세요')}a.remove()}};
 window.upgStore={get:function(k,d){try{var v=localStorage.getItem(k);return v?JSON.parse(v):d}catch(e){return d}},set:function(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
 document.querySelectorAll('[data-upg-share]').forEach(function(b){b.addEventListener('click',function(){
  var u=b.getAttribute('data-upg-share'),t=document.title;
  if(b.dataset.kind==='native'&&navigator.share){navigator.share({title:t,url:u}).catch(function(){})}else upgCopy(u,'주소를 복사했습니다');
 })});
 document.querySelectorAll('a[target=_blank]').forEach(function(a){var r=(a.getAttribute('rel')||'');if(r.indexOf('noopener')<0)a.setAttribute('rel',(r+' noopener').trim())});
})();
"""

def esc(s):
    return (s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('"','&quot;'))

def head_block(cfg):
    ld = [
        {"@context":"https://schema.org","@type":"WebSite","name":cfg['name'],"alternateName":cfg['alt'],"url":cfg['url'],"inLanguage":"ko-KR","description":cfg['desc']},
        {"@context":"https://schema.org","@type":"Organization","name":"지팍스(GIPAX)","url":cfg['url'],"telephone":"+82-2-783-3114",
         "address":{"@type":"PostalAddress","streetAddress":"강남대로92길 31 6층 107","addressLocality":"서울특별시 강남구","addressCountry":"KR"}},
        {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in cfg['faq']]},
    ]
    return ('<!--upg-v1-head-->'
        f'<link rel="canonical" href="{cfg["url"]}">'
        '<meta name="robots" content="index,follow,max-image-preview:large">'
        f'<meta property="og:type" content="website"><meta property="og:site_name" content="{esc(cfg["name"])}">'
        f'<meta property="og:title" content="{esc(cfg["title"])}"><meta property="og:description" content="{esc(cfg["desc"])}">'
        f'<meta property="og:url" content="{cfg["url"]}"><meta property="og:image" content="{cfg["url"]}og.png">'
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:locale" content="ko_KR">'
        f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(cfg["title"])}">'
        f'<meta name="twitter:description" content="{esc(cfg["desc"])}"><meta name="twitter:image" content="{cfg["url"]}og.png">'
        '<link rel="apple-touch-icon" href="' + cfg['touch'] + '">'
        + FONT_LINKS +
        '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'
        '<style id="upg-css">:root{--upg-accent:' + cfg['accent'] + ';--upg-focus:' + cfg['focus'] + '}' + COMMON_CSS + cfg.get('css','') + '</style>'
        '<!--/upg-v1-head-->')

def faq_html(faq):
    return ''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q,a in faq)

def share_html(url):
    return (f'<div class="upg-share" aria-label="이 페이지 공유"><button class="upg-btn ghost" type="button" data-upg-share="{url}" data-kind="native">공유하기</button>'
            f'<button class="upg-btn ghost" type="button" data-upg-share="{url}">주소 복사</button></div>')

def strip_old(s):
    s = re.sub(r'<!--upg-v1-head-->.*?<!--/upg-v1-head-->', '', s, flags=re.S)
    s = re.sub(r'<!--upg-v1-top-->.*?<!--/upg-v1-top-->', '', s, flags=re.S)
    s = re.sub(r'<!--upg-v1-body-->.*?<!--/upg-v1-body-->', '', s, flags=re.S)
    s = re.sub(r'<!--upg-v1-js-->.*?<!--/upg-v1-js-->', '', s, flags=re.S)
    return s

def apply(s, cfg, sections_html, site_js, bar_html):
    s = strip_old(s)
    if '<html lang="ko"' not in s:
        s = re.sub(r'<html(?![^>]*lang=)', '<html lang="ko"', s, count=1)
    # 제목·설명
    s = re.sub(r'<title>.*?</title>', f'<title>{esc(cfg["title"])}</title>', s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(cfg["desc"])}">', s, count=1)
    s = s.replace('</head>', head_block(cfg) + '</head>', 1)
    s = s.replace('<body>', '<body><!--upg-v1-top--><a class="upg-skip" href="#main">본문으로 바로가기</a><div id="upg-progress" aria-hidden="true"></div><!--/upg-v1-top-->', 1)
    # 본문 시작점 id
    if 'id="main"' not in s:
        s = s.replace('<main', '<main id="main" tabindex="-1"', 1)
    body = ('<!--upg-v1-body-->' + sections_html +
            '<button id="upg-top" type="button" aria-label="맨 위로">↑</button>' + bar_html + '<!--/upg-v1-body-->')
    # 패밀리 배너 앞(본문 끝)에 넣는다
    i = s.find('<section id="gip-banners-1"')
    if i < 0: i = s.find('<footer')
    s = s[:i] + body + s[i:]
    j = s.rfind('</body>')
    s = s[:j] + '<!--upg-v1-js--><script>' + COMMON_JS + site_js + '</script><!--/upg-v1-js-->' + s[j:]
    return s
