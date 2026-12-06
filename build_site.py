import re
s=open('project/Main.dc.html').read()
helmet=re.search(r'<helmet>(.*?)</helmet>',s,re.S).group(1)
body=re.search(r'</helmet>(.*?)</x-dc>',s,re.S).group(1)
logic=re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>',s,re.S).group(1)
rt=open('runtime.js').read()
html=f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>맡김AI (Matgim AI) — 말 한마디면, 일이 끝나 있습니다 | 한국형 AI 비서</title>
<meta name="description" content="전화·예약·웹 작업·일정까지 대신 처리하는 한국형 AI 비서. 중소기업과 CEO를 위한 서비스, 결제·제출은 반드시 사용자 승인.">
<meta property="og:title" content="맡김AI — 말 한마디면, 일이 끝나 있습니다">
<meta property="og:description" content="전화·예약·웹 작업·일정까지 대신 처리하는 한국형 AI 비서">
<meta property="og:url" content="https://matgimai.com/">
<meta property="og:image" content="https://matgimai.com/matgim-ci-512.png">
<link rel="canonical" href="https://matgimai.com/">
<link rel="icon" type="image/png" sizes="192x192" href="matgim-ci-192.png">
<link rel="apple-touch-icon" href="matgim-ci-192.png">
{helmet}
</head>
<body>
<div id="root"></div>
<template id="tpl">{body}</template>
<script>class DCLogic{{constructor(){{this.props={{}};this.state={{}};}}setState(p){{Object.assign(this.state,p);render();}}}}</script>
<script>{logic}</script>
<script>{rt}</script>
</body>
</html>'''
open('site/index.html','w').write(html)
print(len(html))
