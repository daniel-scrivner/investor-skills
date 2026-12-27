// The quarterly 13-F filings: who held what, what changed, who owns a company. Figures come from the filings
// (data/filings.json), never from the tables printed in the posts. A post without filing data gives a link and no figures.
import { fold } from './text.mjs';
import { HOME, SiteError } from './net.mjs';
import { edits } from './engine.mjs';

export const LIMITS = 'What a 13-F leaves out: it lists US-listed shares and some options on the last day of a quarter. An option is listed at the value of the shares it covers, not at its cost. The filing comes out up to 45 days later. No cash, no short positions, few bonds, few foreign listings. So it is not a whole portfolio and may have changed since. A reported change is not a proven trade: a split, a transfer, an option or a change in who files can look like one. Facts from public filings, not investment advice.';
export const qName = (q) => `Q${q % 10} ${Math.floor(q / 10)}`;
const SAME = { google: 'alphabet', facebook: 'meta', tsmc: 'taiwan semiconductor', amd: 'advanced micro', brk: 'berkshire hathaway', brka: 'berkshire hathaway', brkb: 'berkshire hathaway', berkshire: 'berkshire hathaway', spacex: 'space exploration', square: 'block', instagram: 'meta', youtube: 'alphabet', jpmorgan: 'jpmorgan', 'bank of america': 'bank of america', coke: 'coca cola' };
const TAIL = new Set('inc incorporated corp corporation co company companies ltd limited plc llc lp sa nv ag holding holdings hldg hldgs hldngs group grp the class cl a b c common stock shs adr trust pl technology technologies del new com'.split(' '));
const plain = (s) => fold(s).replace(/&/g, ' and ').split(/[^a-z0-9]+/).filter(Boolean);
export const short = (s) => { const w = plain(s); if (w[0] === 'the') w.shift(); while (w.length > 1 && TAIL.has(w.at(-1))) w.pop(); return w.join(' '); };
const code = (s) => (s || '').toUpperCase().replace(/[^A-Z0-9]/g, '');

export class Filings {
  constructor(core, { filings, companies, held }) {
    this.core = core; this.filings = filings; this.companies = companies; this.held = held; this.by = core.filers.map(() => new Map());
    for (const p of core.posts) if (p[8] >= 0 && p[9]) this.by[p[8]].set(p[9], p[1]);
    this.quarters = [...new Set(core.posts.map((p) => p[9]).filter(Boolean))].sort((a, b) => b - a);
    // Companies go by the data's own number, never by name: two funds of one trust, or two firms called Graham, are not one thing.
    this.ticker = new Map(); this.exact = new Map(); this.count = new Map(); const spell = (n, id) => { const k = short(n); if (k) (this.exact.get(k) || this.exact.set(k, new Set()).get(k)).add(id); };
    for (const id in companies) { const [n, ticks, own] = companies[id]; for (const t of ticks) if (!this.ticker.has(code(t))) this.ticker.set(code(t), id); spell(n, id); if (own) spell(own, id); }
    for (const slug in filings) { for (const r of filings[slug].rows) this.count.set(r[0], (this.count.get(r[0]) || 0) + 1); for (const id of this.small(slug).keys()) { const k = id.split(':')[0]; this.count.set(k, (this.count.get(k) || 0) + 1); } }
  }
  name(i) { const f = this.core.filers[i]; return f[1] ? `${f[0]} (${f[1]})` : f[0]; }
  url(slug) { return `${HOME}/${slug}/`; }
  usable(i) { return [...this.by[i].keys()].filter((q) => this.filings[this.by[i].get(q)]).sort((a, b) => b - a); }

