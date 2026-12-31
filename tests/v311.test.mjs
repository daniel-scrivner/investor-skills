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

test('figures.py: a ledger is left out whatever its type, by its name or by its tag_or_series column', () => {
  const dir = fresh(), put = (f, t) => fs.writeFileSync(path.join(dir, f), t); put('draft.md', 'Revenue was $987.6 billion.\n'); put('source.txt', 'Revenue was $120.0 billion.\n');
  const run = () => program('python3', [at('skills/check-the-work/scripts/figures.py'), 'draft.md', '.'], dir);
  for (const [f, t] of [['LedgerV2.json', '[987600000000]'], ['ledger.csv', 'id,value\nx,987600000000\n'], ['figure_ledger.md', '| x | $987.6 billion |\n'], ['Q3 Ledger.txt', '$987.6 billion\n'], ['ledger-v2.json', '[{"value": 987600000000}]'], ['FigureLedger.json', '[987600000000]'],
    ['rows.csv', 'id,value,tag_or_series\nx,987600000000,Revenues\n'], ['rows.md', '| value | tag_or_series |\n|---|---|\n| $987.6 billion | Revenues |\n'], ['rows.txt', 'tag_or_series: Revenues, $987.6 billion\n']]) {
    put(f, t); const r = run(); assert.equal(r.code, 0, r.err); assert.match(r.out, /0 have a match in the sources, 1 do not/, f); assert.ok(r.out.split('\n').some((l) => l.startsWith('NOT A SOURCE') && l.includes(f)), f); fs.rmSync(path.join(dir, f));
  }
  put('pledgers.txt', 'Revenue was $987.6 billion.\n'); assert.match(run().out, /1 have a match in the sources, 0 do not/);   // "ledger" has to be a word
});

