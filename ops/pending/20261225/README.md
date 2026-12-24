# 2026-12-25 체크리스트 100 보완 — push 대기 패치
매일 점검 세션에 아래 6개 저장소 push 권한이 없어(403) 패치로 보관합니다. 권한이 있는 세션에서 각 저장소 루트에서 `git am <패치>` (또는 `git apply`) 후 push.
(12-23 패치의 글자 11px 수정은 이 패치의 12px 수정으로 대신합니다 — 12-23 패치는 적용하지 않아도 됩니다. 단 12-23 의 content.html 스크립트 통합·gipax index/agentbuild/creator 수정은 별도.)
- fingame-kr / bojo24 / intelcore-kr(index·solo) / gipax-kr(content): 9~10px 글자 → 12px (체크리스트 94)
- gipax-kr(meditour·kbeauty·dub) / gipguard-kr: '고객 문의 창'(전화·이메일 링크, 기존 대표 연락처 그대로) 추가 (QA 26)
- gip-reserve: 패밀리 마크 base64 304KB → marks/*.webp·png 18개 파일로 분리(체크리스트 75), 페이지에 실제 있는 핵심어 10개 keywords 메타 (QA 3)
playwright 1280·390px 콘솔 오류 0·가로 넘침 없음·404 없음, gip_guard 통과 확인.
