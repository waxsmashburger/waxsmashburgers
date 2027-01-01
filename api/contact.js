// POST /api/contact: emails a catering quote request or a contact message to WAX.
//
// Environment variables (Vercel > Project > Settings > Environment Variables):
//   RESEND_API_KEY  API key from resend.com
//   CONTACT_TO      inbox that receives the emails (comma-separate several)
//   CONTACT_FROM    sender on a domain verified in Resend, e.g. "WAX website <hello@waxsmashburgers.com>"
//
// Until RESEND_API_KEY and CONTACT_TO are set it answers 503, and the page asks the visitor
// to try again or call.

import '../website/js/catering-rules.js';

const RULES = globalThis.WAX_CATERING;

const LIMITS = {
  name: 100, email: 200, phone: 40, topic: 100, message: 5000,
  event: 100, date: 20, guests: 10, start: 5, end: 5, city: 80, notes: 3000, heard: 60,
  page: 200, source: 200, campaign: 200,
};

const clean = (v, max) => String(v ?? '').replace(/\r\n?/g, '\n').trim().slice(0, max);
const oneLine = (v) => v.replace(/\s+/g, ' ');
const escape = (s) => s.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const formatPhone = (s) => {
  const d = s.replace(/\D/g, '').replace(/^1(?=\d{10}$)/, '');
  return d.length === 10 ? `(${d.slice(0, 3)}) ${d.slice(3, 6)}-${d.slice(6)}` : s;
};
const isEmail = (s) => /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(s);

function allowedOrigin(req) {
  const origin = req.headers.origin;
  if (!origin) return true; // same-origin form posts from some browsers omit it
  try {
    const host = new URL(origin).hostname;
    return host === 'waxsmashburgers.com' || host.endsWith('.waxsmashburgers.com') ||
      host.endsWith('.vercel.app') || host === 'localhost' || host === '127.0.0.1';
  } catch {
    return false;
  }
}

function readBody(req) {
  let body = req.body;
  if (typeof body === 'string') {
    try { body = JSON.parse(body); } catch { body = {}; }
  }
  return body && typeof body === 'object' ? body : {};
}

function buildEmail(d) {
  const rows = (pairs) => pairs.filter(([, v]) => v);
  const footer = [['Page', d.page], ['Came from', [d.source, d.campaign].filter(Boolean).join(' / ')]];

  if (d.form === 'contact') {
    const fields = rows([['Name', d.name], ['Email', d.email], ['Phone', d.phone], ['Topic', d.topic], ['Heard about us', d.heard]]);
    return {
      subject: `[waxsmashburgers.com] ${oneLine(d.topic)} from ${oneLine(d.name)}`,
      replyTo: d.email,
      fields, message: d.message, footer: rows(footer),
    };
  }

  const [y, m, day] = d.date.split('-');
  const date = y && m && day ? `${+m}/${+day}/${y}` : d.date;
  const span = RULES.span(d.date, d.start, d.end);
  const time = `${RULES.time(d.start)} to ${RULES.time(d.end)}${span && span.overnight ? ' (next day)' : ''}`;
  const under = RULES.underMinimum(d.guests, d.date, d.start, d.end);
  const fields = rows([
    ...(under ? [['Minimum', `Under minimum: ${d.guests} guests ${RULES.duringBooth(d.date, d.start, d.end) ? 'during booth hours' : 'outside booth hours'} (minimum ${RULES.minFor(d.date, d.start, d.end)})`]] : []),
    ['Event', d.event], ['Date', date], ['Time', time], ['Guests', d.guests], ['City', d.city],
    ['Name', d.name], ['Phone', d.phone], ['Email', d.email], ['Heard about us', d.heard],
  ]);
  return {
    subject: `[waxsmashburgers.com] Catering quote${under ? ' [Under minimum]' : ''}: ${oneLine(d.event)}, ${date}, ${d.guests} guests`,
    replyTo: d.email,
    fields, message: d.notes, footer: rows(footer),
  };
}

function render({ fields, message, footer }) {
  const text = [
    ...fields.map(([k, v]) => `${k}: ${v}`),
    ...(message ? ['', message] : []),
    '', ...footer.map(([k, v]) => `${k}: ${v}`),
  ].join('\n');

  const tr = ([k, v]) => `<tr><td style="padding:4px 16px 4px 0;color:#666;vertical-align:top">${escape(k)}</td><td style="padding:4px 0">${escape(v)}</td></tr>`;
  const html = `<div style="font:15px/1.5 -apple-system,Segoe UI,Arial,sans-serif;color:#222">
<table style="border-collapse:collapse">${fields.map(tr).join('')}</table>
${message ? `<p style="white-space:pre-wrap;margin:16px 0">${escape(message)}</p>` : ''}
<p style="color:#888;font-size:13px;margin-top:24px">${footer.map(([k, v]) => `${escape(k)}: ${escape(v)}`).join('<br>')}</p>
</div>`;
  return { text, html };
}

export default async function handler(req, res) {
  if (req.method !== 'POST') {
    res.setHeader('Allow', 'POST');
    return res.status(405).json({ ok: false, error: 'Use POST.' });
  }
  if (!allowedOrigin(req)) return res.status(403).json({ ok: false, error: 'Not allowed.' });

  const raw = readBody(req);

  // Honeypot: real visitors never fill the hidden "website" field. Pretend it worked.
  if (clean(raw.website, 200)) return res.status(200).json({ ok: true });

  const d = { form: raw.form === 'contact' ? 'contact' : 'quote' };
  for (const [k, max] of Object.entries(LIMITS)) d[k] = clean(raw[k], max);
  d.phone = formatPhone(d.phone);

  const missing = d.form === 'contact'
    ? ['name', 'email', 'topic', 'message'].filter((k) => !d[k])
    : ['event', 'date', 'guests', 'start', 'end', 'city', 'name', 'phone', 'email', 'notes'].filter((k) => !d[k]);
  if (missing.length) return res.status(400).json({ ok: false, error: `Missing: ${missing.join(', ')}` });
  if (!isEmail(d.email)) return res.status(400).json({ ok: false, error: 'Check the email address.' });

  const { RESEND_API_KEY, CONTACT_TO, CONTACT_FROM } = process.env;
  if (!RESEND_API_KEY || !CONTACT_TO) {
    return res.status(503).json({ ok: false, error: 'Email is not set up yet.' });
  }

  const mail = buildEmail(d);
  const { text, html } = render(mail);
  const payload = {
    from: CONTACT_FROM || 'WAX website <onboarding@resend.dev>',
    to: CONTACT_TO.split(',').map((s) => s.trim()).filter(Boolean),
    subject: mail.subject,
    text, html,
    ...(mail.replyTo ? { reply_to: mail.replyTo } : {}),
  };

  try {
    const r = await fetch('https://api.resend.com/emails', {
      method: 'POST',
      headers: { Authorization: `Bearer ${RESEND_API_KEY}`, 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
      signal: AbortSignal.timeout(10000),
    });
    if (!r.ok) {
      console.error('Resend error', r.status, await r.text().catch(() => ''));
      return res.status(502).json({ ok: false, error: 'Could not send right now.' });
    }
    return res.status(200).json({ ok: true });
  } catch (err) {
    console.error('Resend request failed', err);
    return res.status(502).json({ ok: false, error: 'Could not send right now.' });
  }
}
