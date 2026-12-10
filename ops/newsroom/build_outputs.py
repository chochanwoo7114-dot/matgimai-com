"""GIP 뉴스룸: 메일에서 뽑은 기사 후보(items.json) → 블로그·뉴스레터·팟캐스트 대본·소셜 글 생성 + 검사.
사용: python3 build_outputs.py items.json out_dir 회차(07|12|18)
items.json: [{"kind":"리포트|보도자료|이슈","title":"","source":"증권사/기관명","date":"YYYY-MM-DD",
              "summary":["요점1","요점2","요점3"],"why":"독자에게 중요한 이유 한 줄","numbers":["원문에 있는 수치만"],
              "importance":1~5,"invest":true/false}]"""
import json,sys,os,re,html,datetime
items=json.load(open(sys.argv[1])); out=sys.argv[2]; slot=sys.argv[3] if len(sys.argv)>3 else '07'
os.makedirs(out,exist_ok=True)
FORB=['매수 추천','매도 추천','목표가','수익 보장','원금 보장','반드시 오른','급등 확실','100% 수익','지금 사라']
TAIL='더 자세한 기사는 thedailymoney.com에서 확인'
DISC='※ 본 콘텐츠는 정보 제공 목적이며 투자 권유가 아닙니다. 투자 판단과 책임은 투자자 본인에게 있습니다.'
SLOT={'07':'아침 브리핑','12':'점심 브리핑','18':'저녁 브리핑'}[slot]
today=datetime.date.today().isoformat()
items=sorted(items,key=lambda x:-x.get('importance',0))
top=[i for i in items if i.get('importance',0)>=4][:3] or items[:3]
rest=[i for i in items if i not in top][:7]
errs=[]
for i in items:
    t=' '.join([i['title'],i.get('why','')]+i.get('summary',[]))
    for f in FORB:
        if f in t: errs.append(f'금지 표현 "{f}": {i["title"]}')
    if not i.get('source'): errs.append('출처 없음: '+i['title'])
    for s in i.get('summary',[]):
        if len(s)>120: errs.append('요점이 너무 김(원문 복사 의심): '+i['title'])
inv=any(i.get('invest') for i in items)
e=html.escape
def li(i): return f"<li><b>[{e(i['kind'])}] {e(i['title'])}</b> <small>— {e(i['source'])}, {e(i['date'])}</small><ul>"+''.join(f'<li>{e(s)}</li>' for s in i['summary'])+f"</ul><p><i>왜 중요한가:</i> {e(i.get('why',''))}</p></li>"
blog=(f"<h2>{today} GIP {SLOT} — 오늘의 핵심 {len(top)}건</h2><ol>"+''.join(li(i) for i in top)+"</ol>"
      +(f"<h3>함께 볼 이슈</h3><ul>"+''.join(f"<li>[{e(i['kind'])}] {e(i['title'])} — {e(i['source'])}</li>" for i in rest)+"</ul>" if rest else '')
      +(f"<p><small>{DISC}</small></p>" if inv else '')+f"<p>출처: 각 증권사 리포트·기관 보도자료 원문 요약(인용 최소화). {TAIL}</p>")
open(f'{out}/blog.html','w').write(blog)
nl=f"<div style='font-family:sans-serif;max-width:600px'><p style='color:#b45309;font-weight:700'>GIP {SLOT} · {today}</p>"+blog+"<p>팔로우하시면 「조찬우의 직설」을 매일 받아 보실 수 있습니다</p></div>"
open(f'{out}/newsletter.html','w').write(nl)
pod=[f"[GIP {SLOT} 팟캐스트 · 약 3분]","안녕하세요, 「조찬우의 직설」 GIP 브리핑입니다. 오늘 꼭 아셔야 할 소식 "+str(len(top))+"가지입니다."]
for n,i in enumerate(top,1):
    pod+=[f"{n}번째. {i['title']}. {i['source']} 자료입니다."]+i['summary'][:3]+[f"왜 중요할까요? {i.get('why','')}"]
pod+=([DISC] if inv else [])+[TAIL,"내일 같은 시간에 다시 찾아뵙겠습니다."]
open(f'{out}/podcast_script.txt','w').write('\n'.join(pod))
soc={}
h=top[0] if top else None
if h:
    x=f"[{SLOT}] {h['title']}\n{h['summary'][0]}\n{TAIL}"
    soc['x']=x[:270]
    soc['threads']=(f"{h['title']}\n\n"+'\n'.join('· '+s for s in h['summary'][:3])+f"\n\n여러분은 어떻게 보세요? 댓글로 의견 나눠 주세요.\n\n{TAIL}")[:490]
    soc['facebook']=f"GIP {SLOT} · {today}\n\n"+'\n'.join(f"{n}. {i['title']} ({i['source']})" for n,i in enumerate(top,1))+f"\n\n{DISC if inv else ''}\n{TAIL}\n팔로우하시면 「조찬우의 직설」을 매일 받아 보실 수 있습니다"
json.dump(soc,open(f'{out}/social.json','w'),ensure_ascii=False,indent=1)
rep={'slot':slot,'items':len(items),'top':[i['title'] for i in top],'errors':errs,'ok':not errs}
json.dump(rep,open(f'{out}/check.json','w'),ensure_ascii=False,indent=1)
print(json.dumps(rep,ensure_ascii=False))
sys.exit(1 if errs else 0)