  investor(text) {
    const t = plain(text).filter((w) => !['s', 'the', 'portfolio', '13f', 'holdings'].includes(w)).join(' ').replace(/^berkshire$/, 'berkshire hathaway').replace(/^buffett$/, 'warren buffett'); if (!t) throw new SiteError('Name an investor or a firm.');
    if (t.length < 3) throw new SiteError(`"${text}" is too short to be sure. Give a full name.`);
    const hits = []; this.core.filers.forEach((f, i) => { let low = 9; for (const n of [f[0], f[1], ...f[2].split(/;\s*/)]) { if (!n) continue; const k = plain(n).join(' '), kw = k.split(' '), tw = t.split(' ');
      low = Math.min(low, k === t ? 0 : ` ${k} `.includes(` ${t} `) ? 1 : ` ${t} `.includes(` ${k} `) ? 1.5 : tw.every((w) => kw.some((x) => x.startsWith(w))) ? 2 : edits(k, t, 2) <= 2 ? 3 : tw.every((w) => w.length > 3 && kw.some((x) => edits(x, w, 1) <= 1)) ? 3.5 : 9); } if (low < 9) hits.push([low, i]); });
    if (!hits.length) throw new SiteError(`"${text}" is not one of the ${this.core.filers.length} investors followed here. Ask for the list of investors to see them.`);
    const top = Math.min(...hits.map((h) => h[0])), same = hits.filter((h) => h[0] === top).map((h) => h[1]);
    if (same.length > 1) throw new SiteError(`"${text}" fits ${same.length} investors here: ${same.map((i) => this.name(i)).join('; ')}. Name one.`);
    return same[0];
  }
  // Says so when the name asked for is not the name the filings are under.
  under(text, i) { const f = this.core.filers[i], t = plain(text).join(' '), own = plain(`${f[0]} ${f[1]}`); return t.split(' ').some((w) => own.includes(w)) ? '' : `"${text}" is covered here under ${this.name(i)}${f[2] ? ` (also: ${f[2]})` : ''}.`; }
  // The investor a sentence names, if it plainly names one.
  spot(text) { const t = ` ${plain(text).join(' ')} `.replace(/ berkshire (?!hathaway|partners)/, ' berkshire hathaway '); const hit = []; this.core.filers.forEach((f, i) => { for (const n of [f[0], f[1], ...f[2].split(/;\s*/)]) { const k = plain(n || '').join(' '); if (!k) continue; const last = k.split(' ').at(-1), person = n === f[0] || f[2].includes(n); if (t.includes(` ${k} `)) hit.push([k.length + 50, i, k]); else if (person && last.length > 3 && !TAIL.has(last) && t.includes(` ${last} `) && last !== 'capital' && last !== 'bank') hit.push([last.length, i, last]); } }); hit.sort((a, b) => b[0] - a[0]); return hit.length && (hit.length === 1 || hit[0][0] > hit[1][0] || hit[0][1] === hit[1][1]) ? { i: hit[0][1], word: hit[0][2] } : null; }
  quarter(text, from) {
    const list = from || this.quarters, t = String(text ?? '').trim(); if (!t || /^(latest|newest|last|current|now)$/i.test(t)) return list[0];
    const m = t.match(/q\s*([1-4])\D*(20\d\d|\d\d)\b/i) || t.match(/\b([1-4])\s*q\D*(20\d\d|\d\d)\b/i), n = t.match(/\b(20\d\d)\D*q?\s*([1-4])\b/i);
    const q = m ? (m[2].length === 2 ? 2000 + +m[2] : +m[2]) * 10 + +m[1] : n ? +n[1] * 10 + +n[2] : 0; if (!q) throw new SiteError(`"${t}" is not a quarter. Write it like "Q3 2026".`); return q;
  }
  label(id) { const c = this.companies[id]; return c ? `${c[0]}${c[1].length ? ` (${c[1].slice(0, 3).join(', ')})` : ''}` : id; }
  // The companies a name or ticker can mean. guess: the words were not a name here, so the answer says what it was taken for.
  company(text) {
    const raw = String(text ?? '').trim().replace(/^\$/, ''), c = code(raw), one = !/\s/.test(raw) && c.length <= 6, loud = one && raw === raw.toUpperCase() && /[A-Z]/.test(raw), t = short(SAME[short(raw)] || raw), out = (l, guess = false) => Object.assign([...l].sort((a, b) => (this.count.get(b) || 0) - (this.count.get(a) || 0)), { guess }); if (!t) throw new SiteError('Name a company or a ticker.');
    if (loud && this.ticker.has(c)) return out([this.ticker.get(c)]); const main = (ids, guess) => { const l = out(ids), n = (i) => this.count.get(l[i]) || 0; return l.length > 1 && n(0) >= 4 * n(1) ? out([l[0]], guess) : l; }; if (this.exact.has(t)) return main(this.exact.get(t), false); if (one && this.ticker.has(c)) return out([this.ticker.get(c)]);
    const near = new Set(); for (const [k, ids] of this.exact) if (t.length > 3 ? ` ${k}`.includes(` ${t}`) : ` ${k} `.includes(` ${t} `)) for (const id of ids) near.add(id);
    if (near.size) return main(near, true);
    if (loud || t.length < 4) return out([]); const far = t.length > 7 ? 2 : 1; for (const [k, ids] of this.exact) if (edits(k, t, far) <= far) for (const id of ids) near.add(id); return out(near, true);
  }
  // The positions below the largest 150: company, and + new or ~ reported for the first time after a listing or a spin-off.
  small(slug) { return new Map((this.filings[slug]?.small || '').split(' ').filter(Boolean).map((x) => { const m = x.match(/^(.*?)([+~]?)$/); return [m[1], m[2]]; })); }
  rows(slug) { return (this.filings[slug]?.rows || []).map(([id, tick, w, ch, value, option, count]) => { const [name, ticks] = this.companies[id]; return { id, name, tick: tick || ticks[0] || '', w, ch, value, option, count: count ? count.toLocaleString('en-US') : '', gone: ch === 'Exited', key: id + (option ? ':' + option : '') }; }); }

