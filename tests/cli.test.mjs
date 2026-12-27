import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import test from 'node:test';
import { run } from '../cli/main.mjs';
import { RECEIPT, catalog } from '../cli/files.mjs';
import { cli, fresh, root, snapshot } from './help.mjs';

const names = catalog().map((s) => s.name), claude = (home, ...p) => path.join(home, '.claude/skills', ...p);
// The program as a person at the keyboard sees it. `answers` are given in turn. One too few is an error.
async function typed(home, argv, answers = []) {
  const lines = [], asked = [], left = [...answers];
  const code = await run(argv, { home, env: {}, cwd: home, out: (t) => lines.push(t), err: (t) => lines.push(t), ask: async (q) => { asked.push(q); if (!left.length) throw new Error(`not expected: ${q}`); return left.shift(); } });
  assert.equal(left.length, 0, 'fewer questions than expected'); return { code, out: lines.join('\n'), asked };
}
// Makes an installed skill look like an older version whose text was different.
function age(home, name, file = 'SKILL.md') {
  const at = claude(home, name), r = JSON.parse(fs.readFileSync(path.join(at, RECEIPT), 'utf8')), text = 'an older text\n';
  fs.writeFileSync(path.join(at, file), text); r.version = '0.9.0'; r.files[file] = sha(text); fs.writeFileSync(path.join(at, RECEIPT), JSON.stringify(r));
}
const sha = (t) => createHash('sha256').update(t).digest('hex');

