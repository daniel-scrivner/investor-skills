// Deterministic routing evaluator for investor-skills. Pure Node.js stdlib, zero network.
// Scores each prompt in evals/routing.json against skills/*/SKILL.md descriptions + trigger signals.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const list = JSON.parse(fs.readFileSync(path.join(root, 'skills.json'), 'utf8'));
const cases = JSON.parse(fs.readFileSync(path.join(root, 'evals', 'routing.json'), 'utf8'));

const STOP = new Set(['the','and','for','with','from','that','this','what','when','how','are','you','your','any','into','not','use','can','did','does','who','about','give','show','check','run','make','our','his','her','its','they','them','their','have','has','was','were','will','would','should','could','before','after','over','under','more','most','some','only','also','than','then','just','tell','find','list','look','read','pull','build']);
const tok = (s) => (s.toLowerCase().match(/[a-z0-9][a-z0-9/-]*/g) || []).filter((w) => w.length > 1 && !STOP.has(w));

// Build skill profiles from SKILL.md frontmatter description + name + high-signal trigger phrases
const SIGNALS = {
  'investor-research-router': ['workflow', 'sequence', 'route', 'which skills', 'order', 'from scratch', 'end-to-end'],
  'company-first-look': ['first look', 'primer', '5-year', '5 years', 'business model', 'unit economics', 'moat', 'pre-mortem', 'overview'],
  'investigate-filing-footnotes': ['footnote', 'footnotes', 'item 1a', 'risk factor', 'risk factors', 'diff', 'leases', 'covenants', 'useful lives', 'contingencies', 'revenue recognition policy'],
  'track-insiders-and-ownership': ['form 4', 'insider', 'insiders', '10b5-1', '13d', '13g', 'activist', 'cluster', 'open-market', 'withholdings'],
  'read-a-13f': ['13f', 'superinvestor', 'berkshire', 'duquesne', 'ackman', 'burry', 'put options', 'stock splits', 'share count', 'xml tables'],
  'financial-ratios': ['ratio', 'ratios', 'formula', 'xbrl tag', 'roic', 'invested capital', 'enterprise value', 'fcf yield', 'ffo', 'cash conversion cycle', 'reits', 'banks', 'saas'],
  'valuation-methods': ['fcff dcf', 'fcfe dcf', 'wacc', 'owner earnings', 'nav', 'sum-of-the-parts', 'intrinsic value', 'exit multiples', 'price-blind'],
  'read-a-quarter': ['10-q', '6-k', 'quarterly', 'earnings release', 'qoq', 'guidance', 'add-back', 'press release'],
  'read-a-proxy': ['def 14a', 'proxy', 'ceo compensation', 'pay-versus-performance', 'say-on-pay', 'board independence', 'related-party', 'burn rate'],
  'extract-company-segments': ['asc 280', 'ifrs 8', 'reportable segments', 'operating segments', 'geographic revenue', 'customer concentration', 'corporate other'],
  'check-dilution-and-capital-structure': ['dilution', 'debt maturity wall', 's-3', '424b5', 'atm equity', 'interest-rate sensitivity', 'covenant headroom', 'cash runway', 'dual-class'],
  'monitor-sec-events-and-special-situations': ['item 4.01', 'item 4.02', 'auditor changes', 'restatements', '10-12b', 'spin-offs', 'sc to-t', 'tender offers', 'going-private', 'chapter 11', 'special situations', 's-4 merger'],
  'check-data-sources': ['data sources', 'survivorship bias', 'free-data limits', 'third-party aggregators', 'data hygiene', 'currency consistency'],
  'reverse-dcf': ['reverse dcf', 'dcf-and-reverse-dcf.xlsx', 'expectations-investing', 'already priced into', 'implied by', '5x5 wacc'],
  'build-valuation-comps': ['comps', 'comps.xlsx', 'peer valuation', 'ifrs 16 lease', 'exclusion codes', 'public peers', 'unfunded pensions'],
  'investing-glossary': ['define', 'glossary', 'plain english', 'difference between a form', 'explain bid-ask', 'sortino ratio'],
  'investing-mental-models': ['mental models', 'munger', 'mauboussin', 'behavioral traps', 'anchoring', 'confirmation bias', 'thorndike', 'capital-allocation archetype'],
  'model-formatting-standard': ['formatting standard', 'color coding', 'blue inputs', 'sign conventions', 'format fonts', 'formula-hygiene'],
  'model-from-filings': ['historicals-from-filings.xlsx', 'historicals excel', 'historicals tab', 'xbrl tag provenance'],
  'build-three-statement-model': ['3-statement', 'three-statement', 'three-statement-model.xlsx', '0.00 balance check', 'integrated three-statement'],
  'audit-a-model': ['audit this excel', 'workbook integrity audit', '#ref!', '#div/0!', 'hardcoded overrides', 'static non-formula'],
  'factor-exposure-and-return-decomposition': ['fama-french', 'factor regression', 'factor exposure', 'market beta', 'sharpe', 'max drawdown'],
  'us-macro-regime-brief': ['fred', 'macro regime', '10y-2y', 'core pce', 'hy oas', 'tips real rates', 'treasury yields'],
  'screen-wide-for-ideas': ['equity screen', 'markdown spec', 'weight-sensitivity', 'screen this universe', 'random row audits'],
  'maintain-research-notebook': ['research notebook', './research/', 'invalidation triggers', 'thesis drift', 'decision journal', 'promise tracker'],
  'map-themes-and-ecosystems': ['theme', 'disclosed revenue exposure', 'upstream suppliers', 'ecosystem', 'in both directions'],
  'research-international-companies': ['esef', 'edinet', 'home regulators', 'companies house', 'sedar+', 'local currency', 'original-language'],
  'analyze-portfolio': ['local portfolio csv', 'portfolio pre-mortem', 'stress replays', 'stress-period', 'without uploading'],
  'run-research-desk': ['research desk', 'blind adversarial review', 'short-seller report', 'end-to-end research'],
  'build-scenarios-and-sensitivities': ['scenarios-and-sensitivities.xlsx', 'tornado', 'choose selector', 'sensitivity matrix'],
  'build-returns-model': ['returns-model.xlsx', 'lbo', 'sources & uses', 'irr/moic', 'buyout returns', 'dividend recap'],
  'build-earnings-model': ['earnings-model.xlsx', 'beat/miss', 'earnings preview', 'estimate-revision'],
  'build-five-year-forecast': ['five-year-forecast.xlsx', 'long-range operating forecast', 'roic compounding', 'growth fade'],
  'annual-five-year-sector-model': ['five-year-sector-model', 'five-year sector model', 'sector roll-up', 'market aggregate', 'bottom-up market', 'giroux', 'across sectors', 'by sector', 'utilities, energy and real estate'],
  'build-portfolio-tracker': ['portfolio-tracker.xlsx', 'googlefinance', 'holdings tracker', 'zero brokerage logins'],
  'model-to-memo': ['summarize three-statement-model.xlsx', 'named ranges', 'write up this excel', 'model-to-memo'],
  'accounting-red-flags': ['manipulation', 'beneish', 'piotroski', 'altman', 'accruals', 'channel stuffing', 'forensic', 'earnings quality', 'red flags', 'divergence'],
  'write-like-bloomberg': ['bloomberg', 'rewrite', 'tighten', 'polish', 'house style', 'prose', 'earnings note', 'market update', 'remove hype', 'edit my'],
  'check-the-work': ['fact-check', 'verify', 'figure ledger', 'recomputation', '20-f', 'ifrs', 'pdf', 'discrepancy', 'figure by figure', 'mix up', 'draft.md'],
  'review-investment-draft': ['editor-in-chief', 'publication gate', 'approve or revise', '0 to 10', 'rubric', 'grade', 'ready to publish', 'score my'],
  'danielscrivner': ['danielscrivner.com', 'daniel scrivner', 'reading library', 'transcripts', 'website essays'],
};

