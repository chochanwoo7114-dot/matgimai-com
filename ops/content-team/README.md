# GIP 콘텐츠팀 (2026-12-10 구성)

24개 홈페이지에 매번 같은 기준을 적용하는 6인 팀입니다. 모두 무료 도구만 씁니다.

| 담당 | 도구 | 하는 일 | 파일 |
|---|---|---|---|
| 1. 디자인 | frontend-design 원칙 + SVG | 브랜드 마크·배너, 같은 톤 유지 | marks/ |
| 2. 영상 | Remotion (React 영상) | 홈페이지별 15초 세로 소개 영상(쇼츠·릴스·스레드용) | video/ |
| 3. 검수 | Playwright | 30가지 품질 검사 + 배너 마크 전수 점검 | qa_marks.py, /home/claude/qa/qa30.py |
| 4. 보안 | 보안 점검 스크립트 | 비밀키 노출·혼합 콘텐츠·새 창 링크·referrer 정책 점검/자동 수정 | security/sec_check.py |
| 5. 개발·배포 | Claude Code (git) | 12개 저장소 수정·커밋·배포, claude.ai 39페이지 게시 | — |
| 6. 보고 | Discord 웹후크 | 결과 요약을 디스코드 채널로 전송 | report/discord_report.py |
| + 스킬 | skill-creator | 위 순서를 스킬로 묶어 매번 같은 방식으로 실행 | gip-content-team.skill |

## 작업 순서 (매번 동일)
1. 디자인: 마크 누락·대체 글자 사각형 찾기 → 새 마크 제작 → 배너 연결
2. 보안: `python3 security/sec_check.py <저장소들> --fix`
3. 영상: `cd video && node render.mjs [사이트키...]` (사이트 정보는 video/src/sites.json)
4. 검수: qa30 (30가지) + qa_marks (마크 936칸) → 통과해야 배포
5. 배포: 저장소 커밋·푸시, claude.ai 페이지 게시
6. 보고: 디스코드 + 저장 파일

## 원칙
- 투자 권유·수익 보장 문구 금지, 투자 교육 사이트는 면책 문구 필수
- 모든 영상 끝에 "더 자세한 기사는 thedailymoney.com에서 확인"
- 비밀번호·키는 파일에 저장하지 않음 (웹후크도 환경변수로만)
