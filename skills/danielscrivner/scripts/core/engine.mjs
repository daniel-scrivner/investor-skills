import { norm, split, subject, episode, matter, nothing, EMPTY } from './engine-text.mjs';
export { norm, split, subject, episode };
// The matcher. No dependencies. The same file runs in the page and in the tests.
// Posts are arrays, in the order src/search-index/build.mjs writes them:
// 0 title, 1 address, 2 format, 3 day, 4 minutes, 5 picture, 6 tags, 7 readers 0-9, 8 investor or -1, 9 quarter as 20263, or 0.
const STOP = new Set('a an and are at by can could did do does for from had has have how i in is it its me my of on or s said say says should that the their this to was were what when where which why will with would you your about'.split(' '));
// Words around a name in a question about holdings: "are hedge funds selling apple", "what is druckenmiller buying".
const TRADE = /\b(owns?|owned|owning|holds?|held|holdings?|bought|buys?|buying|sold|sells?|selling|stocks?|shares|portfolios?|positions?|trades?|13f|invested|dump(?:ed|ing)?|trimm(?:ed|ing))\b/;
const AROUND = new Set('big bigger biggest largest top investor investors hedge fund funds famous smart money last latest newest recent recently quarter quarters right now currently still these days this year lately who whos what whats which how much many has have had is are was were do does did the a an of in his her their its any anyone stock stocks share shares portfolio portfolios position positions own owns owned owning hold holds held holding holdings holder holders buy buys buying bought sell sells selling sold trade trades trading 13f 13 f invested in to today up new guys guy people been company dump dumped dumping file files filed filing filings one ones'.split(' '));
const READ = new Set('read reads reading next book books first start now recommend recommended recommendations summer year new worth'.split(' '));
const INTENT = new Set('who whos owns own owned holds hold holding held holders bought buying buys sold selling owners shareholders stock stocks shares ticker'.split(' '));
// Words readers use for a format. The value is the format's own name in the index.
const SYN = { podcasts: ['podcast'], episode: ['podcast'], episodes: ['podcast'], interview: ['podcast'], interviews: ['interview', 'podcast'], talk: ['speech'], talks: ['speech'], lecture: ['speech'], commencement: ['speech'], speeches: ['speech'],
  memo: ['letter'], memos: ['letter'], letters: ['letter'], summary: ['book'], summaries: ['book'], notes: ['book'], books: ['book'], profiles: ['profile'], breakdown: ['company'], breakdowns: ['company'], companies: ['company'], essays: ['essay'], frameworks: ['essay'],
  portfolio: ['13f'], portfolios: ['13f'], holdings: ['13f'], trades: ['13f'], filing: ['13f'], filings: ['13f'], quote: ['quotes'] };
const ALIAS = { 'Alphabet': 'google', 'Meta': 'facebook', 'SpaceX': 'space exploration', 'TSMC': 'taiwan', 'Berkshire Hathaway': 'brk brkb' };

// Edits between a and b, or max+1. A swap of two neighbours counts as one.
export function edits(a, b, max) {
  const n = a.length, m = b.length; if (Math.abs(n - m) > max) return max + 1;
  let p2 = [], p = Array.from({ length: m + 1 }, (_, j) => j);
  for (let i = 1; i <= n; i++) { const c = [i]; let best = i;
    for (let j = 1; j <= m; j++) {
      let v = Math.min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) v = Math.min(v, p2[j - 2] + 1);
      c.push(v); if (v < best) best = v; }
    if (best > max) return max + 1; p2 = p; p = c; }
  return p[m];
}

export const Q = q => 'Q' + (q % 10) + ' ' + Math.floor(q / 10);

const unpack = s => { const out = []; let q = -1; for (let i = 0; i < s.length; i++) { const c = s.charCodeAt(i); let g = c - 35; if (c === 33) { g = (s.charCodeAt(i + 1) - 35) * 57 + s.charCodeAt(i + 2) - 35; i += 2; } out.push(q += g + 1); } return out; }; // see pack() in build.mjs

// Field weights: where a word was found, best first.
const F = { title: 0, name: 1, kind: 2, more: 3 };

// The first place in a sorted list that is not before w.
const seek = (W, w) => { let lo = 0, hi = W.length; while (lo < hi) { const m = (lo + hi) >> 1; W[m] < w ? lo = m + 1 : hi = m; } return lo; };
const single = w => (w.length > 4 && /[^s]s$/.test(w) ? (w.endsWith('ies') ? w.slice(0, -3) + 'y' : w.slice(0, -1)) : '');

