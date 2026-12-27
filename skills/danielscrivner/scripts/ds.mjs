#!/usr/bin/env node
// Reads danielscrivner.com for an agent. It only reads: it has no way to send a form, an address or a message.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createSite, SiteError } from './core/site.mjs';
import { network, memory, pace } from './core/net.mjs';

const HELP = `Usage: node ds.mjs <command> [words] [--option value]

  map                                  sections, topics, people, pages
  search <words>                       --type books|speeches|13f...  --where auto|titles|inside  --limit 6
  browse                               --section books --topic strategy --sort newest|oldest|most_read|shortest|longest
                                       --year 2026 --max_minutes 10 --limit 10 --offset 0
  read <address or title>              --part "heading" or transcript or contents, --find "words", --offset n
  check <address or title>             --quote "exact words": are they on that page, word for word?
  copy <address or title>              the whole piece as Markdown, --out file.md to save it
  related <address or title>
  investor [name]                      --quarter "Q3 2026" --limit 25. No name: every investor
  compare <name>                       --from "Q2 2026" --to "Q3 2026"
  owns <company or ticker>             --quarter "Q3 2026", or --investor name for every quarter
  episodes [words or address]          --kind video|podcast --sort newest|oldest|most_read
  guides [words]                       Daniel's own guides. --guide "title" --page 5 reads one page
  skills                               Daniel's investing skills, read from the site
  step <action> [address]              subscribe sign_in manage join contact sponsor free_book share random`;

const [cmd, ...rest] = process.argv.slice(2), opt = {}, said = [];
for (let i = 0; i < rest.length; i++) { const m = rest[i].match(/^--([a-z_-]+)(?:=([\s\S]*))?$/); if (m) { const k = m[1].replace(/-/g, '_'), v = m[2] ?? (k === 'all' || rest[i + 1]?.startsWith('--') ? undefined : rest[++i]); if (v === undefined && k !== 'all') { console.error(`--${k} needs a value.`); process.exit(1); } opt[k] = v ?? true; } else said.push(rest[i]); }
const text = said.join(' ').trim(), num = (k) => (opt[k] === undefined ? undefined : Number.isFinite(+opt[k]) ? Math.max(0, Math.floor(+opt[k])) : (() => { throw new SiteError(`--${k} needs a number.`); })());

// Pages are kept for an hour in the user's cache folder, so asking again costs the site nothing. Only public page text is kept.
const dir = path.join(process.env.XDG_CACHE_HOME || path.join(os.homedir(), '.cache'), 'danielscrivner-site');
function disk() {
  try { fs.mkdirSync(dir, { recursive: true, mode: 0o700 }); } catch { return memory(); }
  const file = (k) => path.join(dir, 'v1' + k.replace(/[^a-z0-9-]+/gi, '_').slice(0, 180) + '.json');
  return { get: async (k) => { try { const e = JSON.parse(fs.readFileSync(file(k), 'utf8')); return e.until > Date.now() && e.k === k ? e.v : null; } catch { return null; } }, put: async (k, v, s) => { try { const f = file(k), t = `${f}.${process.pid}`; fs.writeFileSync(t, JSON.stringify({ k, v, until: Date.now() + s * 1000 }), { mode: 0o600 }); fs.renameSync(t, f); } catch { /* no cache is fine */ } } };
}
// Each command is a new process, so the count of recent requests sits in the same folder.
// It is taken under a lock, so commands that run side by side still ask one after the other.
function shared() {
  const f = path.join(dir, 'recent.json'), lock = path.join(dir, 'lock'), nap = (ms) => new Promise((r) => setTimeout(r, ms)), alone = pace();
  return async () => {
    let held = false; for (let n = 0; n < 200 && !held; n++) { try { fs.mkdirSync(lock); held = true; } catch (e) { if (e.code !== 'EEXIST') return alone(); try { if (Date.now() - fs.statSync(lock).mtimeMs > 5000) fs.rmdirSync(lock); } catch { /* another command let go of it */ } await nap(20 + Math.random() * 30); } } if (!held) throw new SiteError('Many commands are running at once. Try again in a moment.');
    let at; try { let l = []; try { l = JSON.parse(fs.readFileSync(f, 'utf8')).filter((t) => t > Date.now() - 3e5 && t < Date.now() + 6e4); } catch { /* first run */ } if (l.length >= 60) throw new SiteError('That is 60 pages in five minutes, which is the limit here. Wait a little, or use what you already have.'); at = Math.max(Date.now(), (l.at(-1) || 0) + 500); l.push(at); try { fs.writeFileSync(f, JSON.stringify(l)); } catch { /* no folder to write in */ } } finally { try { fs.rmdirSync(lock); } catch { /* gone already */ } }
    if (at > Date.now()) await nap(at - Date.now());
  };
}

