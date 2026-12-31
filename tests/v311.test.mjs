import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fresh, program, root } from './help.mjs';

const at = (...p) => path.join(root, ...p), text = (...p) => fs.readFileSync(at(...p), 'utf8');
const openpyxl = spawnSync('python3', ['-c', 'import openpyxl']).status === 0;
const skills = fs.readdirSync(at('skills'));
// One skill in a folder of its own, as an install of that skill alone leaves it.
const alone = (skill) => { const dir = path.join(fresh(), skill); fs.cpSync(at('skills', skill), dir, { recursive: true }); return dir; };
const row = (id, value, unit) => ({ id, label: id, value, unit, source: 'Release', tag_or_series: 'Revenues', period: 'FY2026', url: 'https://www.sec.gov/' });

test('figures.py: a figure that stands only in the ledger or in a model manifest is not found in the sources', () => {
  const dir = fresh(), put = (f, t) => fs.writeFileSync(path.join(dir, f), t);
  put('source.txt', 'Revenue was $120.0 billion.\n'); put('draft.md', 'Revenue was $120.0 billion and later $987.6 billion.\n');
  const run = (...from) => program('python3', [at('skills/check-the-work/scripts/figures.py'), 'draft.md', ...from], dir);
  const ledger = JSON.stringify({ figures: [row('made_up', 987.6, 'billion')] });
  for (const [name, body] of [['ledger.json', ledger], ['ledger.json', '[987600000000'], ['other-name.json', ledger], ['three-statement-model.manifest.json', '{"fy5e_revenue_m": 987600}']]) {
    put(name, body);
    for (const from of [['.'], ['source.txt', name]]) {
      const r = run(...from); assert.equal(r.code, 0, r.err);
      assert.match(r.out, /1 have a match in the sources, 1 do not/, name); assert.match(r.out.split('NOT FOUND.')[1].split('\n\n')[0], /987\.6 billion/, name);
      assert.match(r.out, new RegExp(`NOT A SOURCE[^\n]*${name}`)); assert.match(r.out, /Sources read: 1\./);
    }
    fs.rmSync(path.join(dir, name));
  }
  put('facts.json', '{"revenue": 987600000000}'); assert.match(run('.').out, /2 have a match in the sources, 0 do not/);   // other JSON is still a source
});

test('ledger.py: a figure passes only in the unit that the ledger gives', () => {
  const dir = fresh(), check = (draft, ...rows) => {
    fs.writeFileSync(path.join(dir, 'draft.md'), draft + '\n'); fs.writeFileSync(path.join(dir, 'ledger.json'), JSON.stringify({ figures: rows }));
    return program('python3', [at('skills/check-the-work/scripts/ledger.py'), 'draft.md', 'ledger.json'], dir).code;
  };
  for (const [draft, value, unit] of [
    ['Revenue was $987.6 billion.', 987.6, 'million'], ['Revenue was $987.6 million.', 987.6, 'USD billions'], ['Revenue was $987.6.', 987.6, 'million'], ['Margin was 10.1%.', 10.1, 'USD billion'],
    ['Margin was $10.1.', 10.1, '%'], ['Margin was 10%.', 0.14, 'ratio'], ['Revenue was $1010.0.', 10.1, 'USD'], ['Revenue was $987.6 billion.', 987.6, undefined],
    ['| Revenue | $987.6 billion |', 987.6, 'million'],
  ]) assert.equal(check(draft, row('x', value, unit)), 1, `${draft} against ${value} ${unit}`);
  for (const [draft, value, unit] of [
    ['Revenue was $987.6 million.', 987.6, 'million'], ['Revenue was $0.99 billion.', 987.6, '$M'], ['Revenue was $987.6 billion.', 987600, 'USD millions'], ['Revenue was $987.6 billion.', 987.6e9, 'USD'],
    ['Revenue was $987.6 billion.', 987.6, 'USDbn'], ['Growth was 10.1%.', 10.1, '%'], ['Growth was 10.1 percent.', 10.1, 'percent'], ['Growth was 10.1%.', 0.101, undefined], ['EPS was $4.64.', 4.64, 'USD per share'],
    ['| Revenue ($M) | 297,200 |', 297200, 'million'],
  ]) assert.equal(check(draft, row('x', value, unit)), 0, `${draft} against ${value} ${unit}`);
  const words = text('skills/check-the-work/SKILL.md') + text('skills/check-the-work/scripts/ledger.py');
  assert.doesNotMatch(words, /independent/i); assert.match(words, /It does not open the filings/);
});

