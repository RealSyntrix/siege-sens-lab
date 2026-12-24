// Daily aim challenge leaderboard.
// GET    /api/leaderboard  -> today's top scores (UTC day)
// POST   /api/leaderboard  -> submit a run: { day, name, ms: [20 numbers or null], token }
//                             the server works the score out itself and keeps one best score per player per day
// DELETE /api/leaderboard  -> remove an entry: { day, id }, needs header x-admin = LB_ADMIN env var
//
// A player is the random token their browser keeps, so people sharing a network don't overwrite each other.
// A network can add at most PER_NET players a day. Both are only ever stored scrambled with a random secret that is
// made fresh each day and then deleted, so nothing here (including the public ids) leads back to an IP address.
// Preview deploys use their own store, so testing never touches the real leaderboard.
import { getStore } from '@netlify/blobs';
import { createHash, randomBytes, timingSafeEqual } from 'node:crypto';

export const config = { path: '/api/leaderboard' };

const TARGETS = 20, MIN_MS = 120, MAX_MS = 5000, TOP = 20, PER_NET = 8, KEEP_DAYS = 30, STALE_MS = 60e3;
const ORIGIN_OK = /^https:\/\/((www\.)?siegesenslab\.com|([a-z0-9-]+--)?sweet-marshmallow-3d34dd\.netlify\.app)$/;
const BLOCK = /(fuck|fuk|shit|bitch|cunt|nigg|faggot|fag$|^fag|retard|^i?rap(e|ist|ing)|nazi|hitler|porn|dick|pussy|whore|slut|^kys|kys$|kkk)/i;

// same formula as the page: 100 per hit, plus up to 200 for speed (full bonus under 0.15 s, none at 1.65 s)
export const pts = (ms) => (ms == null ? 0 : 100 + Math.round(Math.max(0, Math.min(1500, 1650 - ms)) / 7.5));

const json = (body, status = 200, headers = { 'cache-control': 'no-store' }) =>
  new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json', ...headers } });
const dayOf = (t) => new Date(t).toISOString().slice(0, 10);
const same = (a, b) => { const h = (x) => createHash('sha256').update(x).digest(); return timingSafeEqual(h(a), h(b)); };

// the day's random secret; the first request of the day makes it
async function secret(store, day) {
  const key = `salt/${day}`;
  let v = await store.get(key);
  if (!v) {
    await store.set(key, randomBytes(24).toString('hex'), { onlyIfNew: true });
    v = await store.get(key);
    try { await tidy(store, day); } catch {}
  }
  return v;
}

async function rows(store, day) {
  const out = [];
  for await (const page of store.list({ prefix: `d/${day}/`, paginate: true })) {
    const got = await Promise.all(page.blobs.map((b) => store.get(b.key, { type: 'json' })));
    got.forEach((r, i) => r && out.push({ id: page.blobs[i].key.split('/').pop(), ...r }));
  }
  return out.sort((a, b) => b.score - a.score || a.at - b.at);
}
const board = (day, all) => ({ day, players: all.length, top: all.slice(0, TOP).map(({ id, name, score, hits, avg }) => ({ id, name, score, hits, avg })) });
const saveBoard = (store, b) => store.setJSON(`board/${b.day}`, { ...b, at: Date.now() });

// when a new day starts: drop earlier days' secrets and network records, and scores older than KEEP_DAYS
async function tidy(store, day) {
  const cut = dayOf(Date.now() - KEEP_DAYS * 864e5);
  for (const [prefix, old] of [['salt/', (d) => d < day], ['net/', (d) => d < day], ['board/', (d) => d < day], ['d/', (d) => d < cut]])
    for await (const page of store.list({ prefix, paginate: true }))
      await Promise.all(page.blobs.filter((b) => old(b.key.split('/')[1])).map((b) => store.delete(b.key)));
}

