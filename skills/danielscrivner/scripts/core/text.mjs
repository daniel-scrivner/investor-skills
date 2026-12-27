// Small text tools. No dependencies.

// Characters a reader cannot see but a model can: control codes, zero-width marks, text direction switches, and the
// "tag" block that can carry a whole hidden sentence. They have no use in these pages, so they go.
const UNSEEN = /[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F-\u009F\u00AD\u034F\u061C\u115F\u1160\u17B4\u17B5\u180B-\u180F\u200B-\u200F\u202A-\u202E\u2060-\u206F\u3164\uFE00-\uFE0F\uFEFF\uFFA0\uFFF9-\uFFFB]|[\u{E0000}-\u{E0FFF}]|[\u{1D173}-\u{1D17A}]/gu;
export const clean = (s) => String(s ?? '').replace(UNSEEN, '');

const NAMED = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', ndash: '–', mdash: '—', hellip: '…', lsquo: '‘', rsquo: '’', ldquo: '“', rdquo: '”', copy: '©', reg: '®', trade: '™', bull: '•', middot: '·', times: '×', deg: '°', eacute: 'é', frac12: '½', ensp: ' ', emsp: ' ', thinsp: ' ', shy: '', zwnj: '', minus: '−', larr: '←', rarr: '→', check: '✓', frac14: '¼', frac34: '¾', pound: '£', euro: '€' };
export const decode = (s) => s.replace(/&(#x[0-9a-f]{1,6}|#\d{1,7}|[a-z][a-z0-9]{1,30});/gi, (m, e) => {
  if (e[0] !== '#') return NAMED[e] ?? NAMED[e.toLowerCase()] ?? m;
  const n = e[1].toLowerCase() === 'x' ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10);
  return n > 0 && n <= 0x10ffff && !(n >= 0xd800 && n < 0xe000) ? String.fromCodePoint(n) : ''; });

export const fold = (s) => s.normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase().replace(/['’‘]/g, '');
export const words = (s) => fold(s).split(/[^\p{L}\p{N}]+/u).filter(Boolean);
export const day = (n) => new Date(n * 864e5).toISOString().slice(0, 10);
export const cut = (s, n) => { if (s.length <= n) return s; const c = s.slice(0, n), i = c.lastIndexOf(' '); return c.slice(0, i > n * 0.6 ? i : n) + '…'; };
export const plural = (n, one, many = one + 's') => `${n} ${n === 1 ? one : many}`;
