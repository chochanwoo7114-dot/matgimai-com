/* GIP top5 rolling box v2 — 5개 핵심 섹션을 본문 맨 위 큰 상자 하나에 모아 탭+자동 롤링(왼쪽으로 밀려 넘어감). 2026-12-07 */
(function(){
  var C = window.GIP_TOP5; if (!C) return;
  var tries = 0;
  function ready(){
    var ok = C.items.every(function(it){ return it.html || document.getElementById(it.id); });
    var anchor = document.querySelector(C.after || C.before);
    if (ok && anchor) return build(anchor);
    if (++tries < 80) setTimeout(ready, 150);
  }
  function build(anchor){
    if (document.getElementById('gip-top5')) return;
    var first = !window.__t5built; window.__t5built = true;
    if (C.clone && !document.getElementById('t5-hide')) { var hs = document.createElement('style'); hs.id = 't5-hide'; hs.textContent = C.items.filter(function(it){ return !it.html; }).map(function(it){ return '#' + it.id; }).join(',') + '{display:none!important}'; document.head.appendChild(hs); }
    var css = document.createElement('style');
    css.textContent = '#gip-top5{max-width:1180px;margin:28px auto 8px;padding:0 max(16px,3vw)}'+
    '#gip-top5 .t5-box{border:1px solid color-mix(in srgb,currentColor 14%,transparent);border-radius:18px;background:color-mix(in srgb,var(--paper,#fff) 94%,var(--brand,#2b5cff) 6%);overflow:hidden;box-shadow:0 6px 24px rgba(0,0,0,.06)}'+
    '#gip-top5 .t5-bar{display:flex;gap:6px;flex-wrap:wrap;align-items:center;padding:12px 14px;border-bottom:1px solid color-mix(in srgb,currentColor 10%,transparent)}'+
    '#gip-top5 .t5-tab{flex:1 1 150px;min-height:44px;border:0;border-radius:10px;padding:8px 10px;font:700 14px/1.25 var(--font-body,inherit);background:transparent;color:inherit;cursor:pointer;position:relative;overflow:hidden;text-align:center}'+
    '#gip-top5 .t5-tab[aria-selected=true]{background:var(--brand,#2b5cff);color:#fff}'+
    '#gip-top5 .t5-tab .t5-prog{position:absolute;left:0;bottom:0;height:3px;width:0;background:rgba(255,255,255,.85)}'+
    '#gip-top5 .t5-tab[aria-selected=true] .t5-prog.run{animation:t5p var(--t5ms) linear forwards}@keyframes t5p{to{width:100%}}'+
    '#gip-top5 .t5-ctl{display:flex;gap:6px;margin-left:auto}#gip-top5 .t5-ctl button{width:40px;height:40px;border-radius:50%;border:1px solid color-mix(in srgb,currentColor 25%,transparent);background:transparent;color:inherit;cursor:pointer;font-size:16px}'+
    '#gip-top5 .t5-panel{padding:4px 0 8px;max-height:760px;overflow-y:auto;overscroll-behavior:contain}#gip-top5 .t5-panel[hidden]{display:none}#gip-top5 .t5-panel>section{margin:0!important;padding-top:24px!important;padding-bottom:24px!important;border:0!important;background:transparent!important}'+
    '#gip-top5 .t5-box{position:relative}#gip-top5 .t5-stage{position:relative;overflow:hidden}#gip-top5 .t5-panel.in{animation:t5inR .55s cubic-bezier(.22,.7,.2,1)}#gip-top5 .t5-panel.in.rev{animation-name:t5inL}#gip-top5 .t5-panel.out{position:absolute;left:0;right:0;top:0;animation:t5outL .55s cubic-bezier(.22,.7,.2,1) forwards;pointer-events:none}#gip-top5 .t5-panel.out.rev{animation-name:t5outR}@keyframes t5inR{from{transform:translateX(100%)}to{transform:none}}@keyframes t5inL{from{transform:translateX(-100%)}to{transform:none}}@keyframes t5outL{to{transform:translateX(-100%)}}@keyframes t5outR{to{transform:translateX(100%)}}'+
    '#gip-top5 .t5-own{padding:22px clamp(16px,3vw,32px)}#gip-top5 .t5-own h2{margin:0 0 6px;font:800 clamp(20px,2.6vw,28px)/1.3 var(--font-display,inherit)}#gip-top5 .t5-own .t5-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-top:14px}#gip-top5 .t5-own .t5-card{border-radius:12px;padding:14px;background:color-mix(in srgb,var(--paper,#fff) 85%,var(--brand,#2b5cff) 15%)}#gip-top5 .t5-own .t5-card b{display:block;margin-bottom:4px}'+
    '@media (prefers-reduced-motion:reduce){#gip-top5 .t5-panel.in,#gip-top5 .t5-panel.out{animation:none}#gip-top5 .t5-panel.out{display:none}#gip-top5 .t5-prog{display:none}}';
    if (first) document.head.appendChild(css);
    var wrap = document.createElement('section'); wrap.id = 'gip-top5'; wrap.setAttribute('aria-label', '한눈에 보기 — 핵심 5가지');
    var box = document.createElement('div'); box.className = 't5-box';
    var bar = document.createElement('div'); bar.className = 't5-bar'; var tl = document.createElement('div'); tl.className = 't5-tl'; tl.setAttribute('role', 'tablist'); tl.setAttribute('aria-label', '핵심 5가지'); tl.style.display = 'contents'; bar.appendChild(tl);
    var tabs = [], panels = [];
    C.items.forEach(function(it, i){
      var b = document.createElement('button'); b.type = 'button'; b.className = 't5-tab'; b.setAttribute('role', 'tab');
      b.id = 't5-tab-' + i; b.setAttribute('aria-controls', 't5-p-' + i); b.innerHTML = it.label + '<span class="t5-prog"></span>';
      b.addEventListener('click', function(){ go(i, true); }); tl.appendChild(b); tabs.push(b);
      var p = document.createElement('div'); p.className = 't5-panel'; p.id = 't5-p-' + i; p.setAttribute('role', 'tabpanel'); p.setAttribute('aria-labelledby', b.id);
      if (it.html) { p.innerHTML = '<div class="t5-own">' + it.html + '</div>'; if (it.id) p.firstChild.id = it.id; }
      else if (C.clone) { var cl = document.getElementById(it.id).cloneNode(true); cl.removeAttribute('id'); cl.style.display = 'block'; p.appendChild(cl); }
      else p.appendChild(document.getElementById(it.id));
      panels.push(p);
    });
    var ctl = document.createElement('div'); ctl.className = 't5-ctl';
    ctl.innerHTML = '<button type="button" aria-label="이전">‹</button><button type="button" aria-label="자동 넘김 멈춤">❚❚</button><button type="button" aria-label="다음">›</button>';
    bar.appendChild(ctl); box.appendChild(bar); var stage = document.createElement('div'); stage.className = 't5-stage'; panels.forEach(function(p){ stage.appendChild(p); }); box.appendChild(stage); wrap.appendChild(box);
    anchor.parentNode.insertBefore(wrap, C.before ? anchor : anchor.nextSibling);
    if (C.top !== false) { var host = wrap.parentNode, firstEl = host.firstElementChild; function skip(el){ if (/^(SCRIPT|STYLE|LINK|TEMPLATE|HEADER|NAV|NOSCRIPT)$/.test(el.tagName) || el.getAttribute('role') === 'banner' || /skip/.test(el.className || '') || el.offsetHeight === 0) return true; var ps = getComputedStyle(el).position; return ps === 'fixed' || ps === 'sticky'; }
      while (firstEl && firstEl !== wrap && skip(firstEl)) firstEl = firstEl.nextElementSibling; if (firstEl && firstEl !== wrap) host.insertBefore(wrap, firstEl); wrap.style.marginTop = '16px'; }
    var ms = C.ms || 8000, cur = 0, timer = null, paused = false, hover = false, visible = false;
    wrap.style.setProperty('--t5ms', ms + 'ms');
    var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    var started = false;
    function go(i, user){
      var prev = cur, n = panels.length, nx = (i + n) % n;
      var back = (i < cur && !(cur === n - 1 && nx === 0)) || (cur === 0 && i < 0);
      cur = nx;
      tabs.forEach(function(t, k){ t.setAttribute('aria-selected', k === cur ? 'true' : 'false'); t.tabIndex = k === cur ? 0 : -1; var pr = t.querySelector('.t5-prog'); pr.classList.remove('run'); void pr.offsetWidth; });
      panels.forEach(function(p, k){ p.classList.remove('in', 'out', 'rev'); p.hidden = k !== cur; });
      if (started && prev !== cur) {
        var po = panels[prev], pn = panels[cur]; po.hidden = false; void pn.offsetWidth;
        po.classList.add('out'); pn.classList.add('in'); if (back) { po.classList.add('rev'); pn.classList.add('rev'); }
        setTimeout(function(){ if (cur !== prev) { po.classList.remove('out', 'rev'); po.hidden = true; } }, 560);
      }
      started = true;
      if (user) { paused = true; ctl.children[1].textContent = '▶'; ctl.children[1].setAttribute('aria-label', '자동 넘김 시작'); }
      sched();
    }
    function sched(){
      clearTimeout(timer);
      var run = !paused && !hover && visible && !reduce;
      var pr = tabs[cur].querySelector('.t5-prog'); pr.classList.toggle('run', run);
      if (run) timer = setTimeout(function(){ go(cur + 1); }, ms);
    }
    ctl.children[0].onclick = function(){ go(cur - 1, true); };
    ctl.children[2].onclick = function(){ go(cur + 1, true); };
    ctl.children[1].onclick = function(){ paused = !paused; this.textContent = paused ? '▶' : '❚❚'; this.setAttribute('aria-label', paused ? '자동 넘김 시작' : '자동 넘김 멈춤'); sched(); };
    box.addEventListener('mouseenter', function(){ hover = true; sched(); });
    box.addEventListener('mouseleave', function(){ hover = false; sched(); });
    box.addEventListener('focusin', function(){ hover = true; sched(); });
    box.addEventListener('focusout', function(){ hover = false; sched(); });
    bar.addEventListener('keydown', function(e){ if (e.key === 'ArrowRight') { go(cur + 1, true); tabs[cur].focus(); } if (e.key === 'ArrowLeft') { go(cur - 1, true); tabs[cur].focus(); } });
    if ('IntersectionObserver' in window) new IntersectionObserver(function(es){ visible = es[0].isIntersecting; sched(); }, { threshold: .25 }).observe(wrap); else visible = true;
    function fromHash(){ var h = location.hash.slice(1); if (!h) return; C.items.forEach(function(it, i){ if (it.id === h) { go(i, true); setTimeout(function(){ wrap.scrollIntoView({ block: 'start' }); }, 30); } }); }
    if (first) { window.addEventListener('hashchange', function(){ window.__t5hash && window.__t5hash(); });
    document.addEventListener('click', function(e){ window.__t5click && window.__t5click(e); }); }
    window.__t5hash = fromHash;
    window.__t5click = ( function(e){ var a = e.target.closest && e.target.closest('a[href^="#"]'); if (!a) return; var h = a.getAttribute('href').slice(1); C.items.forEach(function(it, i){ if (it.id === h) { e.preventDefault(); history.replaceState(null, '', '#' + h); go(i, true); wrap.scrollIntoView({ behavior: 'smooth', block: 'start' }); } }); });
    if (C.clone && first) setInterval(function(){ if (!document.getElementById('gip-top5')) { tries = 0; ready(); } }, 1000);
    /* t5-fixh 2026-12-13: 탭마다 높이가 달라 아래 본문이 위아래로 튀던 흔들림 제거 — 가장 큰 탭 높이로 상자 고정 */
    /* 상자 높이는 한 가지로 고정(흔들림 없음) — 가장 짧은 탭 기준으로 정해 빈 공간이 3cm를 넘지 않게, 긴 탭은 상자 안에서 스크롤 */
    function fixH(){ var hs=[]; panels.forEach(function(p){ var h=p.hidden, o=p.classList.contains('out'); p.style.height=''; p.hidden=false; if(o) p.classList.remove('out'); hs.push(p.scrollHeight); p.hidden=h; if(o) p.classList.add('out'); }); hs=hs.filter(function(v){return v>0}); if(!hs.length) return; var mn=Math.min.apply(null,hs), mx=Math.max.apply(null,hs); var H=Math.round(Math.min(mx, Math.max(300, Math.min(560, mn+100)))); panels.forEach(function(p){ p.style.height=H+'px'; p.style.maxHeight=H+'px'; p.style.overflowY='auto'; p.classList.toggle('t5-more', p.scrollHeight>H+4); }); stage.style.minHeight=H+'px'; }
    if(!document.getElementById('t5-more-css')){var mc=document.createElement('style');mc.id='t5-more-css';mc.textContent='#gip-top5 .t5-panel{box-sizing:border-box;scrollbar-width:thin}#gip-top5 .t5-panel.t5-more{-webkit-mask-image:linear-gradient(#000 calc(100% - 36px),rgba(0,0,0,.35));mask-image:linear-gradient(#000 calc(100% - 36px),rgba(0,0,0,.35))}';document.head.appendChild(mc);}
    var fxT; function fixSoon(){ clearTimeout(fxT); fxT=setTimeout(fixH,120); }
    go(0); fromHash(); fixH(); setTimeout(fixH,1500); setTimeout(fixH,4000); addEventListener('resize',fixSoon); addEventListener('load',fixH);
    if ('ResizeObserver' in window) { var ro=new ResizeObserver(fixSoon); panels.forEach(function(p){ ro.observe(p.firstElementChild||p); }); }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ready); else ready();
})();