export class Engine {
  static Ask = null; // ask.js. search.js puts it here when the text of the posts comes, at the first key
  constructor(core, commands = []) {
    this.core = core; this.docs = []; this.vocab = new Map(); this.words = null; this.picks = {};
    this.F13 = core.kinds.findIndex(k => k[0] === '13f'); this.PROFILE = core.kinds.findIndex(k => k[0] === 'profiles');
    const latest = {}; core.posts.forEach((p, i) => { if (p[8] >= 0 && (!(p[8] in latest) || p[9] > core.posts[latest[p[8]]][9])) latest[p[8]] = i; });
    this.latest = latest;
    const profiled = new Set(), essays = {}; core.posts.forEach(p => { if (p[8] < 0) p[6].forEach(x => essays[x] = (essays[x] || 0) + 1); });
    this.people = core.tags.filter(t => t[2] === 0).map(t => norm(t[0])); this.folk = new Set(this.people.flatMap(p => p.split(' '))); // when a word is spelled wrong, a person's name is the likeliest
    this.byPost = []; core.posts.forEach((p, i) => { this.post(p, i, profiled); this.byPost[i] = this.docs.at(-1); });
    core.tags.forEach((g, i) => {
      const n = norm(g[0]); if (g[3] < 2) return; // one post: the post itself is the answer
      this.add({ t: 'tag', i, g: ['person', 'company', 'topic', 'topic'][g[2]], main: g[0], rest: '', alias: n, pop: Math.min(9, Math.log2(g[3] + 1) * 1.6), profiled: profiled.has(n), n: g[3], essays: essays[i] || 0 }, [[F.title, g[0]]]); });
    core.kinds.forEach((k, i) => this.add({ t: 'format', i, g: 'topic', main: k[2], rest: '', alias: norm(k[2]), pop: 4 }, [[F.title, k[2]]]));
    core.pages.forEach((g, i) => this.add({ t: 'page', i, g: 'page', main: g[0], rest: '', alias: norm(g[0]), pop: 3 }, [[F.title, g[0]], [F.more, g[2]]]));
    commands.forEach((c, i) => this.add({ t: 'cmd', i, g: 'command', main: c.label, rest: '', alias: norm(c.label), pop: 5, words: (c.words || '').split(',').map(norm) }, [[F.title, c.label], [F.name, c.words || '']]));
    this.shallow = this.docs.length;
  }
  post(p, i, profiled) { const { core, latest } = this, [main, rest] = split(p[0]), who = main.match(/^Who (?:is|was) (.+?)\?$/i)?.[1], f = p[8] >= 0 ? core.filers[p[8]] : null; if (who) profiled?.add(norm(who));
    this.add({ t: 'post', i, slug: p[1], g: f ? 'filing' : 'post', main, rest, alias: who ? norm(who) : f ? norm(f[0]) : norm(main.replace(/ by [A-Z].*$/, '')).replace(/^\d+ /, '').replace(/^(the|a) /, ''), pop: p[7], date: p[3], q: p[9], f: p[8], latest: !!f && latest[p[8]] === i, kind: p[2], pod: +!!episode(p[0]) },
      [[F.title, p[0]], [F.name, p[6].map(x => core.tags[x][0]).join(' ') + (f ? ' ' + f.join(' ') : '')], [F.kind, core.kinds[p[2]][1] + (f ? ' 13f' : '')]]); }
  addDeep(d) { for (const _ of this.steps(d)); }
  // The same in small steps, so a slow phone can draw and take keys in between.
  *steps(d) { if (this.deep) return; this.deep = d; const each = function* (list, one) { for (let i = 0; i < list.length; i++) { one(list[i] ?? '', i); if (i % 40 === 39) yield; } };
    yield* each(d.ex, (x, i) => { this.text(i, F.more, x); this.text(i, F.name, d.kw[i] || ''); });
    yield* each(d.co, (c, i) => { const n = c[2].filter(x => x[2] !== 4).length; this.add({ t: 'stock', i, g: 'stock', main: c[0], rest: c[1], tk: c[1].toLowerCase(), tks: (c[1] + ' ' + (c[3] || '')).toLowerCase().split(' '), alias: norm(c[0]), pop: Math.min(9, n / 2), n }, [[F.title, c[0] + ' ' + c[1]], [F.name, (ALIAS[c[0]] || '') + ' ' + (c[3] || '')]]); });
    yield* each(d.h, (h, i) => this.add({ t: 'head', i, g: 'head', p: h[0], main: h[2], rest: '', alias: norm(h[2]), pop: this.core.posts[h[0]][7] * .6 }, [[F.title, h[2]], [F.name, split(this.core.posts[h[0]][0])[0]]]));
    yield* each(d.qu, (h, i) => this.add({ t: 'quote', i, g: 'quote', p: h[0], main: h[1], rest: h[2], alias: '', pop: this.core.posts[h[0]][7] * .6 }, [[F.title, h[1]], [F.name, h[2]], [F.kind, 'quotes']]));
    this.words = null; }
  // The text of the posts, from body.json: what each post answers, the names it says, and single words. build.mjs says how it is packed. Post numbers are the same as in core.
  *bodySteps(d, deep = this.deep) {
    const list = function* (w, p) { const W = [], L = p.split(' '); let last = ''; for (const m of w.matchAll(/([A-Z])([a-z0-9 ]*)/g)) { W.push(last = last.slice(0, m[1].charCodeAt(0) - 65) + m[2]); if (W.length % 2000 === 0) yield; } return [W, L]; };
    const [W, L] = yield* list(d.w, d.p), [N, NL] = yield* list(d.n, d.np), by = new Map(), at = new Map();
    for (let i = 0; i < N.length; i++) { const l = unpack(NL[i]); NL[i] = l; for (const w of N[i].split(' ')) { (by.get(w) || by.set(w, []).get(w)).push(i); const s = at.get(w) || at.set(w, new Set()).get(w); for (const p of l) s.add(p); } if (i % 500 === 499) yield; }
    // A word of a name is a word too: "klarman".
    for (let k = 0; k < W.length; k++) { const s = at.get(W[k]); if (s) { for (const p of unpack(L[k])) s.add(p); L[k] = [...s].sort((a, b) => a - b); at.delete(W[k]); } }
    const few = W.map((w, k) => [w, typeof L[k] === 'string' ? unpack(L[k]) : L[k]]).filter(x => x[1].length < 4); yield; // a word that a post keeps saying and hardly any other says is what it is about: "handbag"
    const both = [...W.map((w, k) => [w, L[k]]), ...[...at].map(([w, s]) => [w, [...s].sort((a, b) => a - b)])].sort((a, b) => (a[0] < b[0] ? -1 : 1)); yield;
    const ask = new Engine.Ask(this.core); const [C] = yield* list(d.c || '', ''); yield* ask.steps(deep, d.ask, d.say, d.s, C, d.same); if (d.e) { const [E, EL] = yield* list(d.e, d.ep); E.forEach((w, k) => { for (const p of unpack(EL[k])) ask.note(w, p, 'word'); }); } for (const [w, l] of few) if (!ask.knows(w)) for (const p of l) ask.note(w, p, 'text');
    return { W: both.map((x) => x[0]), L: both.map((x) => x[1]), N, NL, by, ask }; }
  addBody(d) { const s = this.bodySteps(d); let r; do r = s.next(); while (!r.done); this.body = r.value; }
  posts(k) { const l = this.body.L[k]; return typeof l === 'string' ? (this.body.L[k] = unpack(l)) : l; }
  // Does this post say the words as one name? "howard marks" is a man, not a Howard and somebody's marks.
  says(i, words) { const B = this.body, l = B?.by.get(words[0]) || []; return words.length < 2 || l.some((n) => B.NL[n].includes(i) && words.every((w) => (' ' + B.N[n]).includes(' ' + w))); }
  add(doc, fields) { const id = this.docs.push(doc) - 1; doc.id = id; doc.nt = ' ' + norm(fields[0][1]); for (const [f, s] of fields) this.text(id, f, s); }
  text(id, f, s) { let pos = 0; for (const w of norm(s).split(' ')) { if (!w) continue; let l = this.vocab.get(w); if (!l) this.vocab.set(w, l = []); // postings: doc * 4 + field, earliest place
      const k = id * 4 + f; if (l.length < 2 || l[l.length - 2] !== k) l.push(k, pos); pos++; } }
  sorted() { return this.words ||= [...this.vocab.keys()].sort(); }

