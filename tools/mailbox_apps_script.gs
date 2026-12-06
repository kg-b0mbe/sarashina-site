/**
 * 茶話のお便りポスト（Google Apps Script）
 *
 * 使い方（くわしくは README の「お便りコーナー」）：
 *  1. Googleスプレッドシートを新しく作り、拡張機能 → Apps Script を開いて、このファイルの中身を貼る
 *  2. プロジェクトの設定 → スクリプト プロパティに TOKEN（読み出し用の合言葉）を追加する
 *  3. デプロイ → 新しいデプロイ → 種類「ウェブアプリ」、実行ユーザー「自分」、アクセス「全員」でデプロイし、URLを控える
 *
 * ・POST（茶話のページの投稿欄から）：お便りをシートに1行足すだけ。誰でも送れるが、読み出しはできない。
 * ・GET（Mac mini の updater/mailbox.py から）：TOKEN が合うときだけ、まだ取り出していないお便りを返し、取り出し済みに印を付ける。
 * シートは共有しない（運営者だけが見られる）。
 */
const SHEET = 'letters';
const MAX_PER_10MIN = 30;  // 荒らし対策：10分あたりに受け付ける数

function doPost(e) {
  try {
    const d = JSON.parse((e && e.postData && e.postData.contents) || '{}');
    if (d.hp) return out({ ok: true });  // 人には見えない欄に何か入っていたら、機械の投稿とみなして捨てる
    const text = String(d.text || '').trim().slice(0, 300);
    const name = String(d.name || '').trim().slice(0, 20);
    if (text.length < 5) return out({ ok: false, error: 'short' });
    const cache = CacheService.getScriptCache();
    const n = Number(cache.get('n') || 0);
    if (n >= MAX_PER_10MIN) return out({ ok: false, error: 'busy' });
    cache.put('n', String(n + 1), 600);
    const lock = LockService.getScriptLock();
    lock.waitLock(10000);
    try {
      sheet().appendRow([Utilities.getUuid(), new Date(), name, text, '']);
    } finally {
      lock.releaseLock();
    }
    return out({ ok: true });
  } catch (err) {
    return out({ ok: false, error: 'error' });
  }
}

function doGet(e) {
  const p = (e && e.parameter) || {};
  const token = PropertiesService.getScriptProperties().getProperty('TOKEN');
  if (!token || p.token !== token) return out({ ok: false, error: 'forbidden' });
  if (p.action !== 'fetch') return out({ ok: false, error: 'unknown action' });
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const sh = sheet();
    const rows = sh.getDataRange().getValues();
    const letters = [];
    for (let i = 1; i < rows.length && letters.length < 50; i++) {
      const r = rows[i];
      if (r[4]) continue;  // 取り出し済み
      letters.push({
        id: String(r[0]),
        at: Utilities.formatDate(new Date(r[1]), 'Asia/Tokyo', 'yyyy-MM-dd HH:mm'),
        name: String(r[2] || ''),
        text: String(r[3] || ''),
      });
      sh.getRange(i + 1, 5).setValue(new Date());
    }
    return out({ ok: true, letters: letters });
  } finally {
    lock.releaseLock();
  }
}

function sheet() {
  const ss = SpreadsheetApp.getActive();
  let sh = ss.getSheetByName(SHEET);
  if (!sh) {
    sh = ss.insertSheet(SHEET);
    sh.appendRow(['id', '受け取った日時', 'ラジオネーム', '本文', '取り出した日時']);
  }
  return sh;
}

function out(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
