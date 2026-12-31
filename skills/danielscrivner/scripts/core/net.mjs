// The only file that talks to the network. It reads public pages of one site, slowly, and nothing else.
export const HOME = 'https://www.danielscrivner.com';
const HOSTS = new Set(['www.danielscrivner.com', 'danielscrivner.com']);
// Closed to robots by the site, private to a reader, or not a page.
const CLOSED = new Set(['ghost', 'members', 'email', 'r', 'p', 'webmentions', 'content', 'assets', 'public', 'unsubscribe', 'cdn-cgi', 'rss', 'feed']);
const FEEDS = new Set(['/rss/', '/sitemap.xml', '/sitemap-posts.xml', '/sitemap-tags.xml']);
// The list of skills is the one file outside the pages that is read. A caller cannot name it or any other.
// The site's caches keep an address under /assets/ for up to a year, so every day (UTC) has its own: the list is never more than a day old.
export const skillsAt = (now = Date.now()) => `/assets/skills/index.json?v=${new Date(now).toISOString().slice(0, 10).replace(/-/g, '')}`;
const LIST = /^\/assets\/skills\/index\.json\?v=\d{8}$/;
export class SiteError extends Error {}

// "/slug/", "slug" or a full address, made into one safe path. Anything else is refused.
export function pathOf(input) {
  const raw = String(input ?? '').trim(); if (!raw || raw.length > 400) throw new SiteError('Give the address of a page on www.danielscrivner.com.');
  let u; try { u = new URL(/^[a-z][a-z0-9+.-]*:/i.test(raw) ? raw : raw.startsWith('//') ? `https:${raw}` : `${HOME}/${raw.replace(/^\/+/, '')}`); } catch { throw new SiteError(`"${raw.slice(0, 80)}" is not an address.`); }
  if (!/^https?:$/.test(u.protocol) || !HOSTS.has(u.hostname) || u.port || u.username || u.password) throw new SiteError('This only reads www.danielscrivner.com. Use another tool for other sites.');
  let p = u.pathname.toLowerCase(); if (!p.endsWith('/')) p += '/';
  if (!/^\/(?:[a-z0-9][a-z0-9_-]*\/){0,5}$/.test(p)) throw new SiteError(`"${p.slice(0, 80)}" is not a page address on this site.`);
  if (CLOSED.has(p.split('/')[1])) throw new SiteError('That part of the site is private, closed to robots, or not a page to read.');
  const id = u.hash.slice(1).split(':~:')[0];
  return { path: p, id: /^[\w%.~-]{1,400}$/.test(id) ? id : '' };
}

export const memory = () => { const m = new Map(); return { get: async (k) => { const e = m.get(k); if (e && e.until > Date.now()) return e.v; m.delete(k); return null; }, put: async (k, v, secs) => { if (m.size > 60) m.delete(m.keys().next().value); m.set(k, { v, until: Date.now() + secs * 1000 }); } }; };

// Two requests a second, and sixty in five minutes. The caller can bring a stricter one.
export function pace({ gap = 500, most = 60, span = 3e5 } = {}) {
  let next = 0; const past = [];
  return async () => { const now = Date.now(); while (past.length && past[0] < now - span) past.shift(); if (past.length >= most) throw new SiteError(`That is ${most} pages in five minutes, which is the limit here. Wait a little, or use what you already have.`);
    past.push(now); const at = Math.max(now, next); next = at + gap; if (at > now) await new Promise((r) => setTimeout(r, at - now)); };
}

async function body(res, most) {
  if (!res.body) return ''; const reader = res.body.getReader(), parts = []; let size = 0;
  for (;;) { const { done, value } = await reader.read(); if (done) break; size += value.length; if (size > most) { reader.cancel().catch(() => {}); throw new SiteError('That page is too large to read here.'); } parts.push(value); }
  const all = new Uint8Array(size); let i = 0; for (const p of parts) { all.set(p, i); i += p.length; } return new TextDecoder().decode(all);
}

// agent: the clear name this client sends, so the site can count what it does without knowing who asked.
export function network({ agent, cache = memory(), wait = pace(), fetch: get = globalThis.fetch, keep = 3600 }) {
  const busy = new Map();
  async function once(path) {
    let at = path; if (at.startsWith('/assets/') && !LIST.test(at)) throw new SiteError('That file is not read here.');
    for (let hop = 0, tries = 0; hop < 4;) {
      await wait(); let res;
      try { res = await get(HOME + at, { redirect: 'manual', headers: { 'User-Agent': agent, Accept: LIST.test(at) ? 'application/json' : FEEDS.has(at) ? 'application/xml, text/xml' : 'text/html' }, signal: AbortSignal.timeout(20000) }); }
      catch { throw new SiteError('danielscrivner.com did not answer. Check the network access of this app, or try again in a minute.'); }
      if (res.status >= 300 && res.status < 400) { const to = res.headers.get('location'); res.body?.cancel?.().catch?.(() => {}); if (!to) throw new SiteError('The page moved, without saying where.'); at = pathOf(new URL(to, HOME + at).href).path; hop++; continue; }
      if (res.status === 404) { res.body?.cancel?.().catch?.(() => {}); throw Object.assign(new SiteError(`There is no page at ${HOME}${at}. Search for the title instead.`), { missing: true }); }
      if (res.status === 429 || res.status === 503) { const s = Math.min(10, Number(res.headers.get('retry-after')) || 3); res.body?.cancel?.().catch?.(() => {}); if (tries++) throw new SiteError('The site asks us to slow down. Try again in a few minutes.'); await new Promise((r) => setTimeout(r, s * 1000)); continue; }
      if (!res.ok) { res.body?.cancel?.().catch?.(() => {}); throw new SiteError(`The site answered with an error (${res.status}). Try again later.`); }
      const out = { path: at, text: await body(res, 4e6) }; return out;
    }
    throw new SiteError('The page moved too many times.');
  }
  return {
    // Is this page open today? A page that is not there, or leads elsewhere, is a no, kept for a quarter of an hour. No answer is a no, not kept.
    async there(path) { const k = 'there:' + path, known = await cache.get(k).catch(() => null); if (known === '1' || known === '0') return known === '1';
      let yes = false; try { yes = (await once(path)).path === path; } catch (e) { if (!e.missing) return false; } await cache.put(k, yes ? '1' : '0', yes ? keep : 900); return yes; },
    // make turns the page into what is kept, so the cache holds the short form, not 200 KB of HTML.
    async page(path, make = (x) => x) {
      const key = path; if (busy.has(key)) return busy.get(key);
      const job = (async () => { let known = await cache.get('made:' + path); if (known) { try { known = JSON.parse(known); } catch { known = null; } } // a damaged copy counts as none
        if (known?.gone) throw Object.assign(new SiteError(known.gone), { missing: true }); if (known && 'v' in known) return known.v;
        let v; try { v = make(await once(path)); } catch (e) { if (e.missing) await cache.put('made:' + path, JSON.stringify({ gone: e.message }), 300); throw e; } await cache.put('made:' + path, JSON.stringify({ v }), keep); return v; })();
      busy.set(key, job); try { return await job; } finally { busy.delete(key); }
    },
  };
}
