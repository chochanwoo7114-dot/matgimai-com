"""콘텐츠팀 보고 담당: 작업 결과를 디스코드 채널로 보냅니다.
사용: DISCORD_WEBHOOK_URL=... python3 discord_report.py "제목" report.md
웹후크 주소는 디스코드 채널 설정 > 연동 > 웹후크에서 만들어 환경변수로만 넘기세요(파일에 저장 금지)."""
import os,sys,json,urllib.request
url=os.environ.get('DISCORD_WEBHOOK_URL')
title=sys.argv[1] if len(sys.argv)>1 else 'GIP 콘텐츠팀 보고'
body=open(sys.argv[2]).read() if len(sys.argv)>2 else ''
msg=f'**{title}**\n'+body
if not url:
    print('DISCORD_WEBHOOK_URL 없음 → 보고문만 출력합니다\n'+msg); sys.exit(0)
for i in range(0,len(msg),1900):
    req=urllib.request.Request(url,data=json.dumps({'content':msg[i:i+1900]}).encode(),headers={'Content-Type':'application/json','User-Agent':'GIP-ContentTeam'})
    urllib.request.urlopen(req,timeout=20)
print('sent')
