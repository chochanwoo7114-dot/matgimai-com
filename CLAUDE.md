# GIP 홈페이지 제작 규칙 (Claude Code)

이 저장소에서 홈페이지를 만들거나 고칠 때는 항상 아래 5개 플러그인을 씁니다.

| 플러그인 | 언제 쓰나 |
|---|---|
| frontend-design | 화면·배너·마크를 만들거나 고칠 때 먼저 디자인 방향을 정하고 시작 |
| superpowers | 큰 작업은 브레인스토밍 → 계획 → 작은 단위 실행 → 검토 순서로 |
| context7 | 라이브러리·API(Remotion, Playwright 등)를 쓸 때 최신 공식 문서로 확인 |
| playwright | 고친 페이지를 1280px·390px로 직접 열어 콘솔 오류·가로 넘침·배너 24칸 확인 |
| claude-hud | 작업 중 컨텍스트 사용량·진행 상황 확인 |

설치(처음 한 번, 터미널):
```
claude plugin marketplace add anthropics/claude-plugins-official
claude plugin install frontend-design@claude-plugins-official
claude plugin install superpowers@claude-plugins-official
claude plugin install context7@claude-plugins-official
claude plugin install playwright@claude-plugins-official
claude plugin marketplace add jarrodwatts/claude-hud && claude plugin install claude-hud@claude-hud
```
(claude-hud 는 설치 후 세션 안에서 `/claude-hud:setup` 한 번)

공통 원칙: 콘텐츠팀 절차(matgimai-com/ops/content-team/SKILL.md) — 디자인 → 보안 점검 → 검수 → 배포 → 보고. 투자 권유·수익 보장 금지, 지어낸 숫자 금지, 비밀번호·키는 파일에 쓰지 않음, 무료 도구만.

## 세계 수준 품질 100, 수익 100 (2026-12-28 대표 지시: 모든 홈, 앱, 상품과 앞으로 만들 것 모두)
홈이나 앱을 만들거나 고친 뒤, 또는 만드는 프로그램을 다시 돌린 뒤에는 반드시
1. `python3 gipax-kr/ops/top100/apply.py` (빠진 것 채우기)
2. `python3 gipax-kr/ops/top100/q100.py --web --only 내가_만든_주소` (100가지로 재기)
를 돌리고, 틀린 항목을 고친 뒤 올린다. 기준은 `ops/top100/items.json`, 상품은 `ops/top100/REVENUE.md` 를 따른다. 기준을 느슨하게 해서 통과시키지 않는다.
새 홈, 앱, 상품을 기획할 때는 강점 300(`gipax-kr/ops/s300/STRENGTHS.md`)의 열두 갈래에서 하나씩 골라 넣는다: `python3 gipax-kr/ops/s300/build.py --pick S`
