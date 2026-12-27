// Reads the package and the reader's skills folders, and is the only file here that writes.
// It writes inside <skills folder>/<skill name>/ and nowhere else. It does not use the network and starts no other program.
import { createHash, randomBytes } from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export const RECEIPT = '.investor-skills.json'; // what was installed, with the checksum of each file as it was then
export const packageInfo = JSON.parse(fs.readFileSync(path.join(root, 'package.json'), 'utf8'));
const sum = (bytes) => createHash('sha256').update(bytes).digest('hex');

export const tree = (dir, at = '') => fs.readdirSync(path.join(dir, at), { withFileTypes: true }).sort((a, b) => (a.name < b.name ? -1 : 1))
  .flatMap((e) => (e.isDirectory() ? tree(dir, at ? `${at}/${e.name}` : e.name) : [at ? `${at}/${e.name}` : e.name]));

// The skills in this package: the list in skills.json, the version from each SKILL.md.
export function catalog() {
  return JSON.parse(fs.readFileSync(path.join(root, 'skills.json'), 'utf8')).skills.map((s) => {
    if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(s.name)) throw new Error('skills.json holds a name that is not the name of a skill.');
    const dir = path.join(root, 'skills', s.name), version = fs.readFileSync(path.join(dir, 'SKILL.md'), 'utf8').match(/^ {2}version: "?([\d.]+)"?$/m)[1];
    return { ...s, version, dir, paths: tree(dir) };
  });
}

function newer(a, b) {
  const [x, y] = [a, b].map((v) => v.split('.').map(Number));
  for (let i = 0; i < 3; i++) if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) > (y[i] || 0);
  return false;
}

const kind = (p) => { try { const s = fs.lstatSync(p); return s.isSymbolicLink() ? 'link' : s.isDirectory() ? 'folder' : s.isFile() ? 'file' : 'other'; } catch (e) { if (e.code === 'ENOENT' || e.code === 'ENOTDIR') return ''; throw e; } };
const safe = (p) => typeof p === 'string' && p !== '' && !p.includes('\\') && !path.posix.isAbsolute(p) && !/^[a-z]:/i.test(p) && p.split('/').every((x) => x && x !== '.' && x !== '..');

// A receipt lies in the reader's folder, so it is not trusted: paths that lead out of the folder make it void.
function receipt(home) {
  if (kind(path.join(home, RECEIPT)) !== 'file') return null;
  try {
    const r = JSON.parse(fs.readFileSync(path.join(home, RECEIPT), 'utf8'));
    if (!/^\d+\.\d+\.\d+$/.test(r.version) || !r.files || typeof r.files !== 'object' || !Object.entries(r.files).every(([p, h]) => safe(p) && /^[0-9a-f]{64}$/.test(h))) return null;
    return r;
  } catch { return null; }
}

// Is there a skill of this name in this folder? Its version is empty if something else put it there.
export function installed(dir, name) {
  const home = path.join(dir, name), k = kind(home);
  return k ? { version: k === 'folder' ? receipt(home)?.version || '' : '' } : null;
}

// Something on the way to a file that is not a plain folder, such as a link to another place.
function blocked(home, file) {
  let at = home;
  for (const part of file.split('/').slice(0, -1)) { at = path.join(at, part); const k = kind(at); if (k && k !== 'folder') return at; }
  const k = kind(path.join(home, file)); return k && k !== 'file' ? path.join(home, file) : '';
}

// What installing would do to each file. Nothing is written here.
export function look(dir, skill) {
  const home = path.join(dir, skill.name), k = kind(home), plan = { from: '', files: [], old: {} };
  if (k === 'link') return { ...plan, stop: `${home} is a link to another folder, so another installer looks after it. Left alone.` };
  if (k && k !== 'folder') return { ...plan, stop: `${home} is there already and is not a folder. Left alone.` };
  const have = k ? receipt(home) : null, old = have?.files || {};
  if (have && newer(have.version, skill.version)) return { ...plan, from: have.version, stop: `You have ${have.version}, which is newer than this package. Left alone. For the newest: npx investor-skills@latest update` };
  Object.assign(plan, { from: have?.version || '', old });
  // Where Skill.md and SKILL.md are one file, as on most Macs, taking out the old spelling would take out the new file.
  const lower = new Set(skill.paths.map((p) => p.toLowerCase())), before = Object.keys(old).filter((p) => skill.paths.includes(p) || !lower.has(p.toLowerCase()));
  for (const p of [...new Set([...skill.paths, ...before])]) {
    const bad = blocked(home, p); if (bad) return { ...plan, files: [], stop: `${bad} is a link or a folder where a file should be. Left alone.` };
    const mine = skill.paths.includes(p) ? sum(fs.readFileSync(path.join(skill.dir, p))) : '', there = kind(path.join(home, p)) ? sum(fs.readFileSync(path.join(home, p))) : '';
    const what = mine
      ? !there ? 'new' : there === mine ? 'same' : there === old[p] ? 'change' : old[p] === mine ? 'yours' : 'clash'
      : !there ? 'gone' : there === old[p] ? 'drop' : 'left';
    plan.files.push({ path: p, what, mine, there });
  }
  plan.receipt = !have || have.version !== skill.version || skill.paths.some((p) => !old[p]) || plan.files.some((f) => f.what === 'gone' || (f.what === 'same' && old[f.path] !== f.mine));
  return plan;
}

function put(file, bytes) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const part = `${file}.${randomBytes(6).toString('hex')}.part`; // written beside it, then renamed, so a file is never half there
  try { fs.writeFileSync(part, bytes, { flag: 'wx', mode: 0o644 }); fs.renameSync(part, file); } catch (e) { fs.rmSync(part, { force: true }); throw e; }
}

const prune = (home, file) => { for (let d = path.posix.dirname(file); ; d = path.posix.dirname(d)) { try { fs.rmdirSync(path.join(home, d === '.' ? '' : d)); } catch { return; } if (d === '.') return; } };

export function write(dir, skill, plan) {
  const home = path.join(dir, skill.name), files = {};
  for (const f of plan.files) {
    const to = path.join(home, f.path);
    if (f.what === 'new' || f.what === 'change') {
      const now = kind(to) ? sum(fs.readFileSync(to)) : '';
      if (now !== f.there) throw Object.assign(new Error('changed'), { code: 'the file changed while this ran', path: to });
      put(to, fs.readFileSync(path.join(skill.dir, f.path)));
    } else if (f.what === 'drop') { fs.rmSync(to); prune(home, f.path); }
    // A kept file is listed with the sum of the version the reader turned down, so the same question is not asked twice.
    // If nobody was there to ask ("kept"), the old sum stays and the next run asks.
    if (f.mine) files[f.path] = f.what === 'kept' ? plan.old[f.path] || '0'.repeat(64) : f.mine;
  }
  put(path.join(home, RECEIPT), `${JSON.stringify({ from: 'investor-skills', skill: skill.name, version: skill.version, files }, null, 2)}\n`);
}

export function remove(dir, name) {
  const home = path.join(dir, name), old = receipt(home).files, files = [];
  for (const p of Object.keys(old)) { if (blocked(home, p)) continue; const at = path.join(home, p); if (kind(at)) files.push({ path: p, edited: sum(fs.readFileSync(at)) !== old[p] }); }
  files.push({ path: RECEIPT, edited: false });
  const ours = new Set(files.map((f) => f.path)), others = tree(home).filter((p) => !ours.has(p));
  return { files, others, go() {
    for (const f of files) if (!f.keep) { fs.rmSync(path.join(home, f.path)); prune(home, f.path); }
    return kind(home) ? tree(home) : [];
  } };
}
