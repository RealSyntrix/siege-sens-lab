// Daily aim challenge leaderboard.
// GET    /api/leaderboard            -> today's top scores (UTC day)
// POST   /api/leaderboard            -> submit a run: { day, name, ms: [20 numbers or null] }
//                                       the server works the score out itself and keeps one best score per network per day
// DELETE /api/leaderboard            -> remove an entry: { day, id }, needs header x-admin = LB_ADMIN env var
// Preview deploys use their own store, so testing never touches the real leaderboard.
import { getStore } from '@netlify/blobs';
import { createHash } from 'node:crypto';

export const config = { path: '/api/leaderboard' };

const TARGETS = 20, MIN_MS = 120, MAX_MS = 5000, TOP = 20;
const ORIGIN_OK = /^https:\/\/((www\.)?siegesenslab\.com|[a-z0-9-]+(--[a-z0-9-]+)?\.netlify\.app)$/;
const BLOCK = /(fuck|shit|bitch|cunt|nigg|fag|retard|rape|nazi|hitler|porn|dick|pussy|whore|slut|kys)/i;

// same formula as the page: 100 per hit, plus up to 200 for speed (full bonus under 0.15 s, none at 1.65 s)
export const pts = (ms) => (ms == null ? 0 : 100 + Math.round(Math.max(0, Math.min(1500, 1650 - ms)) / 7.5));

const json = (body, status = 200, cache = 'no-store') =>
  new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json', 'cache-control': cache } });
const today = () => new Date().toISOString().slice(0, 10);

async function board(store, day, me) {
  const rows = [];
  for await (const page of store.list({ prefix: `d/${day}/`, paginate: true })) {
    const got = await Promise.all(page.blobs.map((b) => store.get(b.key, { type: 'json' })));
    got.forEach((r, i) => r && rows.push({ id: page.blobs[i].key.split('/').pop(), ...r }));
  }
  rows.sort((a, b) => b.score - a.score || a.at - b.at);
  const rank = me ? rows.findIndex((r) => r.id === me) + 1 || null : null;
  return { day, players: rows.length, rank, top: rows.slice(0, TOP).map(({ id, name, score, hits, avg }) => ({ id, name, score, hits, avg })) };
}

export default async (req, context) => {
  const ctx = context?.deploy?.context || 'production';
  const store = getStore({ name: ctx === 'production' ? 'leaderboard' : `leaderboard-${ctx}`, consistency: 'strong' });

  if (req.method === 'GET') return json(await board(store, today()), 200, 'public, max-age=20');

  const origin = req.headers.get('origin');
  if (origin && !ORIGIN_OK.test(origin)) return json({ error: 'forbidden' }, 403);
  let body;
  try { body = await req.json(); } catch { return json({ error: 'bad request' }, 400); }

  if (req.method === 'DELETE') {
    const key = (globalThis.Netlify && Netlify.env.get('LB_ADMIN')) || '';
    if (!key || req.headers.get('x-admin') !== key) return json({ error: 'forbidden' }, 403);
    if (!/^\d{4}-\d{2}-\d{2}$/.test(body.day || '') || !/^[a-f0-9]{32}$/.test(body.id || '')) return json({ error: 'bad request' }, 400);
    await store.delete(`d/${body.day}/${body.id}`);
    return json(await board(store, body.day));
  }
  if (req.method !== 'POST') return json({ error: 'method not allowed' }, 405);

  // the run must be today's, with 20 targets, and no humanly impossible times
  const day = today();
  if (body.day !== day) return json({ error: "That was yesterday's challenge. Today's has new targets." }, 409);
  const ms = Array.isArray(body.ms) ? body.ms : [];
  if (ms.length !== TARGETS || ms.some((x) => x !== null && !(Number.isFinite(x) && x >= MIN_MS && x <= MAX_MS)))
    return json({ error: 'That run looks off, so it was not saved.' }, 422);
  const name = String(body.name || '').trim().replace(/\s+/g, ' ');
  if (!/^[A-Za-z0-9 _.\-]{2,16}$/.test(name)) return json({ error: 'Names are 2 to 16 letters, numbers, spaces, dots, dashes or underscores.' }, 422);
  const plain = name.toLowerCase().replace(/[\s_.\-]/g, '').replace(/[013457@$]/g, (c) => ({ 0: 'o', 1: 'i', 3: 'e', 4: 'a', 5: 's', 7: 't', '@': 'a', $: 's' })[c]);
  if (BLOCK.test(plain) || BLOCK.test(name.replace(/[\s_.\-0-9]/g, ''))) return json({ error: 'Pick a different name.' }, 422);

  const hitsMs = ms.filter((x) => x !== null);
  const score = ms.reduce((a, x) => a + pts(x), 0);
  const entry = { name, score, hits: hitsMs.length, avg: hitsMs.length ? Math.round(hitsMs.reduce((a, x) => a + x, 0) / hitsMs.length) : null, at: Date.now() };

  // one best score per network per day (a one-way hash, reset daily)
  const ip = context.ip || req.headers.get('x-nf-client-connection-ip') || 'unknown';
  const salt = (globalThis.Netlify && Netlify.env.get('COUNT_SALT')) || 'siegesenslab';
  const id = createHash('sha256').update(`${salt}|lb|${day}|${ip}`).digest('hex').slice(0, 32);
  const key = `d/${day}/${id}`;
  const prev = await store.get(key, { type: 'json' });
  const best = !prev || score > prev.score;
  if (best) await store.setJSON(key, entry);
  else if (prev.name !== name) await store.setJSON(key, { ...prev, name }); // let people fix their name

  const b = await board(store, day, id);
  return json({ ...b, you: { id, score, best: best ? score : prev.score, rank: b.rank } });
};
