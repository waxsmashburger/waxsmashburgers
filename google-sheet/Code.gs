/**
 * Saves WAX catering requests and contact messages to this spreadsheet and emails you each one.
 * Open the Sheet, then Extensions > Apps Script, and paste this in.
 */
var NOTIFY = ''; // Email for new requests. Empty = the Google account that owns this script.
var QUOTE_TAB = 'Quote requests';
var QUOTE_COLUMNS = ['Received', 'Status', 'Event', 'Event date', 'Guests', 'ZIP', 'Name', 'Phone', 'Notes', 'Page', 'Source', 'Campaign', 'ID'];
var CONTACT_TAB = 'Messages';
var CONTACT_COLUMNS = ['Received', 'Status', 'Topic', 'Name', 'Email', 'Phone', 'Message', 'Page', 'Source', 'Campaign', 'ID'];

function doPost(e) {
  try {
    var d = JSON.parse(e.postData.contents);
    if (d.website) return reply({ ok: true }); // hidden field only bots fill in
    var contact = d.form === 'contact';
    var problem = contact ? checkContact(d) : checkQuote(d);
    if (problem) return reply({ ok: false, error: problem });
    var isNew = contact ? save(CONTACT_TAB, CONTACT_COLUMNS, contactRow(d), d.id) : save(QUOTE_TAB, QUOTE_COLUMNS, quoteRow(d), d.id);
    if (isNew) notify(d, contact);
    return reply({ ok: true });
  } catch (err) {
    console.error(err);
    return reply({ ok: false, error: 'not saved' });
  }
}

function checkContact(d) {
  if (!d.id || !d.name || !d.topic || !d.message) return 'missing field';
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(d.email)) return 'bad email';
  return '';
}

function checkQuote(d) {
  if (!d.id || !d.event || !d.name) return 'missing field';
  if (!/^\d{4}-\d{2}-\d{2}$/.test(d.date)) return 'bad date';
  if (!/^\d{1,5}$/.test(d.guests) || Number(d.guests) < 1) return 'bad guests';
  if (!/^\d{5}$/.test(d.zip)) return 'bad zip';
  if (String(d.phone).replace(/\D/g, '').replace(/^1(?=\d{10}$)/, '').length !== 10) return 'bad phone';
  return '';
}

function quoteRow(d) {
  return [new Date(), 'New', text(d.event), text(d.date), Number(d.guests), text(d.zip), text(d.name), text(d.phone),
    text(d.notes), text(d.page), text(d.source), text(d.campaign), text(d.id)];
}

function contactRow(d) {
  return [new Date(), 'New', text(d.topic), text(d.name), text(d.email), text(d.phone), text(d.message),
    text(d.page), text(d.source), text(d.campaign), text(d.id)];
}

function save(tab, columns, row, id) {
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var book = SpreadsheetApp.getActiveSpreadsheet();
    var sheet = book.getSheetByName(tab) || book.insertSheet(tab);
    if (sheet.getLastRow() === 0) {
      sheet.appendRow(columns);
      sheet.setFrozenRows(1);
    }
    var last = sheet.getLastRow();
    if (last > 1) {
      var ids = sheet.getRange(2, columns.length, last - 1, 1).getValues();
      for (var i = 0; i < ids.length; i++) if (String(ids[i][0]) === String(id)) return false; // a retry
    }
    sheet.appendRow(row);
    SpreadsheetApp.flush();
    return true;
  } finally {
    lock.releaseLock();
  }
}

// Leading apostrophe keeps ZIPs intact and stops anyone submitting a formula.
function text(v) {
  v = String(v == null ? '' : v).slice(0, 5000);
  return v ? "'" + v : '';
}

function notify(d, contact) {
  try {
    var to = NOTIFY || Session.getEffectiveUser().getEmail();
    if (contact) {
      MailApp.sendEmail(to, 'Website message: ' + d.topic,
        ['From: ' + d.name, 'Email: ' + d.email, 'Phone: ' + (d.phone || 'none'), '', d.message].join('\n'), { replyTo: d.email });
      return;
    }
    MailApp.sendEmail(to, 'Catering request: ' + d.event + ', ' + d.guests + ' guests, ' + d.date,
      ['Name: ' + d.name, 'Phone: ' + d.phone, 'Event: ' + d.event, 'Date: ' + d.date, 'Guests: ' + d.guests, 'ZIP: ' + d.zip,
        'Notes: ' + (d.notes || 'none'), 'Came from: ' + (d.source || 'direct')].join('\n'));
  } catch (err) {
    console.error(err); // the row is already saved
  }
}

function reply(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
