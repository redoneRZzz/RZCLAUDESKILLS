/**
 * rzstatapp — new Firebase Auth users per day, for ANY Firebase project.
 *
 * Counts Auth account creations (sign-ups), the closest signal Firebase holds.
 * It does NOT count Play installs (use Play Console for those).
 * Read-only. Zero dependencies (Node 18+). Never prints the key.
 *
 *   node stats_signups.js --key <service-account.json> [--project <id>] [--days 60|all]
 *                         [--breaks 2026-11-16,2026-11-24]
 *
 *   --key      service-account JSON with Firebase Auth read access (required)
 *   --project  Firebase project id (default: project_id inside the key)
 *   --days     window to show (default 60; "all" = since the first sign-up)
 *   --breaks   comma-separated dates (YYYY-MM-DD) that start a new period;
 *              prints sign-ups and average per day for each period
 *              (use release dates and listing-change dates)
 */

const fs = require('fs');
const crypto = require('crypto');

const args = {};
for (let i = 2; i < process.argv.length; i++) {
  const a = process.argv[i];
  if (a.startsWith('--')) args[a.slice(2)] = process.argv[i + 1] && !process.argv[i + 1].startsWith('--') ? process.argv[++i] : true;
}
if (!args.key || !fs.existsSync(args.key)) {
  console.error('Usage: node stats_signups.js --key <service-account.json> [--project id] [--days 60|all] [--breaks d1,d2]');
  process.exit(1);
}
const sa = JSON.parse(fs.readFileSync(args.key, 'utf8'));
if (sa.type !== 'service_account') { console.error('Not a service-account key file.'); process.exit(1); }
const PROJECT_ID = args.project || sa.project_id;
const daysArg = String(args.days || '60').toLowerCase();
const WINDOW = daysArg === 'all' ? Infinity : parseInt(daysArg, 10);
if (daysArg !== 'all' && !Number.isFinite(WINDOW)) { console.error('--days must be a number or "all"'); process.exit(1); }
const BREAKS = (args.breaks && args.breaks !== true ? String(args.breaks).split(',') : []).map((s) => s.trim()).filter(Boolean).sort();

const b64url = (buf) => Buffer.from(buf).toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');

async function getAccessToken() {
  const now = Math.floor(Date.now() / 1000);
  const header = b64url(JSON.stringify({ alg: 'RS256', typ: 'JWT' }));
  const claim = b64url(JSON.stringify({
    iss: sa.client_email, scope: 'https://www.googleapis.com/auth/cloud-platform',
    aud: 'https://oauth2.googleapis.com/token', iat: now, exp: now + 3600,
  }));
  const sig = b64url(crypto.createSign('RSA-SHA256').update(`${header}.${claim}`).sign(sa.private_key));
  const res = await fetch('https://oauth2.googleapis.com/token', {
    method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({ grant_type: 'urn:ietf:params:oauth:grant-type:jwt-bearer', assertion: `${header}.${claim}.${sig}` }),
  });
  const body = await res.json();
  if (!res.ok) throw new Error(`token exchange failed (${res.status}): ${body.error || ''} ${body.error_description || ''}`);
  return body.access_token;
}

async function fetchAllUsers(token) {
  const users = [];
  let pageToken = '';
  for (;;) {
    const url = new URL(`https://identitytoolkit.googleapis.com/v1/projects/${PROJECT_ID}/accounts:batchGet`);
    url.searchParams.set('maxResults', '500');
    if (pageToken) url.searchParams.set('nextPageToken', pageToken);
    const res = await fetch(url, { headers: { Authorization: `Bearer ${token}` } });
    const body = await res.json();
    if (!res.ok) throw new Error(`accounts:batchGet failed (${res.status}): ${body?.error?.message || 'unknown'}`);
    for (const u of body.users || []) {
      // keep only what the stats need: no emails, phones or names
      users.push({ createdAt: Number(u.createdAt), providers: (u.providerUserInfo || []).map((p) => p.providerId) });
    }
    pageToken = body.nextPageToken;
    if (!pageToken) return users;
  }
}

const dayKey = (ms) => {
  const d = new Date(Number(ms));
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
};

