"""배너 마크 전수 점검: 각 페이지의 GIP 패밀리 배너 24칸에서 이미지가 실제로 뜨는지, 글자 사각형(대체 마크)인지 확인"""
import sys,json,glob,re
from playwright.sync_api import sync_playwright
pages=sys.argv[1:]
bad=[];tot=0
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':900})
    for f in pages:
        pg.goto('file://'+f); pg.evaluate("""async()=>{const im=[...document.querySelectorAll('section[id^=gip-banners-] img')];im.forEach(i=>i.loading='eager');await Promise.all(im.map(i=>i.decode().catch(()=>0)))}""")
        items=pg.evaluate("""()=>[...document.querySelectorAll('section[id^=gip-banners-] li')].map(li=>{const i=li.querySelector('img');return {ko:(li.querySelector('.ko')||{}).textContent,ok:!!i&&i.complete&&i.naturalWidth>0,gen:!!i&&i.src.startsWith('data:image/svg+xml')}})""")
        tot+=len(items)
        for it in items:
            if not it['ok'] or it['gen']: bad.append((f.split('/')[-1],it))
        if len(items)!=24: bad.append((f.split('/')[-1],{'count':len(items)}))
    b.close()
print('pages',len(pages),'marks',tot,'problems',len(bad)); [print(x) for x in bad[:30]]
