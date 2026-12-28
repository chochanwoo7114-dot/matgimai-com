# 시간표(.t: 초 목록)와 번역(.lang.txt: 한 줄=한 자막) → SRT, 길면 두 줄/쪼개기
import sys,re,pathlib
W={'ko':24,'en':42,'id':42,'es':42,'vi':42,'ja':20,'zh-Hant':18}
def tc(s):
    ms=int(round(s*1000)); return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"
def wrap(t,w,cjk):
    if cjk:
        import budoux
        toks=(budoux.load_default_japanese_parser() if w==20 else budoux.load_default_traditional_chinese_parser()).parse(t)
    else: toks=t.split(' ')
    L=[''];j='' if cjk else ' '
    for k in toks:
        c=(L[-1]+j+k) if L[-1] else k
        if len(c)<=w or (cjk and k in '、。，．！？」』）') : L[-1]=c
        else: L.append(k)
    return L
def build(v,lang,end):
    T=[sum(int(x)*m for x,m in zip(reversed(l.split(':')),(1,60,3600))) for l in open(f'{v}.t').read().split()]
    X=[l.strip() for l in open(f'{v}.{lang}.txt',encoding='utf8') if l.strip()]
    assert len(T)==len(X),(v,lang,len(T),len(X))
    out=[];n=0;w=W[lang];cjk=lang in('ja','zh-Hant')
    for i,(a,x) in enumerate(zip(T,X)):
        b=(T[i+1] if i+1<len(T) else end)-0.05
        L=wrap(x,w,cjk); P=[L[k:k+2] for k in range(0,len(L),2)]
        if len(P)>1 and len(P[-1])==1 and len(P[-1][0])<w*0.3 and not cjk:
            # 균형 있게 다시 나눔
            m=len(P)*2; ww=max(28,int(len(x)/(m-0.6))); L2=wrap(x,min(w,ww+4),cjk)
            if len(L2)<=m: P=[L2[k:k+2] for k in range(0,len(L2),2)]
        tot=sum(len(''.join(p)) for p in P); s=a
        for p in P:
            d=(b-a)*len(''.join(p))/tot; n+=1
            out.append(f"{n}\n{tc(s)} --> {tc(s+d-0.02)}\n"+'\n'.join(p)+'\n'); s+=d
    pathlib.Path(f'{v}.{lang}.srt').write_text('\n'.join(out),encoding='utf8'); return n
if __name__=='__main__':
    print(build(sys.argv[1],sys.argv[2],float(sys.argv[3])))
