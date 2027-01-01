/**
 * GIP 상담 접수기: 홈페이지 신청서를 이 표와 대표 메일로 바로 받습니다.
 * @OnlyCurrentDoc
 */
var HEAD = ['받은 때', '접수번호', '제목', '이름', '연락처', '내용', '접수한 화면', '상태', '끝난 날'];
var MAX = 6000, PER_MIN = 20;

function sheet_() {
  var s = SpreadsheetApp.getActive().getSheets()[0];
  if (s.getLastRow() === 0) { s.appendRow(HEAD); s.setFrozenRows(1); }
  return s;
}
function out_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
function txt_(v, n) { return String(v == null ? '' : v).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, '').slice(0, n); }
function cell_(v) { return /^[=+\-@\t\d]/.test(v) ? "'" + v : v; }
function pick_(d, names) { for (var i = 0; i < names.length; i++) if (d[names[i]]) return txt_(d[names[i]], 200); return ''; }

function doGet() { return out_({ ok: true }); }

function doPost(e) {
  try {
    var raw = e && e.postData && e.postData.contents || '';
    var big = raw.length > MAX * 3;
    if (!raw || raw.length > 15e6 || (big && raw.indexOf('"_files":[') < 0)) return out_({ success: false, message: '내용이 너무 깁니다.' });
    if (e.parameter && e.parameter.k) return bank_({ key: e.parameter.k, text: raw }); // 휴대폰 입금 알림: 글을 그대로 보낸다
    if (e.parameter && e.parameter.pp) return paypalHook_(e.parameter.pp, raw); // 페이팔 결제 통보
    var d = JSON.parse(raw);
    if (!d || typeof d !== 'object' || Array.isArray(d)) return out_({ success: false });
    var q = orderPost_(d); if (q) return q; // 계좌이체 주문: gipax-kr/ops/bank/Order.gs
    if (d._honey) return out_({ success: true });
    var body = Object.keys(d).slice(0, 40).filter(function (k) { return k.charAt(0) !== '_'; })
      .map(function (k) { return txt_(k, 60) + ': ' + txt_(typeof d[k] === 'object' ? JSON.stringify(d[k]) : d[k], 3000); }).join('\n').slice(0, MAX);
    var files = files_(d._files);
    if (files === null) return out_({ success: false, message: '받을 수 없는 파일입니다. PDF, 한글, 워드, 사진 파일로 보내 주세요.' });
    if (big && !files.length) return out_({ success: false, message: '내용이 너무 깁니다.' });
    if (body.length < 5) return out_({ success: false, message: '내용이 비어 있습니다.' });
    var c = CacheService.getScriptCache(), key = 'm' + Math.floor(Date.now() / 60000), n = Number(c.get(key) || 0);
    if (n >= PER_MIN) return out_({ success: false, message: '잠시 뒤 다시 보내 주세요.' });
    c.put(key, String(n + 1), 120);

    var id = txt_(d['접수번호'], 40) || 'G' + Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyMMdd-HHmmss');
    var title = txt_(d._subject, 200).replace(/[\r\n]+/g, ' ') || '[GIP 접수] ' + id;
    var who = pick_(d, ['이름', '담당자', '신청자', '이름 (필수)', 'name']), tel = pick_(d, ['연락처', '전화', '이메일', '전화번호', '연락처 (필수)', 'tel', 'email', 'contact']);
    var lock = LockService.getScriptLock(); lock.waitLock(8000);
    try {
      var s = sheet_();
      s.appendRow([Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd HH:mm:ss'), id, title, who, tel, body, pick_(d, ['접수 페이지', '접수한 홈', 'page']), '새 접수', ''].map(function (v) { return cell_(String(v)); }));
      clean_(s);
    } finally { lock.releaseLock(); }
    var mailed = false;
    try {
      var o = { name: 'GIP 상담 접수' }, m = (pick_(d, ['이메일', '메일', 'email']) || tel).match(/^[^\s@<>,;]+@[^\s@<>,;]+\.[^\s@<>,;]+$/);
      if (m) o.replyTo = m[0];
      if (files.length) o.attachments = files;
      if (MailApp.getRemainingDailyQuota() > 0) { MailApp.sendEmail('chochanwoo7114@gmail.com', title, body, o); mailed = true; }
    } catch (x) { console.error('메일 실패'); }
    try { if (o && o.replyTo) ack_(o.replyTo, id, c); } catch (x) { console.error('접수 확인 메일 실패'); }
    if (files.length && !mailed) return out_({ success: false, message: '서류를 보내지 못했습니다.' });
    return out_({ success: true, id: id, files: files.length });
  } catch (x) { console.error(String(x && x.message)); return out_({ success: false, message: '접수하지 못했습니다.' }); }
}

/* 신청한 분께 바로 가는 접수 확인. 손님이 적은 글은 넣지 않고(남의 주소로 글을 보내는 데 쓰이지 않게), 주소마다 하루 한 번, 하루 메일 한도가 40통 넘게 남았을 때만 보낸다. 광고는 넣지 않는다. */
function ack_(to, id, c) {
  var k = 'ack' + to.toLowerCase();
  if (k.length > 200 || c.get(k) || MailApp.getRemainingDailyQuota() <= 40) return;
  c.put(k, '1', 21600);
  MailApp.sendEmail(to, '[접수 확인] ' + id.replace(/[^0-9A-Za-z가-힣-]/g, '').slice(0, 30) + ' 잘 받았습니다', '보내 주신 내용을 잘 받았습니다.\n\n영업일 하루 안에 담당자가 이 메일 주소로 답을 드립니다. 급하시면 02-783-3114로 전화해 주세요(평일 낮).\n\n더 알려 주실 것이 있으면 이 메일에 답장해 주세요. 주민등록번호와 계좌번호는 적지 말아 주세요.\n신청하신 적이 없다면 이 메일은 지우셔도 됩니다.\n\n국회일보사, 대표 조찬우\n서울 강남구 강남대로92길 31, 6층 6107호', { name: '국회일보사 고객센터', replyTo: 'news@dailypress.co.kr' });
}

/* 지역 본부장 서류: 정해진 형식 4개까지만 메일에 붙입니다. 파일 머리글이 형식과 다르면 받지 않습니다. */
function files_(a) {
  if (a == null) return [];
  if (!Array.isArray(a) || a.length > 4) return null;
  var T = { pdf: ['application/pdf', '25504446'], jpg: ['image/jpeg', 'ffd8ff'], jpeg: ['image/jpeg', 'ffd8ff'], png: ['image/png', '89504e47'],
    hwp: ['application/x-hwp', 'd0cf11e0'], hwpx: ['application/hwp+zip', '504b0304'], docx: ['application/vnd.openxmlformats-officedocument.wordprocessingml.document', '504b0304'] }, r = [], sum = 0;
  for (var i = 0; i < a.length; i++) {
    var f = a[i] || {}, n = txt_(f.name, 90).replace(/[\\\/:*?"<>|\r\n]/g, '_'), t = T[(n.split('.').pop() || '').toLowerCase()];
    if (!t) return null;
    var b; try { b = Utilities.base64Decode(String(f.b64 || '')); } catch (x) { return null; }
    var h = b.slice(0, 4).map(function (v) { return ('0' + (v & 255).toString(16)).slice(-2); }).join('');
    sum += b.length;
    if (h.indexOf(t[1]) !== 0 || sum > 10.5e6) return null;
    r.push(Utilities.newBlob(b, t[0], n));
  }
  return r;
}

/* 끝난 날을 적고 1년이 지난 줄은 지웁니다. */
function clean_(s) {
  var n = s.getLastRow(); if (n < 2) return;
  var v = s.getRange(2, 9, n - 1, 1).getValues(), old = Date.now() - 365 * 864e5;
  for (var i = v.length - 1; i >= 0; i--) { var t = v[i][0] && new Date(v[i][0]).getTime(); if (t && t < old) s.deleteRow(i + 2); }
}

/* 처음 한 번 허용할 때 누르는 함수 */
function setup() { sheet_(); return MailApp.getRemainingDailyQuota(); }
