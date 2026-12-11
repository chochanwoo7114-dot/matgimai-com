/* 데일리머니·경제투데이 기사 하단 한 줄 배너 — 기사 내용의 낱말로 맞는 무료 도구를 고름.
   기사 템플릿 하단에 한 줄:  <div id="gip-dm"></div><script src="https://matgimai.com/promo/dm-banner.js" defer></script> */
(function () {
  var box = document.getElementById('gip-dm');
  if (!box) return;
  var t = (document.querySelector('article') || document.body).innerText || '';
  var M = [
    [/지원금|보조금|바우처|복지|수당/, '우리 가족이 받을 정부 지원금, 3분 무료 조회', 'https://bojo24.co.kr/', 'bojo24'],
    [/정책자금|소상공인|중소기업|창업|융자/, '우리 회사에 맞는 정책자금, 1분 자격 진단', 'https://policyfund.co.kr/', 'policyfund'],
    [/해킹|보안|개인정보 유출|랜섬/, '작은 회사 보안, 3분 무료 자가 진단', 'https://gipguard.kr/', 'gipguard'],
    [/대출|금리|이자|적금|예금/, '대출 이자·적금 이자, 무료 계산표로 바로 확인', 'https://baroapp.kr/calc/', 'baroapp'],
    [/용돈|자녀|어린이|청소년/, '우리 아이 금융 감각, 1분 무료 진단', 'https://kidsmoneyai.com/', 'kidsmoney'],
    [/자동화|AI|인공지능|업무/, '반복 업무 1개, 무료로 먼저 자동화', 'https://bizauto.co.kr/', 'bizauto'],
    [/부모|은퇴|노후|자서전/, '부모님 이야기를 책으로, 질문 20개 무료', 'https://www.gipax.kr/onelifebook', 'onelifebook']
  ];
  var hit = null;
  for (var i = 0; i < M.length; i++) if (M[i][0].test(t)) { hit = M[i]; break; }
  if (!hit) hit = M[0];
  var u = hit[2] + (hit[2].indexOf('?') < 0 ? '?' : '&') + 'utm_source=' + encodeURIComponent(location.hostname) + '&utm_medium=article&utm_campaign=' + hit[3];
  box.innerHTML = '<a href="' + u + '" style="display:block;margin:20px 0;padding:14px 16px;border:1px solid #1E3F2C33;border-radius:10px;background:#F8F5EE;color:#1E3F2C;font-weight:700;text-decoration:none;line-height:1.5">' +
    '<span style="color:#C2553A;font-size:13px">GIP 무료 도구</span><br>' + hit[1] + ' →</a>';
})();
