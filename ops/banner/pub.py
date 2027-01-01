# gipax.kr/all 만들기 (삶의 신호는 별도 관리라 뺌)
import json,html,os,shutil,re
from PIL import Image
B='/home/claude/bnr/';P='/home/claude/gipax-kr/all/'
L=[x for x in json.load(open(B+'list.json')) if x['n']!='삶의 신호'];n=len(L);e=html.escape
shutil.rmtree(P+'b',ignore_errors=True);os.makedirs(P+'b')
S=''
for c in dict.fromkeys(x['c'] for x in L):
    G=[x for x in L if x['c']==c];S+=f'<section><h2>{e(c)} <small>{len(G)}곳</small></h2><ul>'
    for x in G:
        f=re.sub(r'[^a-z0-9]+','-',x['e'].lower()).strip('-')
        assert not os.path.exists(P+f'b/{f}.webp'),f
        Image.open(B+f"m/{x['i']:03d}.png").resize((144,144),Image.LANCZOS).save(P+f'b/{f}.webp',quality=86,method=6)
        S+=f'<li><a href="{e(x["u"])}" target="_blank" rel="noopener"><img src="b/{f}.webp" alt="" width="64" height="64" loading="lazy"><span><i lang="en">{e(x["e"])}</i><b>{e(x["n"])}</b><em>{e(x["d"])}</em></span></a></li>'
    S+='</ul></section>'
o=open(P+'index.html').read()
tail=o[o.index('<p id="no" hidden>'):]
CSS='''*{box-sizing:border-box}body{margin:0;font-family:"Pretendard","Malgun Gothic","Apple SD Gothic Neo",sans-serif;color:#111;background:#fff;word-break:keep-all}header{position:sticky;top:0;background:#0F2A6B;color:#fff;padding:14px 20px;display:flex;gap:10px 20px;align-items:center;flex-wrap:wrap;z-index:2}h1{font-size:20px;margin:0}#q{flex:1 1 220px;max-width:420px;font:inherit;font-size:16px;padding:10px 14px;border:0;border-radius:6px}.sh{display:inline-block;padding:10px 16px;border-radius:6px;background:#fff;color:#0F2A6B;font-weight:700;text-decoration:none}#in{font:inherit;font-weight:700;padding:10px 16px;border:0;border-radius:6px;background:#F2B632;color:#111;cursor:pointer}main{max-width:1640px;margin:auto;padding:8px 16px 60px}h2{font-size:19px;color:#0F2A6B;margin:28px 0 10px}h2 small{font-size:14px;font-weight:500;color:#444}ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(max(250px,calc((100% - 32px)/5)),1fr));gap:8px}li a{display:flex;align-items:center;gap:12px;height:100%;padding:8px 10px;border:1px solid #cfd6e3;border-radius:4px;background:#fff;color:#111;text-decoration:none}li a:hover{border-color:#0F2A6B;box-shadow:0 0 0 1px #0F2A6B}a:focus-visible,button:focus-visible,input:focus-visible{outline:3px solid #D7263D;outline-offset:2px}li img{flex:none;width:64px;height:64px}li span{min-width:0}li i,li b,li em{display:block;font-style:normal}li i{color:#C81E35;font-weight:800;font-size:12px;line-height:1.25;overflow-wrap:anywhere}li b{color:#0F2A6B;font-size:17px;line-height:1.25;margin:2px 0 3px}li em{font-size:14px;line-height:1.35}#no{padding:40px 0}@media(max-width:560px){header{position:static}}[hidden]{display:none!important}'''
t=f'지팍스 오르빗 전체 홈 {n}곳'
H=f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t} 한눈에 보기</title><meta name="description" content="국회일보사가 운영하는 홈페이지 {n}곳을 마크와 한 줄 안내로 모았습니다. 필요한 홈을 찾아 누르면 바로 열립니다."><link rel="canonical" href="https://www.gipax.kr/all/"><link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="icon-192.png"><link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="#0F2A6B"><meta property="og:title" content="{t}"><meta property="og:description" content="마크와 한 줄 안내로 필요한 홈을 찾으세요."><meta property="og:image" content="https://www.gipax.kr/all/icon-512.png"><style>{CSS}</style></head><body>\n<header><h1>{t}</h1><a class="sh" href="/200/">상황으로 찾기</a><a class="sh" href="/homes/">GIP-슈퍼 앱 열기</a><input id="q" type="search" placeholder="홈 이름이나 하는 일로 찾기 (예: 지원금, 세무)" aria-label="홈 찾기"><button id="in" hidden>이 컴퓨터에 설치</button></header><main>'
tail=tail.replace("(a.textContent+' '+a.title)","a.textContent").replace("a.textContent.toLowerCase().indexOf(v)","a.textContent.toLowerCase().replace(/\\s/g,'').indexOf(v.replace(/\\s/g,''))")
open(P+'index.html','w').write(H+S+tail);print(n)
