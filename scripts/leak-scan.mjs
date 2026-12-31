// Public-repo leak scanner. Zero network, pure Node.js stdlib.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const IGNORE_DIRS = new Set(['.git', 'node_modules', 'drafts']);
const IGNORE_FILES = new Set([
  'BUILD_SPEC.md',
  'scripts/leak-scan.mjs',
  'skills/read-a-13f/scripts/splits.csv',
]);
const IGNORE_PREFIXES = ['skills/danielscrivner/scripts/data/'];
const ALLOW_EMAIL = /@(example\.(com|org|net)|users\.noreply\.github\.com)$/i;

const RULES = [
  { name: 'private-path', re: /(?:^|[\s"'`(])(\/workspace\/|\/home\/[a-z][a-z0-9_-]+\/|\/Users\/[a-z][a-z0-9_-]+\/)/i },
  { name: 'internal-brand', re: /\b(omni-knowledge|turos|secapi|witan|ibkr|1password|mihaljevic|latticework|scorecard v1)\b/i },
  { name: 'secret-token', re: /(sk-[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_-]{35}|ghp_[A-Za-z0-9]{30,}|op_service_account)/ },
];

const EMAIL_RE = /[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}/g;

function walk(dir, root) {
  const out = [];
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (IGNORE_DIRS.has(e.name)) continue;
    const abs = path.join(dir, e.name);
    const rel = path.relative(root, abs).replace(/\\/g, '/');
    if (e.isDirectory()) out.push(...walk(abs, root));
    else if (!IGNORE_FILES.has(rel) && !IGNORE_PREFIXES.some((p) => rel.startsWith(p))) out.push({ abs, rel });
  }
  return out;
}

export function scan(root) {
  const hits = [];
  for (const { abs, rel } of walk(root, root)) {
    const buf = fs.readFileSync(abs);
    if (buf.includes(0)) continue;
    const lines = buf.toString('utf8').split('\n');
    for (let i = 0; i < lines.length; i++) {
      const line = lines[i];
      for (const r of RULES) {
        if (r.re.test(line)) hits.push(rel + ':' + (i + 1) + ' [' + r.name + '] ' + line.trim().slice(0, 120));
      }
      for (const m of line.matchAll(EMAIL_RE)) {
        const email = m[0];
        if (!ALLOW_EMAIL.test(email) && email !== 'git@github.com') {
          hits.push(rel + ':' + (i + 1) + ' [real-email] ' + email);
        }
      }
    }
  }
  return hits;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
  const hits = scan(root);
  if (hits.length) {
    for (const h of hits) console.error('LEAK:', h);
    process.exit(1);
  }
  console.log('leak-scan: clean');
}
