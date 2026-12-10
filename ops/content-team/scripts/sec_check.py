"""GIP 보안 점검 (콘텐츠팀 보안 담당). 사용: python3 sec_check.py <repo_dir>... [--fix]"""
import re,sys,os,glob,json
FIX='--fix' in sys.argv; roots=[a for a in sys.argv[1:] if a!='--fix']
SECRET=re.compile(r'(AIza[0-9A-Za-z_\-]{35}|sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{36}|xox[bp]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY)')
res=[]
def add(f,kind,detail): res.append(dict(file=f,kind=kind,detail=detail[:120]))
for r in roots:
    for f in glob.glob(r+'/**/*',recursive=True):
        if '/.git/' in f or not os.path.isfile(f) or not f.endswith(('.html','.js','.json','.txt','.md','.css')): continue
        s=open(f,errors='ignore').read(); o=s
        for m in SECRET.finditer(s): add(f,'SECRET',m.group(0)[:12]+'…')
        if f.endswith('.html'):
            # 1 target=_blank without noopener
            def fx(m):
                t=m.group(0)
                if 'noopener' in t: return t
                add(f,'BLANK_NO_NOOPENER',t[:80])
                return re.sub(r'rel="([^"]*)"',lambda q:'rel="'+(q.group(1)+' noopener').strip()+'"',t) if 'rel="' in t else t[:-1]+' rel="noopener">'
            s=re.sub(r'<a\b[^>]*target="_blank"[^>]*>',fx,s)
            # 2 mixed content (http:// resources)
            for m in re.finditer(r'(?:src|href|action)="(http://(?!localhost)[^"]+)"',s):
                if re.search(r'\.(js|css|png|jpe?g|webp|svg|gif|mp4|woff2?)(\?|$)',m.group(1)) or 'action=' in m.group(0): add(f,'MIXED_CONTENT',m.group(1))
            # 3 referrer policy
            if re.search(r'<head(\s[^>]*)?>',s) and 'name="referrer"' not in s:
                add(f,'NO_REFERRER_POLICY','')
                s=re.sub(r'(<head(?:\s[^>]*)?>)',r'\1<meta name="referrer" content="strict-origin-when-cross-origin">',s,count=1)
            # 4 forms posting to http / collecting password
            if re.search(r'type="password"',s): add(f,'PASSWORD_FIELD','정적 사이트에 비밀번호 입력란')
            # 5 javascript: URLs
            for m in re.finditer(r'href="javascript:[^"]{0,40}',s): add(f,'JS_URL',m.group(0))
        if FIX and s!=o: open(f,'w').write(s)
from collections import Counter
print(json.dumps(Counter(x['kind'] for x in res),ensure_ascii=False))
json.dump(res,open('/home/claude/team/security/last_report.json','w'),ensure_ascii=False,indent=1)
for x in res:
    if x['kind'] in('SECRET','MIXED_CONTENT','PASSWORD_FIELD','JS_URL'): print(x)
