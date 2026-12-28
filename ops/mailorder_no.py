"""홈 사업자 표기에 지팍스 통신판매업 신고번호를 넣는다. 다시 돌려도 두 번 들어가지 않는다.
  python3 mailorder_no.py <저장소> [--w]   --w 를 붙여야 저장한다. 신고증의 생년월일은 쓰지 않는다."""
import sys,os,re
B='882-01-04477';KO='통신판매업 신고번호 제2026-서울강남-07366호';EN='Mail-order business report no. 2026-서울강남-07366'
R=[(r'통신판매업 신고 (?:준비|진행) 중(?:\(결제 개통 전 신고 예정\))?(?=\s*(?:·|<br|</p|</div|$|&|\\))',KO),
(r'<b>통신판매업</b> 신고 진행 중','<b>통신판매업</b> 신고번호 제2026-서울강남-07366호'),
(r'통신판매업 신고는 진행 중이며 번호가 나오면 이 자리에 적습니다',KO),
(r'통신판매업 신고는 결제 개통 전 진행 예정입니다',KO),
(r'사업자등록 정정 완료\(통신판매업 신고는 결제 개통 전 진행 예정\)','사업자등록 정정, 지팍스 통신판매업 신고(강남구청)'),
(r'사업자등록 정정·통신판매업 신고 진행 중','사업자등록 정정, 지팍스 통신판매업 신고(강남구청)')]
def run(root,w):
    n=[0,0,0];odd=[]
    for d,ds,fs in os.walk(root):
        ds[:]=[x for x in ds if x not in('.git','node_modules','pending')]
        for f in fs:
            if not f.endswith(('.html','.js','.py','.json')) or f=='mailorder_no.py':continue
            p=os.path.join(d,f)
            try:s=o=open(p,encoding='utf-8',newline='').read()
            except UnicodeDecodeError:continue
            if B not in s and '통신판매업' not in s:continue
            for a,b in R:s=re.sub(a,b,s)
            n[0]+=s!=o
            if B in s and '07366' not in s:
                k=[m for m in re.finditer(re.escape(B),s) if s[m.end():m.end()+1] not in('|','"',"'",'/') and s[max(0,m.start()-1)] in' >']
                if not k:odd.append(p)
                else:
                    m=k[-1];pre=s[max(0,m.start()-90):m.start()];ko=bool(re.search('사업자|등록번호',re.sub('<[^>]*>','',pre)[-40:]))
                    t=KO if ko else EN;nx=s[m.end():m.end()+1];sep='. ' if nx=='.' and s[m.end():m.end()+2]!='.</' or nx=='.' else ', ' if nx==',' else ' · '
                    s=s[:m.end()]+sep+t+s[m.end():];n[1 if ko else 2]+=1
            if s!=o and w:open(p,'w',encoding='utf-8',newline='').write(s)
    return n,odd
if __name__=='__main__':
    n,odd=run(sys.argv[1],'--w' in sys.argv);print(sys.argv[1],'바꿈',n[0],'덧붙임',n[1],'외국어',n[2],'따로 볼 곳',odd[:20])
