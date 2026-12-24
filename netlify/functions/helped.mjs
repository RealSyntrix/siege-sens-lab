// "Players helped" counter.
// GET  /api/helped -> { count }
// POST /api/helped -> adds 1 when someone finishes the sens finder (one count per network per day)
//
// Every counted finish is saved as its own record (hits/<day>/<random id>), so two people finishing
// at the same moment can never overwrite each other. The total is recounted from those records at
// most every few minutes and cached.
import { getStore } from '@netlify/blobs';
import { createHash, randomBytes, randomUUID } from 'node:crypto';

export const config = { path: '/api/helped' };

const START = 24;            // players helped before the counter existed
const RECOUNT_MS = 5 * 60e3; // how stale the cached total may get
const ORIGIN_OK = /^https:\/\/((www\.)?siegesenslab\.com|([a-z0-9-]+--)?sweet-marshmallow-3d34dd\.netlify\.app)$/;

const json = (body, status = 200, headers = { 'cache-control': 'no-store' }) =>
  new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json', ...headers } });

// a random secret made fresh each day and deleted after, so the scrambled IPs can't be worked back out
async function secret(store, day) {
  const key = `salt/${day}`;
  let v = await store.get(key);
  if (!v) {
    await store.set(key, randomBytes(24).toString('hex'), { onlyIfNew: true });
    v = await store.get(key);
    // a new day has started: delete earlier days' scrambled IPs and secrets
    try {
      for (const prefix of ['seen/', 'salt/'])
        for await (const page of store.list({ prefix, paginate: true }))
          await Promise.all(page.blobs.filter((b) => b.key.split('/')[1] !== day).map((b) => store.delete(b.key)));
    } catch {}
  }
  return v;
}

async function countHits(store) {
  let n = 0;
  for await (const page of store.list({ prefix: 'hits/', paginate: true })) n += page.blobs.length;
  return n;
}

async function total(store, force = false) {
  const cached = await store.get('total', { type: 'json' });
  if (!force && cached && Date.now() - cached.at < RECOUNT_MS) return cached.n;
  const n = await countHits(store);
  await store.setJSON('total', { n, at: Date.now() });
  return n;
}

export default async (req, context) => {
  // preview deploys count into their own store, so testing never changes the real number
  const ctx = context?.deploy?.context || 'production';
  const store = getStore({ name: ctx === 'production' ? 'stats' : `stats-${ctx}`, consistency: 'strong' });

  if (req.method === 'GET') return json({ count: START + (await total(store)) }, 200, { 'cache-control': 'public, max-age=60', 'netlify-cdn-cache-control': 'public, durable, max-age=60, stale-while-revalidate=300' });
  if (req.method !== 'POST') return json({ error: 'method not allowed' }, 405);

  const origin = req.headers.get('origin');
  if (origin && !ORIGIN_OK.test(origin)) return json({ error: 'forbidden' }, 403);

  // One count per network per day. The check uses a one-way hash of the IP, scrambled with that day's secret.
  const day = new Date().toISOString().slice(0, 10);
  const ip = context.ip || req.headers.get('x-nf-client-connection-ip') || 'unknown';
  const salt = await secret(store, day);
  const id = createHash('sha256').update(`${salt}|${day}|${ip}`).digest('hex').slice(0, 32);
  const first = await store.setJSON(`seen/${day}/${id}`, 1, { onlyIfNew: true });
  if (!first.modified) return json({ count: START + (await total(store)), counted: false });

  // The record itself holds nothing about the person: a random id and the time.
  await store.setJSON(`hits/${day}/${randomUUID()}`, { at: Date.now() });

  return json({ count: START + (await total(store, true)), counted: true });
};
