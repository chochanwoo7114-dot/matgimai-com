# GIP 홈페이지 품질 운영 도구 (ops)

매일 실행:
```
git clone --depth 1 https://github.com/chochanwoo7114-dot/matgimai-com.git /tmp/m && cd /tmp/m/ops
python3 skills_audit.py --work /tmp/gipq --out ./out --clone --apply --browser
```
- 결과: out/report.md(점수표) · out/council_날짜.md(협의체 회의록) · out/changed.txt(자동 수정 파일)
- 수정 파일은 gip_guard 통과 후 GitHub 업로드로 배포하고, 다시 내려받아 일치 확인
- 원칙: 가짜 숫자·후기 금지, 해외 기업명 미노출, 투자 관련 "투자 권유 아님", 결제·로그인은 대표 직접