export default async (req, context) => {
  const ctx = context?.deploy?.context || 'production';
  const store = getStore({ name: ctx === 'production' ? 'leaderboard' : `leaderboard-${ctx}`, consistency: 'strong' });
  const day = dayOf(Date.now());

  if (req.method === 'GET') {
    // one small read for most visitors: the board is saved whenever a score comes in, and rebuilt if it's over a minute old
    let b = await store.get(`board/${day}`, { type: 'json' });
    if (!b || Date.now() - b.at > STALE_MS) { b = board(day, await rows(store, day)); await saveBoard(store, b); }
    const { at, ...out } = b;
    return json(out, 200, { 'cache-control': 'public, max-age=0, must-revalidate', 'netlify-cdn-cache-control': 'public, max-age=15' });
  }

  const origin = req.headers.get('origin');
  if (origin && !ORIGIN_OK.test(origin)) return json({ error: 'forbidden' }, 403);
  if (req.method !== 'POST' && req.method !== 'DELETE') return json({ error: 'method not allowed' }, 405);
  let body;
  try { body = await req.json(); } catch { body = null; }
  if (!body || typeof body !== 'object') return json({ error: 'bad request' }, 400);

  if (req.method === 'DELETE') {
    const key = (globalThis.Netlify && Netlify.env.get('LB_ADMIN')) || '';
    if (!key || !same(req.headers.get('x-admin') || '', key)) return json({ error: 'forbidden' }, 403);
    if (!/^\d{4}-\d{2}-\d{2}$/.test(body.day || '') || !/^[a-f0-9]{24}$/.test(body.id || '')) return json({ error: 'bad request' }, 400);
    await store.delete(`d/${body.day}/${body.id}`);
    const b = board(body.day, await rows(store, body.day));
    await saveBoard(store, b);
    return json(b);
  }

  // the run must be today's, with 20 targets, and no humanly impossible times
  if (body.day !== day) return json({ error: "That was yesterday's challenge. Hit Play again for today's targets." }, 409);
  const ms = Array.isArray(body.ms) ? body.ms : [];
  if (ms.length !== TARGETS || ms.some((x) => x !== null && !(Number.isFinite(x) && x >= MIN_MS && x <= MAX_MS)))
    return json({ error: 'That run looks off, so it was not saved.' }, 422);
  const hitsMs = ms.filter((x) => x !== null).map(Math.round);
  if (!hitsMs.length) return json({ error: 'Hit at least one target to get on the board.' }, 422);
  if (!/^[a-f0-9]{32}$/.test(body.token || '')) return json({ error: 'Refresh the page and try again.' }, 400);
  const name = String(body.name || '').trim().replace(/\s+/g, ' ');
  if (!/^[A-Za-z0-9 _.\-]{2,16}$/.test(name) || !/[A-Za-z0-9]/.test(name)) return json({ error: 'Names are 2 to 16 letters, numbers, spaces, dots, dashes or underscores.' }, 422);
  const flat = name.toLowerCase().replace(/[\s_.\-]/g, '');
  const plain = flat.replace(/[0134578]/g, (c) => ({ 0: 'o', 1: 'i', 3: 'e', 4: 'a', 5: 's', 7: 't', 8: 'b' })[c]);
  if ([plain, flat, flat.replace(/[0-9]/g, '')].some((x) => BLOCK.test(x))) return json({ error: 'Pick a different name.' }, 422);

  const salt = await secret(store, day);
  const hash = (kind, v) => createHash('sha256').update(`${salt}|${kind}|${v}`).digest('hex').slice(0, 24);
  const id = hash('player', body.token), key = `d/${day}/${id}`;
  const all = await rows(store, day);
  if (all.some((r) => r.id !== id && r.name.toLowerCase() === name.toLowerCase())) return json({ error: "Someone's already using that name today. Pick another." }, 409);

  const prev = all.find((r) => r.id === id);
  if (!prev) {
    const net = `net/${day}/${hash('net', context.ip || req.headers.get('x-nf-client-connection-ip') || 'unknown')}/`;
    let n = 0;
    for await (const page of store.list({ prefix: net, paginate: true })) n += page.blobs.length;
    if (n >= PER_NET) return json({ error: 'Too many players from this network today.' }, 429);
    await store.set(net + id, '1');
  }

  const score = ms.reduce((a, x) => a + pts(x), 0);
  const best = !prev || score > prev.score;
  const entry = best
    ? { name, score, hits: hitsMs.length, avg: Math.round(hitsMs.reduce((a, x) => a + x, 0) / hitsMs.length), at: Date.now() }
    : { name, score: prev.score, hits: prev.hits, avg: prev.avg, at: prev.at }; // keep the better run, but let people fix their name
  if (best || prev.name !== name) await store.setJSON(key, entry);

  const now = (best || prev.name !== name) ? await rows(store, day) : all;
  if (!now.some((r) => r.id === id)) now.push({ id, ...entry }); // in case the list hasn't caught up yet
  now.sort((a, b) => b.score - a.score || a.at - b.at);
  const b = board(day, now);
  await saveBoard(store, b);
  return json({ ...b, you: { id, score, best: entry.score, rank: now.findIndex((r) => r.id === id) + 1 } });
};