const here = path.dirname(fileURLToPath(import.meta.url)), load = (n) => { let v; return async () => (v ||= JSON.parse(fs.readFileSync(path.join(here, 'data', `${n}.json`), 'utf8'))); };
const site = createSite({ data: { search: load('search'), words: load('words'), filings: load('filings'), media: load('media'), guides: load('guides') }, net: network({ agent: 'danielscrivner-skill/1.0', cache: disk(), wait: shared() }) });
const need = (what) => { if (!text) throw new SiteError(`Say ${what}.`); return text; };

const run = {
  map: () => site.browse(), search: () => site.search({ query: need('what to search for'), type: opt.type, where: opt.where, limit: num('limit') }),
  browse: () => site.browse({ section: opt.section || text || undefined, topic: opt.topic, sort: opt.sort, year: opt.year, max_minutes: num('max_minutes'), limit: num('limit'), offset: num('offset') }),
  read: () => site.read({ address: need('which piece'), part: opt.part, find: opt.find, offset: num('offset'), all: !!opt.all }),
  check: () => site.check({ address: opt.guide ? '' : need('which piece'), quote: opt.quote, guide: opt.guide }),
  async copy() { if (!opt.out) return site.copy({ address: need('which piece'), most: 1e9 }); const md = await site.markdown({ address: need('which piece') }), f = path.resolve(String(opt.out)); if (!/\.(md|markdown|txt)$/i.test(f)) throw new SiteError('Save to a file that ends in .md or .txt.'); if (/^(claude|agents|gemini|skill|memory|readme|copilot-instructions)(\.|$)/i.test(path.basename(f)) || f.slice(path.resolve('.').length).split(path.sep).some((d) => d.startsWith('.')) || /[\\/]\.(claude|cursor|codex|agents|github|gemini)[\\/]/i.test(f)) throw new SiteError('That name or folder is one an agent takes orders from. Save web text somewhere else.');
    if (fs.existsSync(f)) throw new SiteError(`${f} is already there. Choose another name.`); fs.writeFileSync(f, md, { flag: 'wx' }); return `Saved ${md.length} letters to ${f}`; },
  related: () => site.related({ address: need('which piece'), limit: num('limit') }), investor: () => site.investor({ investor: text || undefined, quarter: opt.quarter, limit: num('limit') }),
  compare: () => site.compare({ investor: need('which investor'), from: opt.from, to: opt.to }), owns: () => site.owners({ company: need('which company'), quarter: opt.quarter, investor: opt.investor }),
  guides: () => site.guides({ query: text, guide: opt.guide, page: num('page') }), skills: () => site.skills(), episodes: () => site.episodes({ query: text, kind: opt.kind, sort: opt.sort, limit: num('limit'), offset: num('offset') }), step: () => site.step({ action: said[0], address: said.slice(1).join(' '), network: opt.network }),
};
try { if (!cmd || !Object.hasOwn(run, cmd)) { console.log(HELP); process.exitCode = cmd && !/^(--?h|--?help|help)$/.test(cmd) ? 2 : 0; } else console.log(await run[cmd]()); }
catch (e) { console.error(e instanceof SiteError ? e.message : `Something went wrong: ${e.message}`); process.exitCode = 1; }