(async () => {
  const users = await fetchAllUsers(await getAccessToken());
  if (users.length === 0) { console.log(`No Auth users in project ${PROJECT_ID}.`); return; }

  const counts = new Map();
  const providers = new Map();
  let firstMs = Infinity, lastMs = 0;
  for (const u of users) {
    if (!Number.isFinite(u.createdAt)) continue;
    firstMs = Math.min(firstMs, u.createdAt); lastMs = Math.max(lastMs, u.createdAt);
    const k = dayKey(u.createdAt);
    counts.set(k, (counts.get(k) || 0) + 1);
  }

  const today = new Date(); today.setHours(0, 0, 0, 0);
  const firstDay = new Date(firstMs); firstDay.setHours(0, 0, 0, 0);
  const spanDays = Math.floor((today - firstDay) / 86400000) + 1;
  const shown = Math.min(spanDays, WINDOW);
  const startMs = today.getTime() - (shown - 1) * 86400000;

  for (const u of users) {
    if (u.createdAt < startMs) continue;
    const p = u.providers[0] || 'anonymous/none';
    providers.set(p, (providers.get(p) || 0) + 1);
  }

  const rows = [];
  for (let i = shown - 1; i >= 0; i--) {
    const k = dayKey(today.getTime() - i * 86400000);
    rows.push([k, counts.get(k) || 0]);
  }
  const total = rows.reduce((a, [, n]) => a + n, 0);
  const peak = rows.reduce((a, r) => (r[1] > a[1] ? r : a), ['-', 0]);
  const max = Math.max(1, ...rows.map((r) => r[1]));

  console.log(`\nNew Firebase Auth users per day  (project ${PROJECT_ID})`);
  console.log('='.repeat(56));
  for (const [d, n] of rows) console.log(`${d}  ${String(n).padStart(4)}  ${'#'.repeat(Math.round((n / max) * 30))}`);
  console.log('='.repeat(56));
  console.log(`Window            : last ${shown} day(s)`);
  console.log(`Sign-ups in window: ${total}  (avg ${(total / shown).toFixed(2)}/day)`);
  console.log(`Peak day          : ${peak[0]} with ${peak[1]}`);
  console.log(`Total users ever  : ${users.length}`);
  console.log(`First / latest    : ${new Date(firstMs).toISOString().slice(0, 16)} / ${new Date(lastMs).toISOString().slice(0, 16)} UTC`);
  console.log(`Lifetime average  : ${(users.length / spanDays).toFixed(2)}/day over ${spanDays} day(s)`);

  // last 7 days vs the 7 before, and last 28 vs the 28 before
  const sumRange = (from, to) => rows.slice(Math.max(0, rows.length - from), rows.length - to).reduce((a, [, n]) => a + n, 0);
  if (rows.length >= 14) console.log(`Last 7d vs prior 7d  : ${sumRange(7, 0)} vs ${sumRange(14, 7)}`);
  if (rows.length >= 56) console.log(`Last 28d vs prior 28d: ${sumRange(28, 0)} vs ${sumRange(56, 28)}`);

  console.log('\nSign-ups by provider (window):');
  for (const [p, n] of [...providers].sort((a, b) => b[1] - a[1])) console.log(`  ${p.padEnd(16)} ${n}`);

  if (BREAKS.length) {
    console.log('\nPeriods (split at --breaks):');
    const edges = [rows[0][0], ...BREAKS.filter((b) => b > rows[0][0] && b <= rows[rows.length - 1][0])];
    for (let i = 0; i < edges.length; i++) {
      const from = edges[i];
      const to = edges[i + 1];
      const part = rows.filter(([d]) => d >= from && (!to || d < to));
      const s = part.reduce((a, [, n]) => a + n, 0);
      console.log(`  ${part[0][0]} .. ${part[part.length - 1][0]}  ${String(s).padStart(4)} sign-ups  ${(s / part.length).toFixed(2)}/day  (${part.length} d)`);
    }
  }
  console.log('');
})().catch((err) => {
  console.error('\nFailed:', err.message);
  if (/PERMISSION_DENIED|INSUFFICIENT_PERMISSION|\(40[13]\)/.test(err.message)) {
    console.error(`\nThe service account cannot read Auth users of ${PROJECT_ID}. It needs the role roles/firebaseauth.viewer (ask the owner before any IAM change).`);
  }
  process.exit(1);
});
