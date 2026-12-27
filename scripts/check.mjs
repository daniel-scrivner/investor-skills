// What every skill here must hold to. Runs in the tests, and before npm packs anything. No network.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { build } from './build.mjs';

const WORDS = 'The MIT license covers the instructions and the code. The words in scripts/data belong to their owners.';

const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) => (['.git', 'node_modules'].includes(e.name) ? [] : e.isDirectory() ? walk(path.join(dir, e.name)) : [path.join(dir, e.name)]));

// Claude Code reads "$" and a digit in the text of a SKILL.md as an argument, so "$297.2 billion" can arrive as ".2 billion".
// Newer versions let "\$2" through, but other apps would show the backslash. So: write "297.2 billion dollars".
// It also runs !`command` when the skill loads, which no skill here may do.
export function textFaults(body) {
  const faults = [];
  body.split('\n').forEach((line, i) => {
    const m = line.match(/\$\d[\d.,]*|\$ARGUMENTS\b/); if (m) faults.push(`line ${i + 1} of the text: "${m[0]}" is read by Claude Code as an argument. Write the amount in words, such as "5 dollars"`);
    if (/(^|\s)!`|^\s*(```|~~~)+!/.test(line)) faults.push(`line ${i + 1} of the text: a command that would run by itself when the skill loads`);
  });
  return faults;
}

export function check(root) {
  const faults = [], bad = (where, what) => faults.push(`${where}: ${what}`), read = (f) => fs.readFileSync(path.join(root, f), 'utf8');
  const list = JSON.parse(read('skills.json')).skills, license = read('LICENSE'), names = list.map((s) => s.name);
  const folders = fs.readdirSync(path.join(root, 'skills')).sort();
  if (folders.join() !== [...names].sort().join()) bad('skills.json', `lists ${names.join(', ')}, but skills/ holds ${folders.join(', ')}`);

  for (const s of list) {
    const at = `skills/${s.name}`; if (!fs.existsSync(path.join(root, at, 'SKILL.md'))) { bad(at, 'has no SKILL.md'); continue; }
    const text = read(`${at}/SKILL.md`), m = text.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/); if (!m) { bad(at, 'SKILL.md has no frontmatter'); continue; }
    const [, front, body] = m, field = (k) => front.match(new RegExp(`^${k}: (.*)$`, 'm'))?.[1].trim() || '';
    if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(s.name) || s.name.length > 64) bad(at, 'the name breaks the open format');
    if (field('name') !== s.name) bad(at, `the name in SKILL.md is "${field('name')}", not the name of the folder`);
    if (!field('description') || field('description').length > 1024) bad(at, 'the description must have 1 to 1,024 letters');
    if (field('compatibility').length > 500) bad(at, 'compatibility is over 500 letters');
    if (field('license') !== 'MIT') bad(at, 'license must be MIT');
    if (!/^ {2}version: "\d+\.\d+\.\d+"$/m.test(front)) bad(at, 'metadata has no version such as "1.0.0"');
    if (text.split('\n').length > 500) bad(at, 'SKILL.md is over 500 lines');
    if (!s.line || !s.needs) bad(at, 'skills.json needs a line and what it needs');
    if (!fs.existsSync(path.join(root, at, 'LICENSE')) || read(`${at}/LICENSE`) !== license) bad(at, 'LICENSE is missing or differs from the one of the repository');
    if (fs.existsSync(path.join(root, at, 'scripts/data')) && (!body.includes(WORDS) || !read('README.md').includes(WORDS.replace('scripts/data', `\`${at}/scripts/data\``)))) bad(at, `carries scripts/data, so SKILL.md must say: ${WORDS} The README says the same with the whole path, in backticks.`);
    for (const f of textFaults(body)) bad(`${at}/SKILL.md`, f);
    for (const [, to] of body.matchAll(/\]\((?!https?:|#)([^)\s]+)\)/g)) if (!fs.existsSync(path.join(root, at, to))) bad(at, `links to ${to}, which is not there`);
  }

  for (const f of walk(root)) {
    const rel = path.relative(root, f).split(path.sep).join('/');
    if (fs.lstatSync(f).isSymbolicLink()) { bad(rel, 'is a link'); continue; }
    if (rel.startsWith('skills/') && /(^|\/)(\.|__pycache__)/.test(rel)) bad(rel, 'does not belong in a skill');
    const text = fs.readFileSync(f, 'utf8');
    for (const [mail] of text.matchAll(/[\w.+-]+@[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,}\b/gi)) if (!/@example\.(com|org)$|^git@github\.com$/i.test(mail)) bad(rel, `holds an email address: ${mail}`);
    if (/\/(Users|home)\/[a-z]|[A-Z]:\\Users\\|\/private\/tmp\//.test(text.replace(/https?:\/\/\S+/g, ''))) bad(rel, 'holds a path of somebody\'s computer');
    if (/\b(gh[pousr]_\w{20,}|github_pat_\w{20,}|npm_\w{30,}|sk-[\w-]{20,}|AKIA[A-Z0-9]{16})\b|-----BEGIN [A-Z ]*PRIVATE KEY/.test(text)) bad(rel, 'holds something that looks like a key');
  }
  for (const [f, text] of Object.entries(build(root))) if (!fs.existsSync(path.join(root, f)) || read(f) !== text) bad(f, 'is out of date. Run: npm run build');
  return faults;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const faults = check(path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'));
  for (const f of faults) console.error(`- ${f}`);
  console.log(faults.length ? `Faults: ${faults.length}.` : 'Every skill holds to the rules.');
  process.exitCode = faults.length ? 1 : 0;
}