  // One investor, one quarter: the filing, or why there are no figures.
  get(i, q) {
    const slug = this.by[i].get(q); if (!slug) { const has = [...this.by[i].keys()].sort((a, b) => b - a); throw new SiteError(`There is no post for ${this.name(i)} in ${qName(q)}. Posts exist for: ${has.map(qName).join(', ')}.`); }
    return { slug, ok: !!this.filings[slug], sec: this.filings[slug]?.sec || this.held[slug] || '', n: this.filings[slug]?.n || 0, t: this.filings[slug]?.t || 0, o: this.filings[slug]?.o || 0, by: this.filings[slug]?.by || '', slip: this.filings[slug]?.slip || '', sure: !!this.filings[slug]?.sure };
  }
  closed(i, q, g) { return `No figures for ${this.name(i)}, ${qName(q)}: the filing for this post is not in our data yet, and the figures printed in a post are not passed on unchecked.\nPost: ${this.url(g.slug)}\n${this.usable(i).length ? `Quarters with figures: ${this.usable(i).map(qName).join(', ')}.` : ''}`; }

  // The names the most of these investors share in a quarter. Shares only: a bet with options is another thing.
  crowd(q) {
    const held = new Map(), fresh = new Map(), listed = new Map(), gone = new Map(), add = (m, k, i) => (m.get(k) || m.set(k, new Set()).get(k)).add(i); let filed = 0;
    this.by.forEach((m, i) => { const slug = m.get(q); if (!this.filings[slug]) return; filed++; const rows = this.rows(slug).filter((r) => !r.option), small = [...this.small(slug)].filter(([k]) => !k.includes(':')), here = new Set([...rows.filter((r) => !r.gone).map((r) => r.id), ...small.map(([k]) => k)]);
      for (const k of here) add(held, k, i); for (const [k, f] of small) { if (f === '+') add(fresh, k, i); if (f === '~') add(listed, k, i); } for (const r of rows) { if (r.gone) { if (!here.has(r.id)) add(gone, r.id, i); } else if (r.ch === 'New') add(fresh, r.id, i); else if (/^Reported for the first/.test(r.ch)) add(listed, r.id, i); } });
    const top = (m) => [...m].filter(([, s]) => s.size > 1).sort((a, b) => b[1].size - a[1].size || (held.get(b[0])?.size || 0) - (held.get(a[0])?.size || 0)).slice(0, 10).map(([k, s]) => `${this.companies[k][0]} (${s.size})`).join('; '); return { filed, held: top(held), fresh: top(fresh), listed: top(listed), gone: top(gone) };
  }
  holders(id, q) {
    const out = [], gone = []; let checked = 0, filed = 0;
    this.by.forEach((m, i) => { const slug = m.get(q); if (!slug) return; filed++; if (!this.filings[slug]) return; checked++; const hit = this.rows(slug).filter((r) => r.id === id), now = [...hit.filter((r) => !r.gone), ...this.below(slug, id)], left = hit.filter((r) => r.gone);
      if (now.length) out.push({ i, slug, rows: now, w: now.filter((r) => !r.option).reduce((a, r) => a + r.w, 0) }); if (left.length) gone.push({ i, slug, rows: left, still: now.length > 0 }); });
    return { out: out.sort((a, b) => b.w - a.w), gone, checked, filed };
  }
  below(slug, id) { return [...this.small(slug)].filter(([k]) => k.split(':')[0] === id).map(([k, f]) => ({ id, option: k.split(':')[1] || '', w: 0, ch: f === '+' ? 'New' : f === '~' ? 'Reported for the first time' : '', small: true })); }
}