const profiles = list.skills.map((s) => {
  const md = fs.readFileSync(path.join(root, 'skills', s.name, 'SKILL.md'), 'utf8');
  const desc = (md.match(/^description:\s*(.+)$/m)?.[1] || '').split(/Not for/i)[0];
  return { name: s.name, tokens: new Set([...tok(desc), ...tok(s.name.replace(/-/g, ' '))]), signals: SIGNALS[s.name] || [] };
});

function route(prompt) {
  const low = prompt.toLowerCase();
  const ptoks = tok(prompt);
  let best = 'none', bestScore = 0;
  for (const p of profiles) {
    let score = 0;
    for (const sig of p.signals) if (low.includes(sig)) score += sig.includes(' ') ? 5 : 3.5;
    for (const t of ptoks) if (p.tokens.has(t)) score += 1;
    if (score > bestScore) { bestScore = score; best = p.name; }
  }
  return bestScore >= 3.5 ? best : 'none';
}

let pass = 0;
const misses = [];
for (const c of cases) {
  const got = route(c.prompt);
  if (got === c.expected) pass++;
  else misses.push({ prompt: c.prompt, expected: c.expected, got });
}
const pct = (pass / cases.length) * 100;
console.log('eval-routing: ' + pass + '/' + cases.length + ' (' + pct.toFixed(1) + '%)');
for (const m of misses) console.log('  MISS expected=' + m.expected + ' got=' + m.got + ' :: ' + m.prompt);
if (pct < 90) { console.error('FAIL: routing accuracy below 90% threshold'); process.exit(1); }
