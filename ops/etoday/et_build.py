"""경제투데이 자동 기사 조립·검사기 (2026-12-10 대표 지시 형식)
사용: python3 et_build.py articles.json out_dir   → 기사별 HTML·검사 결과, 문제 있으면 exit 1
articles.json: [{
 "kind":"리포트|보도자료", "source":"OO증권 홍길동 연구원 / 기관명", "date":"YYYY-MM-DD", "topic":"증권|기업|부동산|자동차|IT|의료|경제|문화|사회",
 "titles":[7개, 각 30자 이내],            # T1+T2 = 제목(T1 앞 [단독]), T3~T6 = 부제목 4줄, T7 = [편집자 주] 위 1줄
 "editor_note":[2단락],
 "lead":"긴 리드문(250자 이상)",
 "body":[{"h":"중간 제목(30자 이내)","p":[단락1, 단락2]}, ...],   # 중간 제목은 2단락마다
 "issue":"이슈 분석(단락)", "strategy":"투자 전략(일반 원칙)", "desk":[3줄], "invest":true }]"""
import json,sys,os,re,html
SEC={'증권':'S1N17','금융':'S1N17','기업':'S1N16','CEO':'S1N16','부동산':'S1N18','건설':'S1N18','자동차':'S1N24','IT':'S1N62','AI':'S1N62','과학':'S1N62','의료':'S1N27','바이오':'S1N30','제약':'S1N29','경제':'S1N15','정책':'S1N15','국제':'S1N59','문화':'S1N22','여행':'S1N22','사회':'S1N42','정치':'S1N55','엔터':'S1N63'}
SECNAME={'S1N17':'증권/금융','S1N16':'기업/CEO','S1N18':'부동산/건설','S1N24':'자동차','S1N62':'과학/AI/IT','S1N27':'병원의료','S1N30':'바이오테크','S1N29':'제약소식','S1N15':'경제종합','S1N59':'핫이슈 - 경제종합 - 국제경제','S1N22':'문화/여행','S1N42':'사회','S1N55':'정치/사회','S1N63':'엔터 / K-컬쳐'}
FORB=['매수 추천','매도 추천','적극 매수','수익 보장','원금 보장','무조건 오른','반드시 오른','100% 수익','지금 사라','목표가']
WARN=('※ 본 기사는 증권사 리포트·기관 보도자료를 바탕으로 경제투데이가 분석·재구성한 것으로, 특정 종목의 매수·매도를 권유하지 않습니다. '
      '투자 판단과 그 결과에 대한 책임은 투자자 본인에게 있으며, 기사에 인용된 전망·수치는 작성 시점 기준으로 바뀔 수 있습니다.')
WARN2='※ 본 기사는 제공 자료를 바탕으로 경제투데이가 분석·재구성한 것으로, 기사 내용은 작성 시점 기준이며 이후 바뀔 수 있습니다.'
GOTHIC="font-family:'맑은 고딕','Malgun Gothic','Noto Sans KR',sans-serif"
e=html.escape
def build(a):
    errs=[]; T=[t.strip() for t in a['titles']]
    if len(T)!=7: errs.append(f'제목 {len(T)}개(7개 필요)')
    for t in T:
        if len(t)>30: errs.append(f'제목 30자 초과: {t}')
    if len(a['editor_note'])!=2: errs.append('[편집자 주] 2단락 필요')
    if len(a['lead'])<250: errs.append(f'리드문 짧음({len(a["lead"])}자)')
    if len(a['desk'])!=3: errs.append('데스크 총평 3줄 필요')
    for b in a['body']:
        if len(b['h'])>30: errs.append('중간 제목 30자 초과: '+b['h'])
        if len(b['p'])!=2: errs.append('중간 제목마다 2단락 필요: '+b['h'])
    own=' '.join(T+[a['strategy']]+a['desk']+a['editor_note']+[a['lead']])
    for f in FORB:
        if f in own: errs.append('금지 표현: '+f)
    if not a.get('source'): errs.append('출처 없음')
    sec=next((v for k,v in SEC.items() if k in a.get('topic','')), 'S1N17' if a['kind']=='리포트' else 'S1N15')
    title=('[단독] '+T[0]+' '+T[1]).strip()
    subtitle='\n'.join(T[2:6])
    H2=lambda h:f'<p style="{GOTHIC};font-size:24pt;font-weight:bold;line-height:1.4;margin:28px 0 12px">{e(h)}</p>'
    P=lambda p:f'<p style="line-height:1.8;margin:0 0 14px">{e(p)}</p>'
    body=[f'<p style="{GOTHIC};font-weight:bold;font-size:15pt;margin:0 0 8px">{e(T[6])}</p>',
          f'<p style="background:#f3f4f6;padding:10px 14px;margin:0 0 6px"><b>[편집자 주]</b> {e(a["editor_note"][0])}</p>',
          f'<p style="background:#f3f4f6;padding:10px 14px;margin:0 0 20px">{e(a["editor_note"][1])}</p>',
          P(a['lead'])]
    for b in a['body']: body+= [H2(b['h'])]+[P(x) for x in b['p']]
    body+=[H2('이슈 분석'),P(a['issue']),H2('투자 전략' if a.get('invest',True) else '독자에게 주는 시사점'),P(a['strategy']),
           f'<div style="border-top:2px solid #111;border-bottom:2px solid #111;padding:12px 0;margin:28px 0 16px"><p style="{GOTHIC};font-weight:bold;margin:0 0 6px">경제투데이 데스크 「조찬우의 직설」 3줄 총평</p>'+''.join(f'<p style="{GOTHIC};font-weight:bold;margin:2px 0">{i}. {e(d)}</p>' for i,d in enumerate(a['desk'],1))+'</div>',
           f'<p style="font-size:10pt;color:#555">출처: {e(a["source"])} ({e(a["date"])}) 자료를 바탕으로 재구성</p>',
           f'<p style="font-size:10pt;color:#b91c1c;line-height:1.6">{e(WARN if a.get("invest",True) else WARN2)}</p>']
    return dict(title=title,subtitle=subtitle,section=sec,section_name=SECNAME[sec],body_html='\n'.join(body),errors=errs)
if __name__=='__main__':
    arts=json.load(open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out,exist_ok=True); bad=0; rep=[]
    for i,a in enumerate(arts,1):
        r=build(a); bad+=bool(r['errors'])
        open(f'{out}/article_{i:02d}.html','w').write(f"<!-- 제목: {r['title']}\n부제목:\n{r['subtitle']}\n섹션: {r['section_name']} ({r['section']}) -->\n"+r['body_html'])
        json.dump(r,open(f'{out}/article_{i:02d}.json','w'),ensure_ascii=False,indent=1)
        rep.append({'n':i,'title':r['title'],'section':r['section_name'],'ok':not r['errors'],'errors':r['errors']})
    json.dump(rep,open(f'{out}/check.json','w'),ensure_ascii=False,indent=1)
    print(json.dumps(rep,ensure_ascii=False,indent=1)); sys.exit(1 if bad else 0)
