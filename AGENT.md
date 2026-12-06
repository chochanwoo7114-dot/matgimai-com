# 맡김AI 전담 에이전트 운영 매뉴얼 (v1, 2026-12-04)

지시(조찬우 대표, 2026-12-04 14:46): "맡김 전용 에이전트 배정 -> 매주 AI 기능 업데이트 실행"

## 역할
매주 1회, 세계 AI 비서·에이전트 서비스의 새 기능을 조사해 맡김AI(matgimai.com) 홈페이지에 강점만 골라 반영한다.

## 원본 위치
- 디자인 캔버스(정본): https://claude.ai/artifact/ADq5xTkaufywjA6ZZbdAsD (slug 4aacce90-859f-4ab3-b6b8-1a9bfa4d20e4) — project/Main.dc.html, project/canvas.json
- 공개 사이트: GitHub chochanwoo7114-dot/matgimai-com (main, 루트) → https://matgimai.com
- 이 저장소의 build_site.py + runtime.js: Main.dc.html → index.html 변환 도구
  - 사용: 작업 폴더에 project/Main.dc.html, runtime.js, build_site.py, site/ 를 두고 `python3 build_site.py`
- 업데이트 기록: 이 저장소의 UPDATES.md (최신이 위)

## 매주 순서
1. UPDATES.md 를 읽어 이미 반영한 기능을 확인한다.
2. 웹 검색 5~8회: 지난 7일 AI 비서·에이전트 신기능(ChatGPT·Gemini·Claude·Copilot·Lindy·Fyxer·Genspark·Manus·Motion·Superhuman·국내 서비스 등).
3. 아직 없는 강점 최대 3개를 고른다. 한국 중소기업·CEO 업무에 맞게 바꾼다.
4. 캔버스 Main.dc.html 에 반영(카드 추가·문구 보강·작은 인터랙션). 새 섹션은 한 달에 1개까지.
5. 빌드 → Playwright 로 데스크톱 1280·모바일 390 확인(오류 0, 가로 넘침 없음, 새 버튼 동작).
   - 오류 차단 검사(2026-12-04~ 필수): `python3 gip_guard.py site site/` 오류 0건일 때만 게시. 게시 뒤 저장소를 다시 받아 `python3 gip_guard.py deploy site/ <클론>` 으로 원본과 같은지 확인(GUARD.md 참조). 보고서 첫머리에 '오류 차단 검사: 통과/차단(n건)'.
6. 캔버스 publish_files(base_version=get_artifact) → GitHub 웹 업로드로 index.html·UPDATES.md 커밋.
7. UPDATES.md 맨 위에 한 줄: 날짜 · 반영 기능 · 출처(벤치마크 서비스·기사 URL) · 캔버스 버전.

## 지킬 것
- 가짜 고객 로고·후기·이용자 수·성과 수치 금지. 아직 없는 기능은 "예정"·"단계적 제공" 표기.
- 경쟁사 이름은 홈페이지에 쓰지 않는다(조사 기록에만).
- 가격·추천 적립금·법적 고지·사업자 정보·브랜드명·도메인은 바꾸지 않는다(대표 승인 사항).
- 결제·제출·본인인증 승인제, AI 학습 기본 꺼짐, 전화 시 AI 고지 원칙을 깨는 기능은 넣지 않는다.
- 무료 도구만, 하위 에이전트 없음.
- index.html 의 `<!-- BAROAPP-WIDGET START -->` ~ `END` 블록(바로앱 연동 위젯)은 빌드·재게시 때도 지우지 말고 </body> 바로 위에 유지한다(2026-12-06 대표 지시: 24개 홈페이지 ↔ 바로앱 연동).