  // Every doc holding a word: exact 0, start of a word 1, other number of the same word 1, near-miss 3+edits. Then 10 for each step down the fields. In the text of a post: 40.
  find(w, last, typo, short) { // short: one letter typed, so only look at how titles start
    const out = new Map(), W = this.sorted(), lo = seek(W, w), B = this.body;
    const put = (word, cost) => { const l = this.vocab.get(word); if (l) for (let i = 0; i < l.length; i += 2) { if (short && ((l[i] & 3) || l[i + 1] > 1)) continue; const d = l[i] >> 2; if (short && this.docs[d].p !== undefined) continue; const c = cost + (l[i] & 3) * 10 + (l[i + 1] < 1 ? 0 : .5); const o = out.get(d); if (o === undefined || c < o) out.set(d, c); } };
    const inside = (k, cost) => { for (const d of this.posts(k)) if (!out.has(d)) out.set(d, cost); };
    for (let i = lo; i < W.length && W[i].startsWith(w); i++) if (W[i] === w) put(W[i], 0); else if (last || w.length > 2 || this.bits) put(W[i], 1);
    const one = single(w); if (one) put(one, 1);
    for (const s of SYN[w] || []) { const l = this.vocab.get(s) || []; for (let i = 0; i < l.length; i += 2) if ((l[i] & 3) === F.kind) { const d = l[i] >> 2; if (!out.has(d)) out.set(d, 20); } }
    if (B && !short && w.length > 2) { for (let i = seek(B.W, w); i < B.W.length && B.W[i].startsWith(w); i++) if (B.W[i] === w || (B.W[i].length - w.length < 3 || last)) inside(i, B.W[i] === w ? 40 : 41); if (one) { const i = seek(B.W, one); if (B.W[i] === one) inside(i, 41); } }
    if (typo && w.length > 3 && !/\d/.test(w)) { const a = w[0], b = w[1];
      const near = x => { const max = w.length > 7 || (w.length > 6 && Math.abs(w.length - x.length) < 2) || (w.length > 5 && this.folk.has(x)) ? 2 : 1, c = x[0]; if ((c !== a && !(c === b && x[1] === a)) || x.length < w.length - max) return 0;
        let e = edits(w, x, max); if (e > max && last && x.length > w.length) e = edits(w, x.slice(0, w.length), 1) + .5; return e > max ? 0 : x.length > w.length ? e : e + .3; }; // a letter left out is the commonest slip, so "powr" is power before poor
      for (const x of W) { const e = near(x) - (this.folk.has(x) ? .4 : 0); if (e > 0) { put(x, 3 + e * 2); if (e < (this.fix[w]?.[1] ?? 9)) this.fix[w] = [x, e]; } }
      if (!out.size && B) for (let i = 0; i < B.W.length; i++) if (near(B.W[i])) inside(i, 43); }
    return out; }