// A draft and the rows of a ledger, through ledger.py.
const against = (draft, ...rows) => {
  const dir = fresh(); fs.writeFileSync(path.join(dir, 'draft.md'), draft + '\n'); fs.writeFileSync(path.join(dir, 'ledger.json'), JSON.stringify({ figures: rows }));
  return program('python3', [at('skills/check-the-work/scripts/ledger.py'), 'draft.md', 'ledger.json'], dir);
};
test('ledger.py: a table figure takes its scale from the row label or the column heading', () => {
  const table = (head, cells) => `| ${head.join(' | ')} |\n|${head.map(() => '---|').join('')}\n| ${cells.join(' | ')} |`;
  for (const [draft, value, unit, why] of [
    ['| Revenue ($ billions) | 987.6 |', 987.6, 'million'], ['| Revenue | $987.6 |', 987.6, 'million', /no unit/], ['| Revenue | 987.6 |', 987.6, 'USD millions', /no unit/],
    [table(['Metric', 'FY2026 ($B)'], ['Revenue', '987.6']), 987.6, 'million'], [table(['Metric ($M)', 'FY2026'], ['Margin (%)', '987.6']), 987.6, 'million'], [table(['Metric', 'Result'], ['Margin', '10.1']), 10.1, '%', /no unit/],
    [table(['Metric', 'YoY %'], ['Revenue ($M)', '10.1']), 10.1, 'million'],
  ]) { const r = against(draft, row('x', value, unit)); assert.equal(r.code, 1, `${draft} against ${value} ${unit}`); if (why) assert.match(r.out, why); }
  for (const [draft, value, unit] of [
    ['| Revenue ($ billions) | 987.6 |', 987.6, 'USD bn'], ['| Revenue, in millions | 297,200 |', 297200, 'million'], [table(['Metric', 'Result ($M)'], ['Revenue', '$297,200']), 297.2, 'USD billion'], [table(['Metric ($M unless noted)', 'Result'], ['Revenue', '297,200.0']), 297200, 'million'],
    [table(['Metric ($M)', 'Result'], ['Diluted EPS ($)', '4.64']), 4.64, 'USD per share'], [table(['Metric', 'YoY %'], ['Revenue ($M)', '10.1']), 10.1, '%'], [table(['Metric', 'Result'], ['Margin (%)', '10.1']), 0.101, 'ratio'],
    [table(['Metric', 'Result'], ['Revenue', '$987.6 million']), 987.6, 'million'], ['Metric | Result ($M)\n---|---\nRevenue | 297,200', 297200, 'million'], ['| Diluted EPS | $4.64 |', 4.64, 'USD per share'], ['| Diluted shares (M) | 444.8 |', 444.8, 'million shares'], [table(['Growth %', 'Revenue ($M)'], ['FY2026', '987.6']), 987.6, 'million'],
  ]) { const r = against(draft, row('x', value, unit)); assert.equal(r.code, 0, `${draft} against ${value} ${unit}: ${r.out}`); }
});
test('ledger.py: the short forms of a scale are read, an unknown unit is named, and a rate is not money', () => {
  for (const [draft, value, unit] of [
    ['$987.6 million', 987.6, 'USD mm'], ['$987.6 million', 987.6, '$MM'], ['987.6 million', 987.6, 'CHFm'], ['$987.6MM', 987.6, 'USD millions'], ['$987.6bln', 987.6, 'USD bn'], ['a $987.6-billion year', 987.6, 'USD billion'], ['$987.6 mil', 987.6, 'USD mil'],
    ['CHF987.6 million', 987.6, 'CHF millions'], ['€987.6 million', 987.6, 'EURm'], ['$987.6 million', 987600, "USD '000"], ['444.8 million shares', 444.8, 'million shares'], ['50 basis points', 50, 'bps'], ['914 stores', 914, 'count'], ['$61.20', 61.2, 'USD/b'], ['12.5%', 12.5, '% of revenue'], ['12.5%', 12.5, '% YoY'],
  ]) { const r = against(draft + '.', row('x', value, unit)); assert.equal(r.code, 0, `${draft} against ${value} ${unit}: ${r.out}`); }
  for (const [draft, value, unit] of [
    ['$987.6', 987.6, 'USD mm'], ['$987.6bln', 987.6, 'USD'], ['a $987.6-billion year', 987.6, 'USD'], ['$987.6MM', 987.6, 'USD'], ['$987.6 mil', 987.6, 'USD'], ['CHF987.6 million', 987.6, 'CHF'], ['25%', 0.25, 'USD per share'], ['25%', 0.25, 'x'], ['€987.6 million', 987.6, 'USD millions'], ['$2,000', 987.6, 'USD'], ['USD$987.6', 5, 'USD'],
  ]) assert.equal(against(draft + '.', row('x', value, unit)).code, 1, `${draft} against ${value} ${unit}`);
  for (const unit of ['USD zillions', 'USD crore']) { const r = against('$987.6.', row('x', 987.6, unit)); assert.equal(r.code, 1); assert.match(r.out, new RegExp(`unit '${unit}' is not known`)); }
  assert.match(against('$987.6zn.', row('x', 987.6, 'USD')).out, /'zn' is not a known unit/);
});

test('model-from-filings: a workbook from your own figures claims no tag, date or filing that you did not give', { skip: !openpyxl }, () => {
  const dir = fresh(), shape = JSON.parse(text('skills/model-from-filings/SKILL.md').match(/```json\n([\s\S]*?)```/)[1]);
  const make = (data) => { fs.writeFileSync(path.join(dir, 'f.json'), JSON.stringify(data)); const r = program('python3', [at('skills/model-from-filings/scripts/historicals_xlsx.py'), '--fixture', 'f.json', '--out', 'o.xlsx'], dir); assert.equal(r.code, 0, r.err); return cells(path.join(dir, 'o.xlsx')); };
  const { tags, source, date, ...bare } = shape, out = make(bare), n = Object.keys(shape.rows).length;
  assert.equal(out.match(/^Sources\|D\d+\|no tag given$/gm)?.length, n); assert.equal(out.match(/^Historicals\|B\d+\|no tag given$/gm)?.length, n); assert.equal(out.match(/^Sources\|F\d+\|no source given$/gm)?.length, n);
  assert.doesNotMatch(out, /^Sources\|E(?!4\|)/m); assert.doesNotMatch(out, /XBRL tag provenance|primary SEC filings|traced to its filing|\|XBRL$|Reported Input/m);
  const full = make({ ...shape, date: '2026-10-07' }); assert.match(full, /^Sources\|E5\|2026-10-07$/m); assert.match(full, /^Sources\|D5\|us-gaap:Revenues$/m);
  const memo = () => program('python3', [at('skills/model-to-memo/scripts/model_to_memo.py'), 'o.xlsx'], dir).out; make(bare); assert.doesNotMatch(memo(), /cited primary-filing/);
});

