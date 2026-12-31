// Repo and skill invariants. Runs in npm test and before npm packs anything. No network.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { build } from './build.mjs';

const WORDS = 'The MIT license covers the instructions and the code. The words in scripts/data belong to their owners.';
const VAGUE_OPENERS = /^(helps? (you |the user )?|a skill (for|that|to)|this skill )/i;

const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) => (
  ['.git', 'node_modules', 'drafts'].includes(e.name) ? [] : e.isDirectory() ? walk(path.join(dir, e.name)) : [path.join(dir, e.name)]
));

export function textFaults(body) {
  const faults = [];
  const lines = body.split('\n');
  let fence = false;
  for (let i = 0; i < lines.length; i++) {
    const l = lines[i];
    if (/^```/.test(l)) { fence = !fence; continue; }
    if (fence) continue;
    const stripped = l.replace(/`[^`]*`/g, '');
    if (/\$\d/.test(stripped)) faults.push('line ' + (i + 1) + ': "$" before a digit is read by Claude Code as an argument — write the amount in words');
    if (/(?:^|[\s(])!`[^`]+`/.test(l)) faults.push('line ' + (i + 1) + ': a command that would run by itself (!`...`) is forbidden');
  }
  return faults;
}

export function check(root) {
  const errors = [];
  const warnings = [];
  const read = (f) => fs.readFileSync(path.join(root, f), 'utf8');
  const pkg = JSON.parse(read('package.json'));
  const list = JSON.parse(read('skills.json'));
  const rootLicense = read('LICENSE');

  for (const f of walk(root)) {
    if (fs.lstatSync(f).isSymbolicLink()) errors.push('Symlink forbidden: ' + path.relative(root, f));
  }

  if (pkg.dependencies && Object.keys(pkg.dependencies).length) errors.push('package.json must have zero runtime dependencies');
  for (const s of ['preinstall', 'install', 'postinstall', 'prepare']) {
    if (pkg.scripts && pkg.scripts[s]) errors.push('package.json must not define ' + s + ' script');
  }

  const onDisk = fs.readdirSync(path.join(root, 'skills'), { withFileTypes: true }).filter((d) => d.isDirectory()).map((d) => d.name).sort();
  const inList = list.skills.map((s) => s.name).sort();
  if (JSON.stringify(onDisk) !== JSON.stringify(inList)) {
    errors.push('skills/ holds (' + onDisk.join(',') + '), which does not match skills.json (' + inList.join(',') + ')');
  }

  let catalogChars = 0;
  for (const s of list.skills) {
    const dir = path.join(root, 'skills', s.name);
    const mdPath = path.join(dir, 'SKILL.md');
    if (!fs.existsSync(mdPath)) { errors.push(s.name + ': missing SKILL.md'); continue; }
    const md = fs.readFileSync(mdPath, 'utf8');
    const lines = md.split('\n').length;
    if (lines > 500) errors.push(s.name + ': SKILL.md has ' + lines + ' lines (hard limit 500)');
    else if (lines > 300) warnings.push(s.name + ': SKILL.md has ' + lines + ' lines (soft limit 300)');

    const fmMatch = md.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
    if (!fmMatch) { errors.push(s.name + ': missing YAML frontmatter'); continue; }
    const [, fm, body] = fmMatch;
    const nameVal = fm.match(/^name:\s*(.+)$/m)?.[1]?.trim();
    const descVal = fm.match(/^description:\s*(.+)$/m)?.[1]?.trim();
    const verMatch = fm.match(/^ {2}version:\s*"([\d.]+)"$/m);
    if (nameVal !== s.name) errors.push(s.name + ': frontmatter name mismatch');
    if (!verMatch) errors.push(s.name + ': metadata.version must be quoted "x.y.z"');
    if (!descVal) errors.push(s.name + ': missing description');
    else {
      catalogChars += descVal.length;
      if (descVal.length > 320) errors.push(s.name + ': description is ' + descVal.length + ' chars (limit 320)');
      if (VAGUE_OPENERS.test(descVal)) errors.push(s.name + ': description starts with vague opener');
    }

    for (const fault of textFaults(body)) errors.push(s.name + ': ' + fault);
    const emails = (body.match(/[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}/g) || []).filter((e) => !/@example\.(com|org|net)$/i.test(e));
    if (emails.length) errors.push(s.name + ': contains real email address ' + emails.join(', '));
    if (/(?:^|[\s"'`(])(\/Users\/|\/home\/[a-z][a-z0-9_-]+\/|\/workspace\/)/i.test(body)) errors.push(s.name + ': contains path on a computer');
    if (fs.existsSync(path.join(dir, 'scripts', 'data')) && !body.includes('belong to their owners')) errors.push(s.name + ': SKILL.md must say the words belong to their owners');

    const licPath = path.join(dir, 'LICENSE');
    if (!fs.existsSync(licPath)) errors.push(s.name + ': missing LICENSE');
    else {
      const lic = fs.readFileSync(licPath, 'utf8');
      const hasData = fs.existsSync(path.join(dir, 'scripts', 'data'));
      const expected = hasData ? rootLicense.trimEnd() + '\n\n' + WORDS + '\n' : rootLicense;
      if (lic !== expected && lic !== rootLicense) errors.push(s.name + ': LICENSE does not match root LICENSE');
    }

    const scriptsDir = path.join(dir, 'scripts');
    if (fs.existsSync(scriptsDir)) {
      const scriptText = walk(scriptsDir).filter((f) => !f.includes(path.sep + 'data' + path.sep) && /\.(py|mjs|js)$/.test(f)).map((f) => fs.readFileSync(f, 'utf8')).join('\n');
      if (/sec\.gov/i.test(scriptText) && !md.includes('<!-- partial:sec-user-agent -->')) {
        errors.push(s.name + ': scripts touch sec.gov but SKILL.md is missing <!-- partial:sec-user-agent -->');
      }
    }

    const refDir = path.join(dir, 'references');
    if (fs.existsSync(refDir)) {
      for (const rf of fs.readdirSync(refDir).filter((f) => f.endsWith('.md'))) {
        if (!md.includes('references/' + rf)) errors.push(s.name + ': orphan reference file references/' + rf);
      }
    }
  }

  if (catalogChars > 9600) errors.push('Combined catalog descriptions = ' + catalogChars + ' chars (limit 9600)');

  const built = build(root);
  const snippetLines = built['AGENTS.snippet.md'].split('\n').length;
  if (snippetLines > 45) errors.push('AGENTS.snippet.md has ' + snippetLines + ' lines (limit 45)');

  for (const [f, expected] of Object.entries(built)) {
    const abs = path.join(root, f);
    if (!fs.existsSync(abs) || fs.readFileSync(abs, 'utf8') !== expected) {
      errors.push('Generated file out of date (run npm run build): ' + f);
    }
  }

  for (const w of warnings) console.warn('WARN:', w);
  return errors;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
  const errors = check(root);
  if (errors.length) {
    for (const e of errors) console.error('FAIL:', e);
    process.exit(1);
  }
  console.log('check: ok');
}