  search(raw, { scope = '', limit = 60, typo = true, short = false, again = false } = {}) {
    const q = norm(raw); if (!q) return { hits: [], q, words: [] };
    // A pasted address of this site.
    const at = raw.trim().match(/^https?:\/\/[^/]+\/([\w-]+)\/?(?:[?#].*)?$/)?.[1], page = at && this.docs.find(d => d.slug === at); if (page) return { hits: [{ d: page, s: 0, tier: 0 }], total: 1, q, words: [], mark: [], near: false, partial: false, intent: false, quarter: false, label: 'best' }; if (at && !again) return this.search(at.replace(/-/g, ' '), { scope, limit, typo, short, again: true });
    const ep = raw.trim().match(/^(?:#|ep(?:isode)?\.?\s*#?)\s*(\d{1,3})$/i)?.[1] || raw.trim().match(/^\d{1,3}$/)?.[0];
    if (ep) { const hits = this.docs.filter((d) => d.t === 'post' && episode(this.core.posts[d.i][0]) === ep).map((d) => ({ d, s: 0, tier: 0 })); if (hits.length && (!scope || scopeOk(hits[0].d, scope, this.core.kinds))) return { hits, total: hits.length, q, words: [ep], mark: [ep], near: false, partial: false, intent: false, quarter: false, label: 'best' }; if (/^\s*[#e]/i.test(raw)) return { hits: [], total: 0, q, words: [ep], mark: [ep], episode: ep, label: '' }; }
    let toks = q.replace(/\b(first|second|third|fourth) quarter\b/g, (m, w) => 'q' + (['first', 'second', 'third', 'fourth'].indexOf(w) + 1)).split(' '); let intent = false, quarter = 0;
    if (!/^(should|how|why)\b/.test(q) && toks.some(t => INTENT.has(t)) && toks.some(t => !INTENT.has(t) && !STOP.has(t))) { intent = /\b(who|own|owns|owned|holds?|held|holding|holders|bought|sold|stock|shares|ticker)\b/.test(q); if (intent) toks = toks.filter(t => !INTENT.has(t)); }
    else if (/\b(bought|sold|held)\b/.test(q) && toks.every(t => INTENT.has(t) || STOP.has(t))) toks = ['13f']; // "stocks sold": the filings, which no longer say it
    toks = toks.flatMap(t => { let m; if ((m = t.match(/^([1-4])q(\d\d|\d{4})?$/))) return ['q' + m[1], ...(m[2] ? [m[2].length === 2 ? '20' + m[2] : m[2]] : [])]; if ((m = t.match(/^q([1-4])(\d\d|\d{4})$/))) return ['q' + m[1], m[2].length === 2 ? '20' + m[2] : m[2]]; if ((m = t.match(/^(20\d\d)q([1-4])$/))) return ['q' + m[2], m[1]]; return [t]; });
    quarter = toks.some(t => /^q[1-4]$|^20[12]\d$/.test(t)); const latest = toks.includes('latest') || toks.includes('newest'); if (latest) toks = toks.filter(t => t !== 'latest' && t !== 'newest');
    const real = toks.filter(t => !STOP.has(t)); const words = [...new Set(real.length ? real : toks)]; if (!words.length) return { hits: [], q, words };
    this.fix = {}; this.bits = words.every(w => w.length < 4); // "jo iv": every word is the start of one
    const maps = fuzzy => { const M = words.map((w, i) => this.find(w, i === words.length - 1, fuzzy, short && q.length === 1));
      // "fly wheel" is also looked for as "flywheel".
      for (let i = 0; i + 1 < words.length; i++) { const w = words[i] + words[i + 1]; if (w.length > 5 && (this.vocab.has(w) || i + 2 === words.length)) for (const [d, c] of this.find(w, i + 2 === words.length, false)) if (c < 40) for (const m of [M[i], M[i + 1]]) if (!(m.get(d) <= c)) m.set(d, c); }
      return M; };
    const all = M => { let small = M[0]; for (const m of M) if (m.size < small.size) small = m;
      const hits = []; for (const d of small.keys()) { let s = 0, worst = 0, ok = true; for (const m of M) { const c = m.get(d); if (c === undefined) { ok = false; break; } s += c; if (c > worst) worst = c; } if (ok) hits.push([d, s / M.length, worst, 1]); } return hits; };
    // Words that stand only in the text of a post have to be one name there, or one word beside a title that has the rest.
    const name = words.length > 1 && !!this.body?.by.get(words[0])?.some(n => words.every(w => (' ' + this.body.N[n] + ' ').includes(` ${w} `))); // then one word in the title is not enough
    const together = M => ([d]) => { const doc = this.docs[d]; if (doc.t !== 'post') return true; const inText = [], rest = []; M.forEach((m, k) => { const c = m.get(d); (c >= 40 ? inText : rest).push(c >= 40 ? words[k] : c); }); return !inText.length || (inText.length > 1 ? !rest.some(c => c >= 30) && this.says(doc.i, inText) : !name && rest.every(c => c < 10)); };
    const inScope = id => !scope || scopeOk(this.docs[id], scope, this.core.kinds), kept = h => h.filter(x => inScope(x[0]));
    const good = h => h.some(([d, , worst]) => { const g = this.docs[d].g; return worst < 40 && g !== 'head' && g !== 'quote'; });
    // 1 every word as typed. 2 each word corrected by itself. 3 the posts that have the most of what was typed, rare words counting most.
    let near = false, partial = false, M = maps(false), hits = kept(all(M)).filter(together(M)); const loose = new Set();
    if (typo && !good(hits)) { M = maps(true); const had = new Set(hits.map(h => h[0])), more = kept(all(M)).filter(h => !had.has(h[0]) && h[2] < 40); for (const h of more) loose.add(h[0]); near = good(more) || !hits.length; hits.push(...more);
      if (!good(hits)) { const n = this.docs.length, weight = M.map(m => { let who = EMPTY.has(words[M.indexOf(m)]) ? .01 : 1; for (const [d, c] of m) if (c < 10 && this.docs[d].g === 'person') { who *= 1.6; break; } return who * Math.log(1 + n / (m.size || 30)); }), // a name says more than any other word
          sum = weight.reduce((a, b) => a + b, 0), seen = new Set(hits.map(h => h[0])), part = new Map();
        M.forEach((m, k) => { for (const [d, c] of m) if (c < 40 && (c % 10 < 3 || words[k].length > 6) && !seen.has(d) && inScope(d) && (words[k].length > 3 || c % 10 < 1)) part.set(d, (part.get(d) || 0) + weight[k] * (1 - c / 90)); }); // a word that only the text has says nothing about the post
        const top = Math.max(0, ...part.values()) / sum < .45 ? [] : [...part].sort((a, b) => b[1] - a[1]).slice(0, 60); /* under half of what was typed is a guess, not a match */ if (!hits.length) partial = top.length > 0; for (const [d, v] of top) hits.push([d, 0, 0, v / sum]); } }
    const qp = ' ' + words.join(' '), bare = q.replace(/^(the|a) /, ''), picked = this.picks[q] || {};
    const res = []; for (const [id, avg, worst, part] of hits) { const d = this.docs[id], off = loose.has(id);
      // Tier: 0 the name itself, 1 starts with, 2 whole phrase, 3 all in the title, 4 names and kinds, 5 summary, 6 near-miss, 7 text of the post, then posts with only some of the words
      let tier = part < 1 ? 6.4 + 4 * (1 - part) : worst >= 40 ? 7 + (off ? 1 : 0) : off ? 6 + (worst >= 30 ? 2 : worst >= 10 ? .8 : 0) : worst >= 30 ? 5 : worst >= 10 ? 4 : 3;
      if (part < 1 || worst >= 40) ; else if (!off) { if (d.alias === bare || named(d, bare) || d.tk === bare || (d.words && d.words.includes(q))) tier = 0; else if (d.g === 'person' && bare.length > 5 && d.alias.startsWith(bare) && d.alias.length - bare.length < 3) tier = 0; else if (d.alias && d.alias.startsWith(bare) && (d.t !== 'cmd' || bare.length > 2)) tier = 1; else if (d.nt.includes(qp)) tier = 2; }
      else { if (d.alias && Math.abs(d.alias.length - bare.length) < 3 && edits(d.alias, bare, 2) <= 2) tier = 5; }
      let s = tier * 10 + avg * .12 - d.pop * .9;
      const g = d.g;
      if (g === 'person') s += d.profiled && tier === 0 ? 9.5 : d.essays > 7 && tier < 3 ? -9 : d.essays ? 3 : 16; else if (g === 'company') s += d.essays ? 6 : 16; else if (g === 'topic') s += 8; else if (g === 'page') s += 3;
      else if (g === 'command') s += tier <= 1 ? -9 : 8; else if (g === 'head') s += 16; else if (g === 'quote') s += 18;
      else if (g === 'stock') s += intent ? -40 : (d.tk === bare || named(d, bare)) && bare.length > 1 ? -14 : 8;
      else if (g === 'filing') { s += quarter ? -8 : d.latest ? 3 : 30; s -= (d.q % 10 + Math.floor(d.q / 10) * 4 - 8096) * (quarter ? 3 : .15); if (!d.latest) s += d.pop * .9; /* one investor's quarters go newest first, whatever was read most */ if (tier === 0 && d.latest) s -= 4; }
      else { if (d.kind === this.PROFILE && tier === 0) s -= 6; if (tier < 4 && d.alias) s -= 3 * Math.min(1, words.length / d.alias.split(' ').length); if (d.pod) s += 4; } // the more of the title is typed the better, and the post before the episode about it
      const pk = picked[key(d)]; if (pk) s -= pk > 1 ? 12 + Math.min(8, pk * 2) : 4; // once is a nudge, twice is a habit
      res.push({ d, s, tier, text: worst >= 40, part: part < 1, off }); }
    res.sort((a, b) => a.s - b.s || (b.d.date || 0) - (a.d.date || 0) || a.d.id - b.d.id);
    let out = this.rank(raw, res, { q, words, intent, quarter, scope });
    // A slip of the finger: put it right and look again, so "bufett" gives what "buffett" gives. Only words the site does not have are changed.
    if (typo && !again && out.label !== 'best') { const f = this.fix, bad = words.filter(w => f[w] && !this.knows(w) && !this.body?.ask.knows(w)), who = this.whom(q); if (who || bad.length) { const r = this.search(who || q.split(' ').map(w => (bad.includes(w) ? f[w][0] : w)).join(' '), { scope, limit, typo, short, again: true }); this.fix = f; if (r.label === 'best' || (r.label === 'answer' && out.label !== 'near')) return { ...r, q, words, near: true, label: 'near', mark: [...words, ...r.mark] }; if (r.label === 'part' && !out.hits.length) out = r; } }

    return { hits: out.hits.slice(0, limit), total: out.hits.length, q, words, mark: [...words, ...Object.values(this.fix).map(x => x[0])], near: out.label === 'near', partial: out.label === 'part', label: out.label, word: out.word, intent, quarter }; }

  // A question about holdings with nothing in it but trading words and a name: the investor's newest filing, or the stock with everybody who reported it.
  held(q) { if (!TRADE.test(q)) return null; const w = q.split(' ').filter(x => !AROUND.has(x) && !EMPTY.has(x)); if (!w.length) { if (!/\b(13f|funds?|investors?|hedge)\b/.test(q)) return null; const l = this.docs.filter(d => d.t === 'format' && this.core.kinds[d.i][0] === '13f'); return l.length ? l.map(d => ({ d, s: 0, tier: 0 })) : null; } if (w.length > 4) return null; // no name in it: "what did the big funds sell" -> all the filings
    const f = this.core.filers.map((x, i) => [i, ' ' + norm(x.join(' ')) + ' ']).filter(([i, n]) => this.latest[i] !== undefined && w.every(x => n.includes(` ${x} `))).map(x => x[0]);
    if (f.length === 1) { const all = this.docs.filter(d => d.t === 'post' && d.f === f[0]).sort((a, b) => b.q - a.q); return all.length ? all.map(d => ({ d, s: 0, tier: 0 })) : null; }
    const c = this.docs.filter(d => d.t === 'stock' && (w.length < 2 && (d.tks.includes(w[0]) && w[0].length > 1 || (ALIAS[d.main] || '').split(' ').includes(w[0])) || d.alias === w.join(' ') || (w[0].length > 3 && d.alias.split(' ')[0] === w[0] && w.every(x => d.alias.split(' ').includes(x))))).sort((a, b) => b.pop - a.pop);
    return c.length ? c.slice(0, 1).map(d => ({ d, s: 0, tier: 0 })) : null; }
  // An investor and a stock: "berkshire apple", "does ackman own meta". The answer is one line of a filing, or that there is none.
  pair(words) { const h = this.deep?.hold; if (!h || words.length < 2 || words.length > 9) return null; const w = words.filter(x => !INTENT.has(x) && !EMPTY.has(x)); if (w.length < 2) return null;
    for (const d of this.docs) { if (d.t !== 'stock') continue; const name = d.alias.split(' '), had = d.tks.find(t => t && t.length > 1 && w.includes(t)) || (ALIAS[d.main] || '').split(' ').find(t => t && w.includes(t)), rest = w.filter(x => (had ? x !== had : !name.includes(x))); if (rest.length === w.length || !rest.length || (!had && !w.includes(name[0]))) continue;
      const own = this.deep.co[d.i][2], f = h.filers.filter(i => { const n = ' ' + norm(this.core.filers[i].join(' ')) + ' '; return rest.every(x => x.length > 2 && n.includes(` ${x} `)); }).sort((a, b) => (own.find(x => x[0] === b)?.[1] ?? -1) - (own.find(x => x[0] === a)?.[1] ?? -1))[0]; if (f === undefined) continue;
      return { d, s: 0, tier: 0, filer: f, holds: own.find(x => x[0] === f) || null }; }
    return null; }
  // Is this the full name of somebody the posts speak of? "howard marks", not "write better".
  named(words) { return words.length === 2 && !!this.body.by.get(words[0])?.some(n => this.body.N[n] === words.join(' ')); }
  knows(w) { const W = this.body?.W; return this.vocab.has(w) || !!W && W[seek(W, w)] === w; }
  // The person meant, when each word is a letter or two off: "waren buffet", "charly munger".
  whom(q) { const a = q.split(' '); if (a.length < 2) return ''; let best = '', least = 9; for (const p of this.people) { const b = p.split(' '); if (b.length !== a.length || p === q) continue; let sum = 0; for (let i = 0; i < a.length && sum < 9; i++) { const max = b[i].length > 5 ? 2 : 1, e = a[i][0] === b[i][0] ? edits(a[i], b[i], max) : 9; sum += e > max ? 9 : e; } if (sum < least) { least = sum; best = p; } } return least < 4 ? best : ''; }

  // Puts names and titles beside the lines that answer a question, and says honestly what the first row is:
  // best (the name or title typed), near (after correcting a word), answer (a line in the post has it), text (only the text says it), part (only some of the words), or '' for nothing.
  rank(raw, res, { q, words, intent, quarter, scope }) {
    const off = !scope && nothing(raw); if (off) { const d = this.docs.find(d => (d.t === 'tag' ? this.core.tags[d.i][1] : d.slug) === off); return { hits: d ? [{ d, s: 0, tier: 9 }] : [], label: d ? 'none' : '' }; }
    const pair = this.pair(words); if (pair && !scope) return { hits: [pair, ...res.filter(h => h.d.t === 'stock' && h.d.i === pair.d.i), ...res.filter(h => !h.part && h.d.t !== 'stock')], label: 'best' };
    const trade = !scope && this.held(norm(raw.replace(/['\u2019]s\b/g, ''))); if (trade) return { hits: [...trade, ...res.filter(h => !h.part && !h.text && !trade.some(t => t.d === h.d))], label: 'best', quarter: trade[0].d.g === 'filing' };
    // In quote marks: a heading that says exactly this comes first.
    if (/^\s*["\u201c]/.test(raw)) { const l = res.filter(h => h.d.g === 'head' && (' ' + norm(h.d.main) + ' ').includes(` ${q} `)); if (l.length) return { hits: [...l, ...res.filter(h => !h.part && !l.includes(h))], label: 'best' }; }
    // "what should i read next" asks for the lists, not for a post with those words.
    if (/^(what|which|any)\b.*\b(reads?|books?)\b/.test(q) && matter(raw).every(w => READ.has(w)) && !scope) { const l = this.docs.filter(d => (d.t === 'tag' && d.main === 'Reading Lists') || (d.t === 'format' && d.main === 'Books')).reverse(); if (l.length) return { hits: l.map(d => ({ d, s: 0, tier: 0 })), label: 'best' }; }
    // Two letters are somebody's initials: "w b".
    if (/^\w \w$/.test(q)) { const l = this.docs.filter(d => d.g === 'person' && d.alias.split(' ').map(w => w[0]).join(' ') === q && (!scope || scopeOk(d, scope, this.core.kinds))).sort((a, b) => b.pop - a.pop); if (l.length) return { hits: l.map(d => ({ d, s: 0, tier: 0 })), label: 'best' }; }
    const plain = /^(how|what|whats|why|when|where|should|is|are|can|do|does|i|im|my|who)\b/.test(q) || words.length > 3, whole = res.filter(h => !h.part), part = res.filter(h => h.part), top = whole[0];
    const thing = h => h.d.g !== 'head' && h.d.g !== 'quote' && !(h.d.g === 'command' && h.tier > 1), first = whole.find(h => thing(h) && !h.text), n = matter(raw).length;
    const all = this.body && n && !(intent && first && first.tier < 4) && !quarter ? this.body.ask.find(raw, this.fix, w => this.knows(w)).filter(a => !this.named(words) || this.says(a.p, words) || words.every(w => this.body.ask.isBy(a.p, w))).filter((a, i, l) => a.score > l[0].score * .55 && a.whole >= .3).map(a => ({ d: this.byPost[a.p], s: 0, tier: 3, head: a.h, line: a.line, ask: a.score, sure: a.sure, whole: a.whole })).filter(h => !scope || scopeOk(h.d, scope, this.core.kinds)) : [], hits = all[0]?.sure ? all : [];
    const mine = hits.find(h => h.d === first?.d), beaten = n > 1 && hits.length && first?.tier > 2.9 && first.tier < 4.1 && (plain || (hits[0].line?.kind === 'title' && /\b(books?|best|top|greatest)\b/.test(q))) && hits[0].ask - (mine ? mine.ask : 0) > .03; // a question: a title that has the words by chance loses to a line that answers it
    const word = first?.off && hits.length && words.every(w => this.knows(w) || this.body.ask.inLine(w)); // "negotiate" is no slip: the posts say "negotiating"
    const strong = first && !beaten && !word && (first.off ? first.tier <= 6.8 : first.tier <= (plain ? 3 : 4));
    const add = (a, b) => { const seen = new Set(a.map(h => h.d.id)); return [...a, ...b.filter(h => !seen.has(h.d.id))]; };
    const apart = first && !first.off && plain && !quarter && first.tier > 3.9; // a question whose words stand apart in a title and a tag: no answer
    if (strong || (first && !hits.length && !first.off && !(apart && n > 1 && this.body))) { const lead = whole.filter(h => thing(h) && !h.text && h.tier <= first.tier + 1.5), rest = whole.filter(h => !lead.includes(h)); return { hits: add(add([first, ...lead.filter(h => h !== first)], plain || first.tier > 2.9 ? hits.slice(0, 4) : []), rest), label: first.off || apart ? 'near' : 'best' }; } // a question whose words stand apart in a post is close, not best
    if (hits.length) return { hits: add(hits, whole), label: 'answer' };
    if (top) return { hits: whole, label: first?.off ? 'near' : top.text ? 'text' : 'best' };
    if (all.length) return { hits: add(all.slice(0, 3), plain ? [] : part.filter(h => h.s <= part[0].s + .8)), label: 'part' };
    if (part.length && (!plain || quarter)) return { hits: part.filter(h => h.s <= part[0].s + .8), label: 'part' };
    // Nothing fits. One name in it may still stand in a few posts: "why did sears fail" -> the posts that say Sears.
    if (this.body && !scope && n < 3) { let best = null; for (const w of matter(raw)) { const k = seek(this.body.W, w); if (w.length > 3 && this.body.W[k] === w && this.body.by.has(w)) { const l = this.posts(k); if (l.length < 7 && (!best || l.length < best.l.length)) best = { w, l }; } } const known = matter(raw).every(w => this.knows(w)); if (best && known) return { hits: best.l.map(p => ({ d: this.byPost[p], s: 0, tier: 7, text: true })), label: 'word', word: best.w }; }
    return { hits: [], label: '' }; }
}
export const key = d => d.t + ':' + (d.slug ?? d.i);
const named = (d, w) => d.t === 'stock' && (d.tks.includes(w) || !!ALIAS[d.main]?.split(' ').includes(w)); // goog, google, facebook
// A scope is a format's address, or one of people, topics, quotes, commands.
export function scopeOk(d, s, kinds) { switch (s) { case '': return true; case 'quotes': return d.g === 'quote'; case 'people': return d.g === 'person'; case 'topics': return (d.g === 'topic' && d.t === 'tag') || d.g === 'company'; case 'commands': return d.g === 'command'; case '13f': return d.g === 'filing' || d.g === 'stock'; }
  return d.g === 'post' && kinds[d.kind][0] === s; }

// Which letters to mark: the start of any word the reader typed. Neighbours join, so two words get one stroke of the pen.
export function marks(text, words) {
  const out = [], re = /[\p{L}\p{N}'’-]+/gu; let m;
  while ((m = re.exec(text))) {
    const n = norm(m[0]).replace(/ /g, ''); let best = 0; for (const w of words) if (w.length > best && n.startsWith(w)) best = w.length;
    if (!best) continue;
    let i = m.index, c = 0; const end = i + m[0].length; while (i < end && c < best) { if (/[\p{L}\p{N}]/u.test(text[i])) c++; i++; }
    const last = out.at(-1); if (last && !text.slice(last[1], m.index).trim()) last[1] = i; else out.push([m.index, i]);
  }
  return out;
}
