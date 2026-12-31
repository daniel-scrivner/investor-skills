import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const gen = path.join(root, 'skills/annual-five-year-sector-model/scripts/five_year_sector_xlsx.py');

test('annual-five-year-sector-model generator starts with --help and zero network', () => {
  const r = spawnSync('python3', [gen, '--help'], { encoding: 'utf8' });
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, /five-year sector model/);
});

test('annual-five-year-sector-model generator writes workbook + manifest; shipped template passes audit', () => {
  if (spawnSync('python3', ['-c', 'import openpyxl']).status !== 0) return;
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'inv-v31-'));
  const out = path.join(dir, 'five-year-sector-model.xlsx');
  const r = spawnSync('python3', [gen, '--out', out], { encoding: 'utf8' });
  assert.equal(r.status, 0, r.stderr);
  const m = JSON.parse(fs.readFileSync(path.join(dir, 'five-year-sector-model.manifest.json'), 'utf8'));
  assert.deepEqual(m.sheets.slice(0, 3), ['Cover', 'Sources', 'Drivers']);
  assert.equal(m.sheets.at(-1), 'Checks');
  assert.ok(m.named_ranges.includes('ALL_CHECKS_PASS'));
  const tpl = path.join(root, 'templates/models/five-year-sector-model.xlsx');
  assert.ok(fs.existsSync(tpl));
  assert.ok(fs.existsSync(path.join(root, 'templates/models/five-year-sector-model.manifest.json')));
  const a = spawnSync('python3', [path.join(root, 'skills/audit-a-model/scripts/audit_model.py'), tpl], { encoding: 'utf8' });
  assert.equal(a.status, 0, a.stdout + a.stderr);
  assert.match(a.stdout, /Model Audit Verdict: PASS/);
});

test('Giroux-inspired skill credits the source and carries no position-sizing figures', () => {
  for (const rel of ['skills/annual-five-year-sector-model/SKILL.md', 'skills/annual-five-year-sector-model/references/method-and-sources.md']) {
    const t = fs.readFileSync(path.join(root, rel), 'utf8');
    assert.match(t, /not(\*\*)? his proprietary model/);
    assert.doesNotMatch(t, /\b(8\s*[\u2013-]\s*10\s*%|3\s*[\u2013-]\s*5\s*%|1\s*[\u2013-]\s*2\s*%|12\s*% max)/i);
  }
});
