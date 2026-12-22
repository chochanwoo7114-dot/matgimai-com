# 2026-12-23 체크리스트 100 보완 — push 대기 패치
매일 점검 세션에 아래 5개 저장소의 push 권한이 없어(403) 패치로 보관합니다. 권한이 있는 세션에서 각 저장소 루트에서 `git apply <패치>` 후 push.
- fingame-kr / bojo24 / intelcore-kr(index·solo) / gipax-kr(index·agentbuild·creator): 패밀리 배너 'now' 배지 등 9~10px 글자 → 11px (체크리스트 94)
- gipax-kr/content.html: 붙어 있는 즉시 실행 스크립트 2개를 1개로 합침 → 스크립트 블록 61→60 (체크리스트 80)
- gip-reserve/index.html: 페이지에 실제 있는 핵심어 10개로 keywords 메타 추가 (QA 3)
playwright 1280·390px 콘솔 오류 0·가로 넘침 없음, gip_guard 통과 확인.