test('us-macro-regime-brief is described everywhere by what its program fetches', () => {
  const never = /\bFRED\b|stlouisfed|\bPCE\b|\bOAS\b|high.yield|credit spread|jobless|\bTIPS\b|industrial production|real (yield|rate)s?\b|DGS10|T10Y2Y/i, name = 'us-macro-regime-brief';
  const said = [text('skills', name, 'agents/openai.yaml'), JSON.stringify(JSON.parse(text('skills.json')).skills.find((s) => s.name === name)), JSON.stringify(JSON.parse(text('skills.sh.json')).skills.find((s) => s.name === name)), text('llms.txt').split('\n').find((l) => l.includes(name)),
    text('skills/investor-research-router/SKILL.md').match(/`us-macro-regime-brief` \([^)]*\)/)[0], JSON.stringify(JSON.parse(text('evals/routing.json')).filter?.((c) => c.expected === name) ?? ''), text('scripts/eval-routing.mjs').split('\n').find((l) => l.includes(name))];
  const md = text('skills', name, 'SKILL.md'), [body, gap] = [md.replace(/^\*\*Not fetched:\*\*.*$/m, ''), md.match(/^\*\*Not fetched:\*\*.*$/m)]; assert.ok(gap); said.push(body);
  for (const s of said) assert.doesNotMatch(s, never);
  const py = text('skills', name, 'scripts/macro_regime.py'), ids = [...py.matchAll(/add_bls\("([^"]+)"|"id": "([^"]+)"/g)].map((m) => m[1] || m[2]); assert.equal(ids.length, 10); for (const id of ids) assert.ok(body.includes('`' + id + '`'), id);
});

test('reverse-dcf and build-three-statement-model: an assumption that stands in for missing data says so', { skip: !openpyxl }, () => {
  const spoil = (home, change) => { facts(home); const f = path.join(home, 'TEST_companyfacts.json'), j = JSON.parse(fs.readFileSync(f, 'utf8')); change(j.facts['us-gaap']); fs.writeFileSync(f, JSON.stringify(j)); };
  const make = ([skill, script, ...more], change) => { const home = fresh(); spoil(home, change); const r = program('python3', [at('skills', skill, 'scripts', script), 'TEST', ...more, '--cache-dir', home, '-o', 'o.xlsx'], home); assert.equal(r.code, 0, r.err); return cells(path.join(home, 'o.xlsx')).split('\n').filter((l) => /^(Drivers|ReverseDCF)\|/.test(l)).join('\n'); };
  const lossy = (g) => { g.NetCashProvidedByUsedInOperatingActivities.units.USD[0].val = 1; };
  assert.match(make(live[0], () => {}), /historical XBRL FCF CAGR/); const dcf = make(live[0], lossy); assert.match(dcf, /Drivers\|F7\|Default assumption/); assert.doesNotMatch(dcf, /Anchored|Reported XBRL FCF CAGR/);
  const full = make(live[1], () => {}); assert.doesNotMatch(full, /Default assumption/);
  const thin = make(live[1], (g) => { for (const k of ['CostOfRevenue', 'DepreciationDepletionAndAmortization', 'PaymentsToAcquirePropertyPlantAndEquipment', 'IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest', 'LongTermDebtNoncurrent', 'LongTermDebtCurrent', 'NetIncomeLoss']) delete g[k]; });
  assert.ok(thin.match(/Default assumption/g)?.length >= 6, thin);
});

