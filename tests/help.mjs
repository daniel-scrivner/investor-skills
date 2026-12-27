import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

export const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const offline = path.join(root, 'tests/offline');

const made = [];
process.on('exit', () => made.forEach((d) => fs.rmSync(d, { recursive: true, force: true })));

// An empty home folder for each test. Nothing here knows or touches the real one.
export function fresh(...folders) {
  const home = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'investor-skills-test-')));
  for (const f of folders) fs.mkdirSync(path.join(home, f), { recursive: true });
  made.push(home);
  return home;
}

export function program(command, args, home, cwd = home) {
  const node = command === 'node', env = { PATH: process.env.PATH, HOME: home, USERPROFILE: home, PYTHONPATH: offline, PYTHONDONTWRITEBYTECODE: '1' };
  const r = spawnSync(node ? process.execPath : command, node ? ['--import', path.join(offline, 'block.mjs'), ...args] : args, { cwd, env, encoding: 'utf8' });
  return { code: r.status, out: r.stdout, err: r.stderr, network: r.stderr.includes('NETWORK') };
}

export const cli = (home, ...args) => program('node', [path.join(root, 'cli/cli.mjs'), ...args], home);

// Every file below a folder, with what is in it.
export function snapshot(dir, at = '') {
  if (!fs.existsSync(dir)) return {};
  return Object.fromEntries(fs.readdirSync(path.join(dir, at), { withFileTypes: true }).flatMap((e) => {
    const p = path.join(at, e.name); return e.isDirectory() ? Object.entries(snapshot(dir, p)) : [[p, fs.readFileSync(path.join(dir, p), 'utf8')]];
  }));
}
