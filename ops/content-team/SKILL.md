---
name: gip-content-team
description: GIP 24개 홈페이지에 콘텐츠팀(디자인·Remotion 영상·Playwright 검수·보안·배포·디스코드 보고)을 적용할 때 사용. "콘텐츠팀 가동", "24곳 적용", "마크 점검", "소개 영상", "보안 점검" 요청 시.
---

# GIP 콘텐츠팀

24개 패밀리 홈페이지에 같은 기준을 반복 적용하는 6인 팀 절차. 무료 도구만 사용한다.

## 준비
- 저장소: chochanwoo7114-dot 계정의 12개 GitHub Pages 저장소(globalinvestpartner-com, baroapp-kr, bizauto-co-kr, bojo24, fingame-kr, gipax-kr, gipguard-kr, intelcore-kr, kidsmoneyai-kr, matgimai-com, newsengineai-com, policyfund-co-kr)를 한 폴더에 클론.
- 공통 배너 데이터: baroapp-kr/shared/gip-shared.js 의 `FAM`(24칸) — 마크 이미지는 baroapp-kr/brand/ 아래.
- 영상: `cd video && npm i remotion@4 @remotion/cli@4 @remotion/renderer@4 @remotion/bundler@4 react@18 react-dom@18` (Chromium 경로는 render.mjs의 browserExecutable 수정).

## 순서 (매번 동일, 각 단계 통과해야 다음 단계)
1. **디자인** — `python3 scripts/qa_marks.py <페이지들>` 로 마크 누락·대체 글자 사각형 확인. 누락 시 marks/의 형식(192×192, rx44 둥근 사각형 배경 + 단순 도형)으로 새 SVG 제작 → baroapp-kr/brand/rail/ 에 넣고 FAM 이미지 경로 교체. 브랜드 색은 FAM의 --b1 값.
2. **보안** — `python3 scripts/sec_check.py <저장소들> --fix`. SECRET·MIXED_CONTENT·PASSWORD_FIELD가 나오면 배포 중지하고 대표에게 보고.
3. **영상** — video/src/sites.json(사이트 키·이름·훅·설명·무료 체험·주소·색) 수정 후 `node render.mjs [키...]` → out/GIP_NN-키_소개영상.mp4 (1080×1920, 12초). 투자 교육 사이트(inv:true)는 면책 문구 자동 표시. 끝 화면에 "더 자세한 기사는 thedailymoney.com에서 확인". **올리기 전에 `ops/video100/video100.py` 를 반드시 통과**하고, 화면 글자만 볼 때는 `python3 ops/video100/text_check.py 영상.mp4 --shots 폴더`. 가장 작은 글씨도 글꼴 크기 48 이상 Bold, 화질을 묶는 maxrate 를 쓰지 않는다. 프로그램을 찾지 못하면 올리지 않고 멈춘다.
4. **검수** — scripts/qa30.py(30가지) + qa_marks(24칸×페이지). 실패 0이어야 배포. saju 페이지의 SVG 그라디언트 중복 id는 알려진 무해 항목.
5. **배포** — 저장소별 커밋(작성자 GIP)·푸시, gip-shared.js 캐시 버전(?v=N) 올리기. claude.ai 페이지는 get_artifact로 현재 버전 확인 후 publish_files.
6. **보고** — 결과 요약 md 작성 → `DISCORD_WEBHOOK_URL=... python3 scripts/discord_report.py "제목" 요약.md` (웹후크 없으면 출력만). 결과물은 zip으로 묶어 대표에게 전달하고 남은 저장 공간을 함께 보고.

## 항상 쓰는 Claude Code 플러그인 5개 (2026-12-10 대표 지시)
frontend-design(디자인 방향 먼저) · superpowers(계획→실행→검토) · context7(최신 문서 확인) · playwright(실제 브라우저 검수) · claude-hud(진행 상황 표시). 설치 명령은 각 저장소 CLAUDE.md 참고.

## 원칙
- 투자 권유·수익 보장 표현 금지, 숫자 지어내지 않기.
- 비밀번호·인증번호·웹후크 주소를 파일에 쓰지 않는다.
- 유료 도구·유료 플랜 쓰지 않는다.
