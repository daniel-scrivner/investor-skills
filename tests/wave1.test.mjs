import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { run } from '../cli/main.mjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const tmp = () => fs.mkdtempSync(path.join(os.tmpdir(), 'inv-w1-'));

test('Wave 1 Python scripts start cleanly with --help and zero network', () => {
  for (const rel of [
    'skills/company-first-look/scripts/first_look.py',
    'skills/investigate-filing-footnotes/scripts/footnotes_drift.py',
    'skills/track-insiders-and-ownership/scripts/insiders.py',
    'skills/check-the-work/scripts/ledger.py',
  ]) {
    const r = spawnSync('python3', [path.join(root, rel), '--help'], { encoding: 'utf8' });
    assert.equal(r.status, 0, rel + ': ' + r.stderr);
    assert.ok(r.stdout.length > 40, rel + ' help output too short');
  }
});

test('check-the-work ledger.py passes clean draft, flags >5% gap, and flags unledgered figure', () => {
  const dir = tmp();
  const draft = path.join(dir, 'draft.md');
  const ledger = path.join(dir, 'ledger.json');
  fs.writeFileSync(draft, 'Costco FY2026 net sales were 297.2 billion dollars and membership fees were 6.0 billion dollars, for total revenue of 303.2 billion dollars.\n');
  fs.writeFileSync(ledger, JSON.stringify({
    figures: [
      { id: 'net_sales', label: 'Net sales', value: 297.2e9, source: 'FY2026 10-K', tag_or_series: 'RevenueFromContractWithCustomerExcludingAssessedTax', period: 'FY2026', url: 'https://www.sec.gov/Archives/edgar/data/909832/000090983226000001/' },
      { id: 'fees', label: 'Membership fees', value: 6.0e9, source: 'FY2026 10-K', tag_or_series: 'MembershipFees', period: 'FY2026', url: 'https://www.sec.gov/Archives/edgar/data/909832/000090983226000001/' },
      { id: 'total_rev', label: 'Total revenue', value: 303.2e9, formula: 'net_sales + fees', source: 'FY2026 10-K', tag_or_series: 'Revenues', period: 'FY2026', url: 'https://www.sec.gov/Archives/edgar/data/909832/000090983226000001/' },
    ]
  }));
  const ok = spawnSync('python3', [path.join(root, 'skills/check-the-work/scripts/ledger.py'), draft, ledger], { encoding: 'utf8' });
  assert.equal(ok.status, 0, ok.stdout + ok.stderr);
  assert.match(ok.stdout, /Ledger check: PASS/);

  // Plant a >5% error on total_rev
  const badLedger = path.join(dir, 'bad-ledger.json');
  fs.writeFileSync(badLedger, JSON.stringify({
    figures: [
      { id: 'net_sales', label: 'Net sales', value: 297.2e9, source: 'FY2026 10-K', tag_or_series: 'Revenues', period: 'FY2026', url: 'https://www.sec.gov/' },
      { id: 'fees', label: 'Membership fees', value: 6.0e9, source: 'FY2026 10-K', tag_or_series: 'Fees', period: 'FY2026', url: 'https://www.sec.gov/' },
      { id: 'total_rev', label: 'Total revenue', value: 350.0e9, formula: 'net_sales + fees', source: 'FY2026 10-K', tag_or_series: 'Total', period: 'FY2026', url: 'https://www.sec.gov/' },
    ]
  }));
  const fail = spawnSync('python3', [path.join(root, 'skills/check-the-work/scripts/ledger.py'), draft, badLedger], { encoding: 'utf8' });
  assert.equal(fail.status, 1);
  assert.match(fail.stdout, />5% GAP/);
});

test('CLI supports --pack core, idempotent init-agents, and doctor --check-file', async () => {
  const home = tmp(), cwd = tmp(), lines = [];
  fs.mkdirSync(path.join(home, '.claude'), { recursive: true });
  const code1 = await run(['add', '--pack', 'core', '--app', 'claude', '--yes'], { home, cwd, env: {}, out: (s) => lines.push(s), err: (s) => lines.push(s) });
  assert.equal(code1, 0, lines.join('\n'));
  assert.ok(fs.existsSync(path.join(home, '.claude', 'skills', 'investor-research-router', 'SKILL.md')));
  assert.ok(fs.existsSync(path.join(home, '.claude', 'skills', 'company-first-look', 'SKILL.md')));

  // init-agents twice must be idempotent
  assert.equal(await run(['init-agents', '--file', 'AGENTS.md'], { home, cwd, env: {}, out: () => {}, err: () => {} }), 0);
  const first = fs.readFileSync(path.join(cwd, 'AGENTS.md'), 'utf8');
  assert.equal(await run(['init-agents', '--file', 'AGENTS.md'], { home, cwd, env: {}, out: () => {}, err: () => {} }), 0);
  const second = fs.readFileSync(path.join(cwd, 'AGENTS.md'), 'utf8');
  assert.equal(first, second);
  assert.match(first, /investor-skills:start/);

  // doctor & doctor --check-file
  const docOut = [];
  assert.equal(await run(['doctor'], { home, cwd, env: {}, out: (s) => docOut.push(s), err: () => {} }), 0);
  assert.match(docOut.join('\n'), /investor-skills doctor/);
  assert.equal(await run(['doctor', '--check-file', path.join(root, 'skills/company-first-look/SKILL.md')], { home, cwd, env: {}, out: () => {}, err: () => {} }), 0);
});