test('ledger.py: true rows of a statement under a heading with a scale all pass, and a slip or a wrong digit does not', () => {
  const rows = [   // row label, cell, value and unit in the ledger
    ['Revenue', '$12,500.0', 12.5, 'USD billions'], ['Cost of revenue', '7,400.0', 7400, 'USD millions'], ['SG&A', '2,150.0', 2150, 'USD m'], ['Net income', '$1,480.0', 1480, 'USD mm'], ['Net margin', '11.8%', 11.8, '%'],
    ['Cash and equivalents', '3,120.0', 3120, 'USD millions'], ['Deposits from customers', '260.0', 260, 'USD millions'], ['PP&E, net', '500.0', 500, 'USD millions'], ['PP&E ($M)', '510.0', 510, 'USD millions'], ['5.2% notes due 2031', '750.0', 750, 'USD millions'], ['Total assets', '$9,875.0', 9875, 'USD millions'],
    ['Diluted EPS', '$4.64', 4.64, 'USD per share'], ['Earnings per common share, basic', '4.71', 4.71, 'USD per share'], ['Dividends per ADS', '$1.16', 1.16, 'USD per share'], ['Distribution per unit', '$0.55', 0.55, 'USD per unit'], ['Weighted average shares, diluted', '318.9', 318.9, 'million shares'], ['Shares used in per share figures', '319.4', 319.4, 'million shares'],
    ['P/E', '25.0x', 25, 'x'], ['Employees', '341,000', 341000, 'count'], ['Number of warehouses', '914', 914, 'count'], ['Customers (M)', '81.4', 81.4, 'million customers'],
  ];
  const ledger = [...rows.map(([label, , value, unit]) => row(label, value, unit)), row('note rate', 5.2, '%')];
  const heads = [['Metric', 'FY26 ($M)'], ['($ in millions, except per share)', 'FY26'], ['Metric (USD m)', 'FY26'], ['Metric', 'FY26, USD m'], ['Metric (in millions, except % and per share data)', 'FY26']];
  const draft = (head, change = {}) => `| ${head.join(' | ')} |\n|---|---:|\n` + rows.map(([label, cell]) => `| ${label} | ${change[label] || cell} |`).join('\n');
  for (const head of heads) {
    const good = against(draft(head), ...ledger); assert.equal(good.code, 0, `${head}: ${good.out}`);
    const bad = against(draft(head, { 'Net income': '$1,480.0 billion', 'Total assets': '$9,275.0' }), ...ledger); assert.equal(bad.code, 1); assert.match(bad.out, /1,480\.0 billion/); assert.match(bad.out, /9,275\.0/); assert.match(bad.out, /2 unledgered/, bad.out);
  }
  for (const [head, unit] of [['USD b', 'USD billions'], ['EUR k', 'EUR thousands'], ['$ m', 'USD millions'], ['CHFm', 'CHF millions']]) {
    const table = `| Metric | FY26 (${head}) |\n|---|---|\n| Revenue | 987.6 |`; assert.equal(against(table, row('x', 987.6, unit)).code, 0, head); assert.equal(against(table, row('x', 987.6, unit.slice(0, 3))).code, 1, head);
  }
  for (const text of ['$987.6 crore', '$987.6 (billion)']) assert.equal(against(`Revenue was ${text}.`, row('x', 987.6, 'USD')).code, 1, text);
});

test('ledger.py: a loss in brackets passes, a wrong one does not, and a minus before the currency sign counts', () => {
  const rows = [[-45.3, 'USD million'], [-12.5, '%'], [30, 'USD million']].map(([value, unit], i) => ({ id: `r${i}`, label: 'x', value, unit, source: 's', tag_or_series: 't', period: 'FY26', url: 'https://example.com' }));
  const home = fresh(); fs.writeFileSync(path.join(home, 'l.json'), JSON.stringify(rows));
  const code = (draft) => { fs.writeFileSync(path.join(home, 'd.md'), draft); return program('python3', [at('skills', 'check-the-work', 'scripts', 'ledger.py'), 'd.md', 'l.json'], home).code; };
  const cell = (label, x) => `| Metric | FY26 ($M) |\n|---|---|\n| ${label} | ${x} |`;
  for (const [label, x] of [['Net loss', '(45.3)'], ['Net loss', '($45.3)'], ['Net loss', '$(45.3)'], ['Growth', '(12.5%)'], ['Growth', '(12.5)%'], ['Tax paid', '(30.0)']]) assert.equal(code(cell(label, x)), 0, x);
  for (const x of ['(54.3)', '45.3', '(45.3%)']) assert.equal(code(cell('Net income', x)), 1, x);
  assert.equal(code('The loss was -$45.3 million.'), 0); assert.equal(code('It was -$30.0 million.'), 1);
});
