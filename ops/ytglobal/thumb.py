import asyncio
from playwright.async_api import async_playwright
T={
'musk':{'en':("Will money<br>vanish?","3 years","10–20 years","What Musk really said"),'ja':("お金は<br>消えるのか","3年後","10～20年","マスクの本当の発言"),'id':("Uang akan<br>lenyap?","3 tahun","10–20 tahun","Ucapan Musk sebenarnya")},
'btc':{'en':("All the Bitcoin<br>in the world","$25","He said no.","Buffett, 2022"),'ja':("世界中の<br>ビットコイン","25ドル","買わない","バフェット、2022年"),'id':("Seluruh Bitcoin<br>di dunia","$25","Ia menolak.","Buffett, 2022")},
'doc':{'en':("Never<br>lose money","1930","2026","Warren Buffett documentary"),'ja':("お金を<br>失うな","1930","2026","バフェット 追悼ドキュメンタリー"),'id':("Jangan pernah<br>rugi","1930","2026","Dokumenter Warren Buffett")}}
F="font-family:'Noto Sans CJK JP','Noto Sans CJK KR',sans-serif;"
def page(k,l):
    a,b,c,d=T[k][l]; big=170 if l=='ja' else 150
    if k=='btc' : big=140 if l=='ja' else 122
    if k=='doc' and l=='id': big=112
    if k=='doc' and l=='ja': big=142
    if k=='musk':
        return f'''<body style="margin:0;width:1280px;height:720px;overflow:hidden;background:#ffd400;{F}color:#111;position:relative">
<div style="position:absolute;left:56px;top:36px;font-weight:900;font-size:{big}px;line-height:1.08;letter-spacing:-.03em">{a}</div>
<div style="position:absolute;left:0;bottom:0;width:1280px;height:270px;background:#111"></div>
<div style="position:absolute;left:60px;bottom:66px;font-weight:900;font-size:92px;color:#8d8d8d;text-decoration:line-through;text-decoration-color:#ff3b30;text-decoration-thickness:14px;white-space:nowrap">{b}</div>
<div style="position:absolute;right:56px;bottom:62px;text-align:right;color:#fff;white-space:nowrap"><div style="font-weight:700;font-size:44px;color:#ffd400">{d}</div><div style="font-weight:900;font-size:{118 if l!='id' else 104}px;line-height:1.15">{c}</div></div></body>'''
    if k=='btc':
        return f'''<body style="margin:0;width:1280px;height:720px;overflow:hidden;background:#0b5d3b;{F}color:#fff;position:relative">
<div style="position:absolute;left:56px;top:40px;font-weight:900;font-size:{big}px;line-height:1.1;letter-spacing:-.03em">{a}</div>
<div style="position:absolute;right:60px;top:372px;transform:rotate(-7deg);background:#fff;color:#111;border-radius:14px;padding:4px 44px 14px 78px;font-weight:900;font-size:150px;line-height:1.2"><span style="position:absolute;left:24px;top:84px;width:32px;height:32px;border-radius:50%;background:#0b5d3b"></span>{b}</div>
<div style="position:absolute;left:56px;bottom:52px"><div style="font-weight:700;font-size:44px;color:#ffe08a">{d}</div><div style="font-weight:900;font-size:{104 if l!='id' else 84}px;line-height:1.15;color:#ffe08a;white-space:nowrap">{c}</div></div></body>'''
    return f'''<body style="margin:0;width:1280px;height:720px;overflow:hidden;background:#14213d;{F}color:#fff;position:relative">
<div style="position:absolute;left:60px;top:40px;font-weight:900;font-size:{big+18}px;line-height:1.1;letter-spacing:-.03em">{a}</div>
<svg style="position:absolute;left:0;top:0" width="1280" height="720"><path d="M60 640 C 500 636 860 610 1220 300" stroke="#f2b84b" stroke-width="16" fill="none" stroke-linecap="round"/><circle cx="1220" cy="300" r="22" fill="#f2b84b"/><circle cx="60" cy="640" r="22" fill="#f2b84b"/></svg>
<div style="position:absolute;left:60px;bottom:104px;font-weight:900;font-size:72px;color:#f2b84b">{b}</div><div style="position:absolute;right:56px;top:170px;font-weight:900;font-size:72px;color:#f2b84b">{c}</div>
<div style="position:absolute;left:62px;top:430px;font-weight:700;font-size:42px;white-space:nowrap">{d}</div></body>'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); g=await b.new_page(viewport={'width':1280,'height':720})
        for k in T:
            for l in T[k]:
                await g.set_content(page(k,l)); await g.wait_for_timeout(150)
                o=await g.evaluate("[...document.querySelectorAll('div')].filter(e=>{const r=e.getBoundingClientRect();return r.right>1282||r.left<-1||r.bottom>722}).length"); 
                if o: print('넘침',k,l,o)
                await g.screenshot(path=f'{k}.{l}.jpg',type='jpeg',quality=92)
        await b.close()
asyncio.run(main())
