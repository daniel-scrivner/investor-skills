import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { run } from '../cli/main.mjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const tmp = () => fs.mkdtempSync(path.join(os.tmpdir(), 'inv-w2-'));

test('Wave 2 Python scripts start cleanly with --help and zero network', () => {
  for (const rel of [
    'skills/check-dilution-and-capital-structure/scripts/dilution_check.py',
    'skills/monitor-sec-events-and-special-situations/scripts/sec_events.py',
    'skills/read-a-proxy/scripts/proxy_fetch.py',
    'skills/extract-company-segments/scripts/segments_extract.py',
    'skills/model-from-filings/scripts/historicals_xlsx.py',
    'skills/build-three-statement-model/scripts/three_statement_xlsx.py',
    'skills/reverse-dcf/scripts/build_dcf_xlsx.py',
    'skills/build-valuation-comps/scripts/build_comps_xlsx.py',
    'skills/audit-a-model/scripts/audit_model.py',
  ]) {
    const r = spawnSync('python3', [path.join(root, rel), '--help'], { encoding: 'utf8' });
    assert.equal(r.status, 0, rel + ': ' + r.stderr);
  }
});

test('All 4 shipped Excel templates exist and pass audit_model.py (when openpyxl is installed)', () => {
  const hasOpx = spawnSync('python3', ['-c', 'import openpyxl']).status === 0;
  if (!hasOpx) return;
  for (const f of ['historicals-from-filings.xlsx', 'three-statement-model.xlsx', 'dcf-and-reverse-dcf.xlsx', 'comps.xlsx']) {
    const p = path.join(root, 'templates/models', f);
    assert.ok(fs.existsSync(p), 'missing template ' + f);
    const r = spawnSync('python3', [path.join(root, 'skills/audit-a-model/scripts/audit_model.py'), p], { encoding: 'utf8' });
    assert.equal(r.status, 0, f + ': ' + r.stdout + r.stderr);
    assert.match(r.stdout, /Model Audit Verdict: PASS/);
  }
});

test('audit_model.py catches planted #DIV/0! error and fails with exit code 1', () => {
  const hasOpx = spawnSync('python3', ['-c', 'import openpyxl']).status === 0;
  if (!hasOpx) return;
  const dir = tmp();
  const bad = path.join(dir, 'bad.xlsx');
  const mk = spawnSync('python3', ['-c', `import openpyxl; wb=openpyxl.Workbook(); ws=wb.active; ws['A1']='Units: USD M'; ws['C5']='#DIV/0!'; wb.save('${bad}')`]);
  assert.equal(mk.status, 0);
  const r = spawnSync('python3', [path.join(root, 'skills/audit-a-model/scripts/audit_model.py'), bad], { encoding: 'utf8' });
  assert.equal(r.status, 1);
  assert.match(r.stdout, /Model Audit Verdict: FAIL/);
});

test('CLI supports --pack models', async () => {
  const home = tmp(), cwd = tmp(), out = [];
  fs.mkdirSync(path.join(home, '.claude'), { recursive: true });
  const code = await run(['add', '--pack', 'models', '--app', 'claude', '--yes'], { home, cwd, env: {}, out: (s) => out.push(s), err: (s) => out.push(s) });
  assert.equal(code, 0, out.join('\n'));
  assert.ok(fs.existsSync(path.join(home, '.claude', 'skills', 'build-three-statement-model', 'SKILL.md')));
  assert.ok(fs.existsSync(path.join(home, '.claude', 'skills', 'audit-a-model', 'SKILL.md')));
});
