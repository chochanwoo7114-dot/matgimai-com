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
    if (!raw || raw.length > MAX * 3) return out_({ success: false, message: '내용이 너무 깁니다.' });
    var d = JSON.parse(raw);
    if (!d || typeof d !== 'object' || Array.isArray(d)) return out_({ success: false });
    if (d._honey) return out_({ success: true });
    var body = Object.keys(d).slice(0, 40).filter(function (k) { return k.charAt(0) !== '_'; })
      .map(function (k) { return txt_(k, 60) + ': ' + txt_(typeof d[k] === 'object' ? JSON.stringify(d[k]) : d[k], 3000); }).join('\n').slice(0, MAX);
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
    try {
      var o = { name: 'GIP 상담 접수' }, m = tel.match(/^[^\s@<>,;]+@[^\s@<>,;]+\.[^\s@<>,;]+$/);
      if (m) o.replyTo = m[0];
      if (MailApp.getRemainingDailyQuota() > 0) MailApp.sendEmail('chochanwoo7114@gmail.com', title, body, o);
    } catch (x) { console.error('메일 실패'); }
    return out_({ success: true, id: id });
  } catch (x) { console.error(String(x && x.message)); return out_({ success: false, message: '접수하지 못했습니다.' }); }
}

/* 끝난 날을 적고 1년이 지난 줄은 지웁니다. */
function clean_(s) {
  var n = s.getLastRow(); if (n < 2) return;
  var v = s.getRange(2, 9, n - 1, 1).getValues(), old = Date.now() - 365 * 864e5;
  for (var i = v.length - 1; i >= 0; i--) { var t = v[i][0] && new Date(v[i][0]).getTime(); if (t && t < old) s.deleteRow(i + 2); }
}

/* 처음 한 번 허용할 때 누르는 함수 */
function setup() { sheet_(); return MailApp.getRemainingDailyQuota(); }