test('with no command it lists every skill and writes nothing', () => {
  const home = fresh('.claude'), r = cli(home); assert.equal(r.code, 0); for (const n of names) assert.match(r.out, new RegExp(n)); assert.deepEqual(snapshot(home), {});
});
test('add puts in exactly the files of the package, and names each one first', () => {
  const home = fresh('.claude'), r = cli(home, 'add', 'check-the-work'); assert.equal(r.code, 0, r.err); assert.ok(!r.network);
  const got = snapshot(home), want = snapshot(path.join(root, 'skills/check-the-work'));
  assert.deepEqual(Object.keys(got).sort(), [...Object.keys(want), RECEIPT].map((f) => path.join('.claude/skills/check-the-work', f)).sort());
  for (const [f, text] of Object.entries(want)) assert.equal(got[path.join('.claude/skills/check-the-work', f)], text);
  const said = r.out.indexOf('is in ~'); for (const f of Object.keys(got)) { const at = r.out.indexOf(`~/${f}`); assert.ok(at > 0 && at < said, f); }
});
test('a dry run shows the same files and writes nothing', () => {
  const home = fresh('.claude'); for (const args of [['add', '--all'], ['add', 'read-a-13f', '--app', 'codex']]) { const r = cli(home, ...args, '--dry-run'); assert.equal(r.code, 0); assert.match(r.out, /SKILL\.md {2}\(new\)/); assert.match(r.out, /Nothing was written/); } assert.deepEqual(snapshot(home), {});
});
test('each app gets its folder, and a folder two apps share is written once', () => {
  const home = fresh(); assert.equal(cli(home, 'add', 'check-the-work', '--app', 'claude,codex', '--app=cursor').code, 0);
  assert.deepEqual([...new Set(Object.keys(snapshot(home)).map((f) => f.split(path.sep).slice(0, 2).join('/')))].sort(), ['.agents/skills', '.claude/skills']);
  const to = fresh(); assert.equal(cli(to, 'add', '--all', '--dir', 'project/.claude/skills').code, 0); assert.ok(names.every((n) => fs.existsSync(path.join(to, 'project/.claude/skills', n, 'SKILL.md'))));
});
test('it does not guess when no app or more than one is found', () => {
  const none = fresh(), a = cli(none, 'add', 'check-the-work'); assert.equal(a.code, 1); assert.match(a.err, /Say where/); assert.deepEqual(snapshot(none), {});
  const two = fresh('.claude', '.codex'), b = cli(two, 'add', 'check-the-work'); assert.equal(b.code, 1); assert.match(b.err, /Claude Code, Codex/); assert.deepEqual(snapshot(two), {});
});
test('CLAUDE_CONFIG_DIR moves the folder of Claude Code', async () => {
  const home = fresh('else'); assert.equal(await run(['add', 'check-the-work', '--app', 'claude'], { home, env: { CLAUDE_CONFIG_DIR: path.join(home, 'else') }, out() {}, err() {} }), 0); assert.ok(fs.existsSync(path.join(home, 'else/skills/check-the-work/SKILL.md')));
});
test('add twice changes nothing', () => {
  const home = fresh('.claude'); cli(home, 'add', '--all'); const before = snapshot(home), r = cli(home, 'add', '--all'); assert.equal(r.code, 0); assert.match(r.out, /Nothing to change/); assert.deepEqual(snapshot(home), before);
});
test('update shows first, and writes only after a yes', () => {
  const home = fresh('.claude'); cli(home, 'add', '--all'); const good = snapshot(home); age(home, 'check-the-work'); const old = snapshot(home);
  const a = cli(home, 'update'); assert.match(a.out, /0\.9\.0 to /); assert.match(a.out, /SKILL\.md {2}\(change\)/); assert.match(a.out, /--yes/); assert.deepEqual(snapshot(home), old);
  assert.equal(cli(home, 'update', '--yes').code, 0); assert.deepEqual(snapshot(home), good);
});
test('update takes out a file the skill no longer has, unless it was edited', () => {
  for (const edited of [false, true]) {
    const home = fresh('.claude'); cli(home, 'add', 'check-the-work'); const at = claude(home, 'check-the-work'), r = JSON.parse(fs.readFileSync(path.join(at, RECEIPT)));
    fs.mkdirSync(path.join(at, 'old')); fs.writeFileSync(path.join(at, 'old/gone.md'), edited ? 'mine' : 'x'); r.files['old/gone.md'] = sha('x'); r.version = '0.9.0'; fs.writeFileSync(path.join(at, RECEIPT), JSON.stringify(r));
    assert.equal(cli(home, 'update', '-y').code, 0); assert.equal(fs.existsSync(path.join(at, 'old')), edited);
  }
  // A file that only changed the case of its name must still be there afterwards.
  const home = fresh('.claude'); cli(home, 'add', 'check-the-work'); const f = claude(home, 'check-the-work', RECEIPT), r = JSON.parse(fs.readFileSync(f)); r.version = '0.9.0'; r.files['skill.md'] = r.files['SKILL.md']; fs.writeFileSync(f, JSON.stringify(r));
  assert.equal(cli(home, 'update', '-y').code, 0); assert.ok(fs.existsSync(claude(home, 'check-the-work/SKILL.md')));
});
test('an edited file is never replaced without a question', () => {
  const home = fresh('.claude'); cli(home, 'add', 'check-the-work'); const f = claude(home, 'check-the-work/SKILL.md'); age(home, 'check-the-work'); fs.writeFileSync(f, 'my own words');
  for (const args of [['update'], ['update', '--yes'], ['add', 'check-the-work'], ['add', 'check-the-work', '-y']]) { const r = cli(home, ...args); assert.match(r.out, /EDITED by you/, args.join(' ')); assert.equal(fs.readFileSync(f, 'utf8'), 'my own words', args.join(' ')); }
});
test('asked about an edited file: no keeps it and is remembered, yes replaces it', async () => {
  const make = () => { const home = fresh('.claude'); cli(home, 'add', 'check-the-work'); age(home, 'check-the-work'); fs.writeFileSync(claude(home, 'check-the-work/SKILL.md'), 'my own words'); return home; };
  const a = make(), r = await typed(a, ['update'], ['n', 'y']); assert.match(r.asked[0], /You edited .*SKILL\.md/); assert.equal(fs.readFileSync(claude(a, 'check-the-work/SKILL.md'), 'utf8'), 'my own words');
  const again = await typed(a, ['update']); assert.match(again.out, /edited by you, kept/); assert.equal(again.asked.length, 0);
  const b = make(); await typed(b, ['update'], ['y', 'y']); assert.equal(fs.readFileSync(claude(b, 'check-the-work/SKILL.md'), 'utf8'), fs.readFileSync(path.join(root, 'skills/check-the-work/SKILL.md'), 'utf8'));
});
test('a person is asked before anything is written, and only yes is a yes', async () => {
  for (const no of ['', 'n', 'yep', 'nein']) { const home = fresh('.claude'); const r = await typed(home, ['add', 'check-the-work'], [no]); assert.equal(r.code, 0); assert.deepEqual(snapshot(home), {}); }
  const home = fresh('.claude'); await typed(home, [], ['check-the-work, read-a-13f', 'y']); assert.deepEqual(fs.readdirSync(claude(home)).sort(), ['check-the-work', 'read-a-13f']); assert.deepEqual((await typed(fresh('.claude'), [], [''])).code, 0);
});
test('a folder of the same name from somewhere else is left alone', async () => {
  const home = fresh('.claude/skills/check-the-work'), f = claude(home, 'check-the-work/SKILL.md'); fs.writeFileSync(f, 'another skill'); const before = snapshot(home);
  const r = cli(home, 'add', 'check-the-work', '-y'); assert.equal(r.code, 1); assert.match(r.out, /not put there by this program/); assert.deepEqual(snapshot(home), before);
  assert.equal(cli(home, 'remove', 'check-the-work', '-y').code, 1); assert.deepEqual(snapshot(home), before); await typed(home, ['add', 'check-the-work'], ['n']); assert.deepEqual(snapshot(home), before);
});
test('the same files put there by another installer are taken over without a change', () => {
  const home = fresh('.claude/skills'); fs.cpSync(path.join(root, 'skills/check-the-work'), claude(home, 'check-the-work'), { recursive: true }); const r = cli(home, 'add', 'check-the-work'); assert.equal(r.code, 0); assert.match(r.out, /check-the-work\/\.investor-skills\.json {2}\(new/); assert.doesNotMatch(r.out, /SKILL\.md/);
});
test('it does not write through a link', { skip: process.platform === 'win32' }, () => {
  const home = fresh('.claude/skills', 'real'); fs.symlinkSync(path.join(home, 'real'), claude(home, 'check-the-work')); const r = cli(home, 'add', 'check-the-work', '-y'); assert.equal(r.code, 1); assert.match(r.out, /is a link/); assert.deepEqual(fs.readdirSync(path.join(home, 'real')), []);
  const two = fresh('.claude/skills/check-the-work', 'real'); fs.symlinkSync(path.join(two, 'real'), claude(two, 'check-the-work/scripts')); assert.equal(cli(two, 'add', 'check-the-work', '-y').code, 1); assert.deepEqual(fs.readdirSync(path.join(two, 'real')), []);
});
test('remove shows first, then takes out only what it put in', async () => {
  const home = fresh('.claude'); cli(home, 'add', '--all'); const before = snapshot(home), a = cli(home, 'remove', 'check-the-work'); assert.match(a.out, /--yes/); assert.deepEqual(snapshot(home), before);
  fs.writeFileSync(claude(home, 'check-the-work/notes.txt'), 'mine'); fs.appendFileSync(claude(home, 'check-the-work/SKILL.md'), '\nmine'); const r = cli(home, 'remove', 'check-the-work', '-y'); assert.equal(r.code, 0); assert.match(r.out, /notes\.txt/);
  assert.deepEqual(fs.readdirSync(claude(home, 'check-the-work')).sort(), ['SKILL.md', 'notes.txt']); assert.ok(fs.existsSync(claude(home, 'read-a-13f/SKILL.md')));
  assert.equal(cli(home, 'remove', 'read-a-13f', '-y').code, 0); assert.ok(!fs.existsSync(claude(home, 'read-a-13f'))); await typed(home, ['remove', 'danielscrivner'], ['n']); assert.ok(fs.existsSync(claude(home, 'danielscrivner/SKILL.md')));
});
test('a receipt that points out of the folder is not believed', () => {
  const home = fresh('.claude'); cli(home, 'add', 'check-the-work'); fs.writeFileSync(path.join(home, 'precious'), 'x'); const f = claude(home, 'check-the-work', RECEIPT);
  for (const p of ['../../../precious', '/etc/hosts', 'a/../../../../precious']) { const r = JSON.parse(fs.readFileSync(f)); fs.writeFileSync(f, JSON.stringify({ version: '0.1.0', files: { ...r.files, [p]: sha('x') } })); cli(home, 'remove', 'check-the-work', '-y'); cli(home, 'update', '-y'); assert.equal(fs.readFileSync(path.join(home, 'precious'), 'utf8'), 'x', p); fs.writeFileSync(f, JSON.stringify(r)); }
});
test('a newer version that is already there is left alone', () => {
  const home = fresh('.claude'); cli(home, 'add', 'check-the-work'); const f = claude(home, 'check-the-work', RECEIPT), r = JSON.parse(fs.readFileSync(f)); r.version = '99.0.0'; fs.writeFileSync(f, JSON.stringify(r)); const before = snapshot(home);
  for (const c of ['add', 'update']) { assert.match(cli(home, c, 'check-the-work', '-y').out, /newer than this package/); assert.deepEqual(snapshot(home), before); }
});
test('wrong words get a plain answer and write nothing', () => {
  const home = fresh('.claude'); for (const [args, say] of [[['add'], /Say which/], [['add', 'nope'], /no skill "nope"/], [['add', '../x'], /no skill/], [['remove', '../x'], /not the name/], [['add', 'check-the-work', '--app', 'word'], /not an app/], [['add', 'check-the-work', '--dir'], /needs a value/], [['add', 'check-the-work', '--dir', ''], /needs a value/], [['remove', 'check-the-work', '--dir=', '--yes'], /needs a value/], [['add', 'check-the-work', '--app', ','], /needs a value/], [['fly'], /no command/], [['add', '--force'], /no option/], [['add', 'check-the-work', '--app', 'constructor'], /not an app/]]) { const r = cli(home, ...args); assert.equal(r.code, 2, args.join(' ')); assert.match(r.err, say); }
  assert.deepEqual(snapshot(home), {});
});
test('the installer has no way to the network, runs nothing, and has no install step or dependency', () => {
  for (const f of fs.readdirSync(path.join(root, 'cli'))) assert.doesNotMatch(fs.readFileSync(path.join(root, 'cli', f), 'utf8'), /node:(net|http|https|http2|tls|dgram|dns|child_process|worker_threads|vm)|fetch\(|WebSocket|\beval\(|import\(/, f);
  const p = JSON.parse(fs.readFileSync(path.join(root, 'package.json'), 'utf8')); for (const s of ['preinstall', 'install', 'postinstall', 'prepare']) assert.ok(!p.scripts[s], s); assert.ok(!p.dependencies && !p.optionalDependencies && !p.peerDependencies && !p.devDependencies);
});
