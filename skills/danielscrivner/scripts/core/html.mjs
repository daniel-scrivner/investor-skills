// Turns one post's HTML into Markdown, and keeps what a page has that Markdown loses: heading addresses and videos.
import { clean, decode } from './text.mjs';

const DROP = new Set(['script', 'style', 'svg', 'noscript', 'template', 'form', 'button', 'input', 'select', 'textarea', 'object', 'head', 'dialog', 'audio', 'video']);
const VOID = new Set(['br', 'hr', 'img', 'input', 'meta', 'link', 'source', 'wbr', 'col', 'area', 'base', 'embed', 'track']);
const BLOCK = new Set(['p', 'div', 'section', 'article', 'figure', 'figcaption', 'main', 'header', 'footer', 'aside', 'dl', 'dt', 'dd', 'details', 'summary', 'center']);
// Finds the end of the tag that starts at i, reading each letter once. A quote counts only as an attribute's value, as in a
// browser. -1: the page stops inside a tag, and what is left is dropped, as a browser does.
function tagEnd(s, i) { let value = false; for (let j = i + 1; j < s.length; j++) { const c = s[j]; if (c === '>') return j + 1; if (value && (c === '"' || c === "'")) { j = s.indexOf(c, j + 1); if (j < 0) return -1; value = false; } else if (c === '=') value = true; else if (c > ' ') value = false; } return -1; }
function* tags(s) { for (let i = s.indexOf('<'); i >= 0 && i < s.length;) { const c = s[i + 1] || ''; let end; if (s.startsWith('<!--', i)) { const e = s.indexOf('-->', i + 4); end = e < 0 ? s.length : e + 3; } else if (c === '!' || c === '?') { const e = s.indexOf('>', i); end = e < 0 ? s.length : e + 1; } else if (/[a-z]/i.test(c) || (c === '/' && /[a-z]/i.test(s[i + 2] || ''))) { end = tagEnd(s, i); if (end < 0) { yield [i, s.length, '<!']; return; } } else { i = s.indexOf('<', i + 1); continue; } yield [i, end, s.slice(i, Math.min(end, i + 20000))]; i = s.indexOf('<', end); } }
function attrs(tag) { const m = new Map(), re = /[\s/]*([^\s/>=]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+)))?/y; re.lastIndex = tag.match(/^<[a-z0-9-]+/i)?.[0].length ?? 1; for (let n = 0, a; n < 100 && (a = re.exec(tag)); n++) { const k = a[1].toLowerCase(); if (!m.has(k)) m.set(k, decode(a[2] ?? a[3] ?? a[4] ?? '')); } return m; }
const attr = (tag, name) => attrs(tag).get(name) ?? '';
// Text a reader cannot see is not passed on: that is where hidden orders to a model would sit.
const UNSEEN_STYLE = /(^|;)(display:none|visibility:(hidden|collapse)|opacity:0?\.?0*(%|;|!|$)|font-size:0?\.?0*(px|r?em|%|pt)?(;|!|$)|(left|right|top|text-indent|margin-left|margin-top):-\d{3,}|color:(transparent|rgba\([^)]*,0?\.?0*\))|clip:rect\(0|clip-path:inset\((50|100)%|(max-)?(width|height):[01](\.0+)?(px)?(;|!|$))/;
const hidden = (tag) => { const a = attrs(tag); if (a.has('hidden') || a.has('inert') || /^true$/i.test(a.get('aria-hidden') || '')) return true; if (/(^|\s)(sr-only|visually-hidden|visuallyhidden|screen-reader-text)(\s|$)/i.test(a.get('class') || '')) return true; const st = a.get('style'); return !!st && UNSEEN_STYLE.test(clean(st).slice(0, 3000).toLowerCase().replace(/\/\*.*?\*\//g, '').replace(/\s+/g, '')); };

export function link(href, base = 'https://www.danielscrivner.com/') {
  let u; try { u = new URL(href, base); } catch { return ''; }
  if (!/^(https?|mailto):$/.test(u.protocol)) return '';
  if (u.searchParams.get('ref') === 'danielscrivner.com') u.searchParams.delete('ref');
  return u.href.replace(/\(/g, '%28').replace(/\)/g, '%29');
}

export function toMarkdown(html) {
  const headings = []; let done = '', out = '', at = 0, skip = null, depth = 0; // skip: the hidden or unwanted element we are inside
  const lists = [], links = []; let quote = 0, pre = false, table = null, cell = null, heading = null;
  const put = (s) => { if (cell !== null) cell += s; else if (heading) heading.text += s; else out += s; };
  // Only the end of the text is looked at, so a long page costs no more per tag than a short one.
  const trimEnd = (drop) => { let i = out.length; while (i && drop.includes(out[i - 1])) i--; if (i < out.length) out = out.slice(0, i); };
  const gap = () => { if (cell !== null) { if (cell && !cell.endsWith(' ')) cell += ' '; } else if (!heading) { trimEnd(' \t\n'); if (out) out += '\n\n'; } };
  const text = (raw) => { if (skip) return; let s = clean(decode(raw)); if (!pre) s = s.replace(/\s+/g, ' '); if (!s) return;
    if (!pre && cell === null && !heading && (!out || out.endsWith('\n'))) s = s.replace(/^ /, ''); if (table && cell === null) return; put(s); };
  const src = String(html || '');
  for (const [from, end, t] of tags(src)) {
    text(src.slice(at, from)); at = end; if (out.length > 20000) { done += out.slice(0, -2000); out = out.slice(-2000); } // only the end is ever changed, so the rest is put away if (t[1] === '!' || t[1] === '?') continue;
    const close = t[1] === '/', name = t.slice(close ? 2 : 1).match(/^[a-z0-9-]+/i)?.[0].toLowerCase(); if (!name) continue;
    if (skip) { if (name === skip) depth += close ? -1 : 1; if (depth <= 0) skip = null; continue; }
    if (!close && VOID.has(name) && name === 'img' && hidden(t)) continue;
    if (!close && !VOID.has(name) && (DROP.has(name) || hidden(t))) { skip = name; depth = 1; continue; }
    const h = name.match(/^h([1-6])$/);
    if (h) { if (!close) { gap(); heading = { level: +h[1], id: attr(t, 'id'), text: '' }; } else if (heading) { const g = heading; heading = null; g.text = g.text.replace(/[*\s]+/g, ' ').trim(); if (g.text) { headings.push(g); g.at = done.length + out.length; out += `${'#'.repeat(Math.max(2, g.level))} ${g.text}\n\n`; } } }
    else if (name === 'br') put(cell !== null || heading ? ' ' : quote ? '\n' : '  \n');
    else if (name === 'hr') { gap(); put('---'); gap(); }
    else if (name === 'strong' || name === 'b') { if (!heading && cell === null) put('**'); }
    else if (name === 'em' || name === 'i') { if (!heading && cell === null) put('*'); }
    else if (name === 'code') { if (!pre) put('`'); }
    else if (name === 'pre') { gap(); put('```'); put('\n'); pre = !close; if (close) gap(); }
    else if (name === 'a') { if (!close) { links.push(link(attr(t, 'href'))); if (links.at(-1)) put('['); } else { const u = links.pop(); if (u) put(`](${u})`); } }
    else if (name === 'ul' || name === 'ol') { if (!close) { if (!lists.length) gap(); else if (!out.endsWith('\n')) out += '\n'; lists.push({ n: 0, ol: name === 'ol' }); } else { lists.pop(); if (!lists.length) gap(); } }
    else if (name === 'li') { if (!close) { const l = lists.at(-1) || { n: 0 }; l.n++; if (cell === null && !out.endsWith('\n')) out += '\n'; put(`${'  '.repeat(Math.min(8, Math.max(0, lists.length - 1)))}${l.ol ? l.n + '.' : '-'} `); } else if (cell === null) { trimEnd(' \t\n'); out += '\n'; } }
    else if (name === 'blockquote') { gap(); if (!close) { quote++; put('\u0001'); } else { quote = Math.max(0, quote - 1); put('\u0002'); gap(); } }
    else if (name === 'table') { if (!close) { gap(); table = []; } else if (table) { const rows = table.filter((r) => r.length).slice(0, 5000); table = null; cell = null; const w = Math.min(40, rows.reduce((n, r) => Math.max(n, r.length), 0)); rows.forEach((r, i) => { put('| ' + Array.from({ length: w }, (_, j) => (r[j] || '').replace(/\|/g, '\\|')).join(' | ') + ' |\n'); if (!i) put('|' + ' --- |'.repeat(w) + '\n'); }); gap(); } }
    else if (name === 'tr') { if (!close && table) table.push([]); }
    else if (name === 'td' || name === 'th') { if (!table) continue; if (!close) cell = ''; else { (table.at(-1) || table[table.push([]) - 1]).push((cell || '').replace(/\s+/g, ' ').trim()); cell = null; } }
    else if (name === 'img') { const alt = clean(attr(t, 'alt')).replace(/[\[\]\s]+/g, ' ').trim(); if (alt && alt.length < 400) put(` (Picture: ${alt}) `); }
    else if (name === 'iframe') { if (close) continue; const v = attr(t, 'src').match(/youtube(?:-nocookie)?\.com\/embed\/(?!videoseries)([\w-]{11})(?![\w-])/); gap(); if (v) { put(`Video: https://www.youtube.com/watch?v=${v[1]}`); gap(); } skip = 'iframe'; depth = 1; }
    else if (BLOCK.has(name)) { if (lists.length && name === 'p') { if (close) put(' '); } else gap(); }
  }
  text(src.slice(at));
  // Quotes were marked, because a quote can hold paragraphs and lists.
  let q = 0; const lines = (done + out).split('\n').map((l) => { const up = (l.match(/\u0001/g) || []).length, down = (l.match(/\u0002/g) || []).length; q += up; const s = l.replace(/[\u0001\u0002]/g, ''), now = q; q = Math.max(0, q - down); return now && (s.trim() || !down) ? '> ' + s : s; });
  // Line by line, so that a page full of blanks or stars costs no more than any other.
  const kept = []; for (let l of lines) { const end = l.trimEnd(); l = end && l.endsWith('  ') && !end.startsWith('|') ? end + '  ' : end; l = l.replace(/\*\*([ \t]{0,20})\*\*/g, '$1'); if (/^(?:> )?[ \t]{0,20}\*{1,4}$/.test(l.trimEnd())) l = ''; if (l === '>' && !(kept.at(-1) || '').startsWith('> ')) l = ''; if (l === '' && (!kept.length || kept.at(-1) === '')) continue; if (!l.startsWith('>') && kept.at(-1) === '>') { kept.pop(); if (l === '' && kept.at(-1) === '') continue; } kept.push(l); }
  const markdown = kept.join('\n').trim();
  return { markdown, headings, plain: markdown.replace(/\]\([^)]*\)/g, ']').replace(/https?:\/\/\S+/g, ' ').replace(/[*_`#>|[\]]/g, ' ') };
}

// The part of a page that is the writing. The theme promises one element with the class post-content around it.
export function article(page) {
  const open = page.match(/<(div|section|article|main)\b(?=[^<>]{0,2000}?\sclass=(?:"[^"<>]{0,1000}?(?<![\w-])post-content(?![\w-])|'[^'<>]{0,1000}?(?<![\w-])post-content(?![\w-])))[^<>]{0,3000}>/i);
  if (!open) return null;
  const re = new RegExp(`<(/?)${open[1]}\\b[^<>]{0,5000}>`, 'gi'), from = open.index + open[0].length; re.lastIndex = from; let n = 1;
  for (let m; (m = re.exec(page));) { n += m[1] ? -1 : 1; if (!n) return page.slice(from, m.index); }
  return page.slice(from, page.search(/<\/(article|main)>/i) > from ? page.search(/<\/(article|main)>/i) : from + 400000);
}

const tagless = (s) => { let out = '', at = 0; for (const [from, end] of tags(s)) { out += s.slice(at, from); at = end; } return clean(decode(out + s.slice(at))).replace(/\s+/g, ' ').trim(); };
const inside = (page, name, most) => { const a = page.search(new RegExp(`<${name}\\b`, 'i')); if (a < 0) return ''; const b = page.indexOf('>', a) + 1, c = b ? page.slice(b, b + most).search(new RegExp(`</${name}`, 'i')) : -1; return c < 0 ? '' : tagless(page.slice(b, b + c)); };
export function facts(page) {
  const head = page.slice(0, 300000), found = new Map(); let n = 0; for (const [, , t] of tags(head)) { if (/^<\/head/i.test(t) || n > 400) break; if (!/^<meta\b/i.test(t)) continue; n++; const a = attrs(t), k = a.get('property') || a.get('name'); if (k && !found.has(k)) found.set(k, clean(a.get('content') || '').replace(/\s+/g, ' ').trim()); }
  const meta = (k) => found.get(k) || '';
  return { title: (inside(page, 'h1', 5000) || meta('og:title') || inside(head, 'title', 5000)).slice(0, 400), description: meta('description') || meta('og:description'), published: meta('article:published_time').slice(0, 10), updated: meta('article:modified_time').slice(0, 10), closed: /class="[^"<>]{0,500}\b(gh-post-upgrade-cta|post-access-cta|gate)\b/.test(page) };
}
