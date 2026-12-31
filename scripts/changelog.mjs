// Assembles changelog.d/*.md fragments into CHANGELOG.md under a target version header.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const dir = path.join(root, 'changelog.d');
const files = fs.existsSync(dir) ? fs.readdirSync(dir).filter((f) => f.endsWith('.md')).sort() : [];
if (!files.length) { console.log('changelog: no fragments in changelog.d/'); process.exit(0); }
const ver = process.argv[2] || JSON.parse(fs.readFileSync(path.join(root, 'package.json'), 'utf8')).version;
const date = new Date().toISOString().slice(0, 10);
const body = files.map((f) => fs.readFileSync(path.join(dir, f), 'utf8').trim()).join('\n\n');
console.log('## [' + ver + '] - ' + date + '\n\n' + body + '\n');
