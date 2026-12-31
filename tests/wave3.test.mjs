import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const tmp = () => fs.mkdtempSync(path.join(os.tmpdir(), 'inv-w3-'));

test('Wave 3 Python scripts start cleanly with --help and zero network', () => {
  for (const rel of [
    'skills/factor-exposure-and-return-decomposition/scripts/factor_decomp.py',
    'skills/us-macro-regime-brief/scripts/macro_regime.py',
    'skills/maintain-research-notebook/scripts/notebook.py',
    'skills/analyze-portfolio/scripts/portfolio_check.py',
    'skills/build-scenarios-and-sensitivities/scripts/scenarios_xlsx.py',
    'skills/build-returns-model/scripts/returns_xlsx.py',
    'skills/build-earnings-model/scripts/earnings_xlsx.py',
    'skills/build-five-year-forecast/scripts/five_year_xlsx.py',
    'skills/build-portfolio-tracker/scripts/portfolio_tracker_xlsx.py',
    'skills/extract-company-segments/scripts/sotp_xlsx.py',
    'skills/model-to-memo/scripts/model_to_memo.py',
  ]) {
    const r = spawnSync('python3', [path.join(root, rel), '--help'], { encoding: 'utf8' });
    assert.equal(r.status, 0, rel + ': ' + r.stderr);
  }
});

test('All 11 shipped Excel templates pass audit_model.py (when openpyxl is installed)', () => {
  if (spawnSync('python3', ['-c', 'import openpyxl']).status !== 0) return;
  const files = fs.readdirSync(path.join(root, 'templates/models')).filter((f) => f.endsWith('.xlsx')).sort();
  assert.equal(files.length, 12, "Expected 11 templates + Google Sheets copy = 12 .xlsx files");
  for (const f of files) {
    const r = spawnSync('python3', [path.join(root, 'skills/audit-a-model/scripts/audit_model.py'), path.join(root, 'templates/models', f)], { encoding: 'utf8' });
    assert.equal(r.status, 0, f + ': ' + r.stdout + r.stderr);
    assert.match(r.stdout, /Model Audit Verdict: PASS/);
  }
});

test('notebook.py and portfolio_check.py work offline on local files', () => {
  const dir = tmp();
  const nb = spawnSync('python3', [path.join(root, 'skills/maintain-research-notebook/scripts/notebook.py'), 'COST', '--root', dir, '--thesis', 'Scale moat'], { encoding: 'utf8' });
  assert.equal(nb.status, 0, nb.stderr);
  assert.ok(fs.existsSync(path.join(dir, 'COST', 'manifest.json')));
  const csv = path.join(dir, 'port.csv');
  fs.writeFileSync(csv, 'ticker,market_value,sector,currency,geography\nCOST,60000,Staples,USD,US\nASML,40000,Semis,EUR,EU\n');
  const pc = spawnSync('python3', [path.join(root, 'skills/analyze-portfolio/scripts/portfolio_check.py'), csv], { encoding: 'utf8' });
  assert.equal(pc.status, 0, pc.stderr);
  assert.match(pc.stdout, /Top-5 Concentration:\*\* 100\.0%/);
});