test('model-from-filings: no company data, no workbook, unless the sample is asked for', () => {
  const dir = fresh(), py = at('skills/model-from-filings/scripts/historicals_xlsx.py'), r = program('python3', [py, '--out', 'x.xlsx'], dir);
  assert.notEqual(r.code, 0); assert.match(r.err, /--fixture/); assert.ok(!fs.existsSync(path.join(dir, 'x.xlsx')));
  const md = text('skills/model-from-filings/SKILL.md');
  assert.doesNotMatch(md, /python3 scripts\/historicals_xlsx\.py --out/); assert.doesNotMatch(md, /`company-first-look` \(with `--json`\)/);
  if (!openpyxl) return;
  const shape = JSON.parse(md.match(/```json\n([\s\S]*?)```/)[1]); fs.writeFileSync(path.join(dir, 'facts.json'), JSON.stringify(shape));   // the shape shown in SKILL.md works
  const real = program('python3', [py, '--fixture', 'facts.json', '--out', 'real.xlsx'], dir); assert.equal(real.code, 0, real.err);
  assert.doesNotMatch(cells(path.join(dir, 'real.xlsx')), /Invented sample data/);
});

// Every string in a workbook, one line for each: sheet, cell, text.
const cells = (f) => { const r = spawnSync('python3', ['-c', 'import openpyxl,sys\nfor w in openpyxl.load_workbook(sys.argv[1]):\n for row in w.iter_rows():\n  for c in row:\n   if isinstance(c.value,str): print(w.title,c.coordinate,c.value,sep="|")', f], { encoding: 'utf8' }); assert.equal(r.status, 0, r.stderr); return r.stdout; };
const samples = [
  ['model-from-filings/scripts/historicals_xlsx.py', 'historicals-from-filings', '--sample'], ['build-scenarios-and-sensitivities/scripts/scenarios_xlsx.py', 'scenarios-and-sensitivities'],
  ['build-five-year-forecast/scripts/five_year_xlsx.py', 'five-year-forecast'], ['build-returns-model/scripts/returns_xlsx.py', 'returns-model'], ['build-earnings-model/scripts/earnings_xlsx.py', 'earnings-model'],
  ['build-valuation-comps/scripts/build_comps_xlsx.py', 'comps'], ['extract-company-segments/scripts/sotp_xlsx.py', 'sotp'], ['build-portfolio-tracker/scripts/portfolio_tracker_xlsx.py', 'portfolio-tracker'],
  ['build-portfolio-tracker/scripts/portfolio_tracker_xlsx.py', 'portfolio-tracker-gsheets', '--gsheets'],
];
test('sample workbooks and the shipped templates say on every tab that the figures are invented, and name no filing', { skip: !openpyxl }, () => {
  const dir = fresh();
  for (const [script, name, ...flags] of samples) {
    const r = program('python3', [at('skills', script), ...flags, '--out', `${name}.xlsx`], dir); assert.equal(r.code, 0, r.err);
    const made = cells(path.join(dir, `${name}.xlsx`));
    for (const [what, all] of [[`${name} as made`, made], [`${name} as shipped`, cells(at('templates/models', `${name}.xlsx`))]]) {
      for (const tab of new Set(all.trim().split('\n').map((l) => l.split('|')[0]))) assert.match(all, new RegExp(`^${tab}\\|A2\\|Invented sample data`, 'm'), `${what}: ${tab}`);
      const from = all.split('\n').filter((l) => /^Sources\|D(?!4\|)\d+\|/.test(l)); assert.ok(from.length, what);
      for (const l of from) assert.match(l, /\|Invented sample data$/, what);
      assert.doesNotMatch(all, /sec\.gov|SEC (Form )?(10-|EDGAR)|extracted from primary|traced to its filing|User local CSV|\|COST — /, what);
    }
    const md = text('skills', script.split('/')[0], 'SKILL.md'); assert.match(md.split('## Shared Rules')[0], /invented sample figures/i, script);
  }
});
test('model-to-memo: a memo from a sample workbook does not call its rows cited filing data', { skip: !openpyxl }, () => {
  const run = (name) => program('python3', [at('skills/model-to-memo/scripts/model_to_memo.py'), at('templates/models', name)], fresh());
  for (const name of ['comps.xlsx', 'five-year-sector-model.xlsx']) { const r = run(name); assert.equal(r.code, 0, r.err); assert.match(r.out, /invented sample data/i, name); assert.doesNotMatch(r.out, /cited primary-filing/, name); }
  assert.match(run('three-statement-model.xlsx').out, /cited primary-filing input rows/);
});

