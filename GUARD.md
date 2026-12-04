# GIP 오류 차단 규칙 (모든 에이전트 공통, 2026-12-04~)

결과물은 **gip_guard.py 검사에서 오류(FAIL) 0건일 때만** 송출·게시·커밋한다.
오류가 나오면 고친 뒤 다시 검사하고, 통과한 다음에 내보낸다.

```
git clone --depth 1 https://github.com/chochanwoo7114-dot/matgimai-com /tmp/guard
python3 /tmp/guard/gip_guard.py site <홈페이지 폴더>        # 링크·파일·JS·JSON·제목·고지문·실제 화면(브라우저 렌더링)
python3 /tmp/guard/gip_guard.py deploy <로컬> <저장소 클론>  # 배포본이 로컬과 바이트 단위로 같은지
python3 /tmp/guard/gip_guard.py model <model.json>          # 고객수×객단가=매출, 합계, 월 비중
python3 /tmp/guard/gip_guard.py text <원고.md ...>          # 칼럼·책·보도자료 원고
```

## 자체 크로스체크 5단계
1. 만든 직후 gip_guard 실행 → FAIL은 고치고 다시 실행
2. 숫자는 원자료(시트·공시·통계)와 한 번 더 대조
3. 업로드·게시는 "업로드 완료 확인 → 저장" 순서, 저장 후 실제 저장소·주소에서 다시 확인
4. 웹페이지는 실제 브라우저 화면(휴대폰 폭 포함)으로 확인
5. WARN(확인 필요)은 보고서에 그대로 적고, 추측으로 넘기지 않는다