test('every skill runs from its own folder alone', () => {
  for (const skill of skills) {
    const dir = alone(skill), md = fs.readFileSync(path.join(dir, 'SKILL.md'), 'utf8');
    assert.doesNotMatch(md, /(?:python3|node) \.\.\//, `${skill}: SKILL.md runs a file of another skill`);
    assert.doesNotMatch(md, /`templates\//, `${skill}: SKILL.md points at a file that is not in the skill`);
    for (const [, f] of md.matchAll(/(?:python3|node) (scripts\/\S+)/g)) assert.ok(fs.existsSync(path.join(dir, f)), `${skill}: ${f}`);
    for (const f of fs.existsSync(path.join(dir, 'scripts')) ? fs.readdirSync(path.join(dir, 'scripts')).filter((x) => x.endsWith('.py')) : []) {
      const r = program('python3', [path.join(dir, 'scripts', f), '--help'], path.dirname(dir)); assert.equal(r.code, 0, `${skill}/${f}: ${r.err}`);
    }
  }
});

// Company facts in the SEC's shape, made up, for five years.
const facts = (dir) => {
  const flow = { Revenues: 1000, CostOfRevenue: 600, OperatingIncomeLoss: 200, InterestExpense: 5, IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest: 195, IncomeTaxExpenseBenefit: 45, NetIncomeLoss: 150, DepreciationDepletionAndAmortization: 40, NetCashProvidedByUsedInOperatingActivities: 210, PaymentsToAcquirePropertyPlantAndEquipment: 60, PaymentsOfDividends: 20, WeightedAverageNumberOfDilutedSharesOutstanding: 100 };
  const stock = { CashAndCashEquivalentsAtCarryingValue: 300, AccountsReceivableNetCurrent: 80, InventoryNet: 90, PropertyPlantAndEquipmentNet: 500, Assets: 1200, AccountsPayableCurrent: 70, LiabilitiesCurrent: 250, LongTermDebtNoncurrent: 200, LongTermDebtCurrent: 10, Liabilities: 550, StockholdersEquity: 650 };
  const years = [2022, 2023, 2024, 2025, 2026], fact = (v, flows, unit) => ({ units: { [unit]: years.map((y, i) => ({ ...(flows && { start: `${y}-01-01` }), end: `${y}-12-31`, val: Math.round(v * 1e6 * 1.05 ** i), form: '10-K', filed: `${y + 1}-02-15`, accn: `0000000001-${y - 1999}-000001`, fy: y, fp: 'FY' })) } });
  const gaap = Object.fromEntries([...Object.entries(flow).map(([k, v]) => [k, fact(v, true, k.startsWith('Weighted') ? 'shares' : 'USD')]), ...Object.entries(stock).map(([k, v]) => [k, fact(v, false, 'USD')])]);
  fs.writeFileSync(path.join(dir, 'TEST_companyfacts.json'), JSON.stringify({ facts: { 'us-gaap': gaap } })); fs.writeFileSync(path.join(dir, 'TEST_submissions.json'), JSON.stringify({ cik: 1, name: 'Test Co' }));
};
const live = [['reverse-dcf', 'build_dcf_xlsx.py', '--price', '50'], ['build-three-statement-model', 'three_statement_xlsx.py']];
test('reverse-dcf and build-three-statement-model, each alone, build a workbook from saved filing data', { skip: !openpyxl }, () => {
  for (const [skill, script, ...more] of live) {
    const dir = alone(skill), home = path.dirname(dir); facts(home);
    const r = program('python3', [path.join(dir, 'scripts', script), 'TEST', ...more, '--cache-dir', home, '-o', 'out.xlsx'], home);
    assert.equal(r.code, 0, r.err); assert.ok(!r.network); assert.ok(fs.existsSync(path.join(home, 'out.xlsx'))); assert.ok(fs.existsSync(path.join(home, 'out.manifest.json')));
  }
});
test('with no contact from the reader nothing is sent to the SEC, and no program holds a contact of its own', { skip: !openpyxl }, () => {
  for (const [skill, script, ...more] of live) for (const who of [[], ['--user-agent', 'nobody']]) {
    const r = program('python3', [at('skills', skill, 'scripts', script), 'TEST', ...more, ...who, '-o', 'out.xlsx'], fresh()); assert.notEqual(r.code, 0); assert.ok(!r.network, skill); assert.match(r.err, /SEC_USER_AGENT/, skill);
  }
  for (const skill of skills) for (const f of fs.existsSync(at('skills', skill, 'scripts')) ? fs.readdirSync(at('skills', skill, 'scripts')).filter((x) => x.endsWith('.py')) : [])
    assert.doesNotMatch(text('skills', skill, 'scripts', f).replaceAll('you@example.com', ''), /@example\.(com|org|net)/, `${skill}/${f}`);
});

test('check-the-work: SKILL.md keeps the warnings of version 1.2.1', () => {
  const md = text('skills/check-the-work/SKILL.md');
  for (const line of ['A piece with no sources is not wrong. It is unchecked.', '*Found* means go and look: it does not mean right.', 'Do not rewrite the draft unless asked.', 'Say if you are checking your own work: someone else should.', 'Anything you add is a claim too.',
    "If one basis does not give the draft's figure, try the others a writer might have used before you call it wrong.", 'For "like for like", check the number of weeks and what was bought or sold.']) assert.ok(md.includes(line), line);
});

test('a skill that reaches a data service other than the SEC names it in SKILL.md and in docs/privacy.md', () => {
  const hosts = { 'factor-exposure-and-return-decomposition': ['factor_decomp.py', 'query1.finance.yahoo.com', 'mba.tuck.dartmouth.edu'], 'us-macro-regime-brief': ['macro_regime.py', 'api.bls.gov', 'markets.newyorkfed.org', 'home.treasury.gov', 'api.worldbank.org'] };
  const privacy = text('docs/privacy.md').split('\n');
  for (const [skill, [script, ...names]] of Object.entries(hosts)) {
    assert.deepEqual([...new Set([...text('skills', skill, 'scripts', script).matchAll(/https:\/\/([\w.-]+)/g)].map((m) => m[1]))].sort(), names.sort(), skill);
    for (const h of names) { assert.ok(text('skills', skill, 'SKILL.md').includes(h), `${skill}: ${h}`); assert.ok(privacy.find((l) => l.startsWith(`| \`${skill}\``)).includes(h), `privacy: ${h}`); }
    assert.doesNotMatch(text('skills', skill, 'SKILL.md'), /fred\.stlouisfed\.org/);
  }
});
