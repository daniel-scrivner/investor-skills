// Generates derived files from skills.json, package.json, templates/partials/*.md, and skills/*/SKILL.md.
// Run after any change to a skill or partial. Pure Node.js standard library, zero network.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

function loadPartials(root) {
  const dir = path.join(root, 'templates', 'partials');
  const map = {};
  if (!fs.existsSync(dir)) return map;
  for (const f of fs.readdirSync(dir)) {
    if (f.endsWith('.md')) map[f.slice(0, -3)] = fs.readFileSync(path.join(dir, f), 'utf8').trim();
  }
  return map;
}

export function injectPartials(text, partials) {
  return text.replace(/<!-- partial:([a-z0-9-]+) -->[\s\S]*?<!-- \/partial -->/g, (m, name) => {
    if (!(name in partials)) return m;
    return '<!-- partial:' + name + ' -->\n' + partials[name] + '\n<!-- /partial -->';
  });
}

export function build(root) {
  const read = (f) => fs.readFileSync(path.join(root, f), 'utf8');
  const pkg = JSON.parse(read('package.json'));
  const list = JSON.parse(read('skills.json'));
  const partials = loadPartials(root);
  const json = (o) => JSON.stringify(o, null, 2) + '\n';
  const author = pkg.author;
  const repoUrl = 'https://github.com/daniel-scrivner/investor-skills';
  const out = {};

  const metaBySkill = {};
  for (const s of list.skills) {
    const rel = 'skills/' + s.name + '/SKILL.md';
    const raw = read(rel);
    const updated = injectPartials(raw, partials);
    out[rel] = updated;
    const version = updated.match(/^ {2}version: "?([\d.]+)"?$/m)?.[1] || pkg.version;
    const desc = updated.match(/^description:\s*(.+)$/m)?.[1]?.trim() || s.line;
    metaBySkill[s.name] = { version, desc };
  }

  // A skill must run when it is installed alone, so it carries its own copy of a script that another skill owns.
  for (const [from, to] of [
    ['skills/build-three-statement-model/scripts/three_statement_xlsx.py', 'skills/reverse-dcf/scripts/three_statement_xlsx.py'],
    ['skills/audit-a-model/scripts/audit_model.py', 'skills/model-from-filings/scripts/audit_model.py'],
  ]) out[to] = read(from);

  const between = (text, name, middle) => {
    const re = new RegExp('(<!-- ' + name + ':start[^>]*-->\\n)[\\s\\S]*?(<!-- ' + name + ':end -->)');
    if (!re.test(text)) throw new Error('README.md has no ' + name + ' marks.');
    return text.replace(re, (_, a, b) => a + middle + b);
  };
  const rows = list.skills.map((s) => '| [`' + s.name + '`](' + repoUrl + '/tree/main/skills/' + s.name + ') | ' + (s.layer || 'skill') + ' | ' + s.needs[0].toUpperCase() + s.needs.slice(1) + ' | ' + metaBySkill[s.name].version + ' |').join('\n');
  const table = '| Skill | Layer | Needs | Version |\n|---|---|---|---|\n' + rows + '\n';
  const npm = list.npm
    ? 'There is also a small installer on npm. It needs Node.js 22 or later. It has no dependencies, uses no network of its own, and names every file before it writes it. Run the command that you need:\n\n```bash\nnpx investor-skills\nnpx investor-skills add --pack core --app claude\nnpx investor-skills add company-first-look --app cursor\nnpx investor-skills init-agents --file AGENTS.md\nnpx investor-skills doctor\nnpx investor-skills@latest update\nnpx investor-skills remove check-the-work\n```\n\n`--app` takes `claude`, `codex`, `cursor`, `gemini`, `copilot` or `opencode`. `--pack` takes `core`, `filings-and-data`, `reference`, `models`, or `all`. `--dir <folder>` takes any other skills folder. `--dry-run` shows the files and writes nothing. If you edited a file, `update` asks before it replaces it. With nobody to ask, it keeps yours.\n\n'
    : 'There is no npm package yet.\n\n';
  out['README.md'] = between(between(read('README.md'), 'skills', table), 'npm', npm);

  const baseManifest = {
    name: pkg.name, version: pkg.version, description: pkg.description,
    author, homepage: pkg.homepage, repository: repoUrl, license: pkg.license, keywords: pkg.keywords,
  };
  out['.claude-plugin/plugin.json'] = json(baseManifest);
  out['.claude-plugin/marketplace.json'] = json({
    name: pkg.name, description: pkg.description, owner: { name: author.name },
    plugins: [{ name: pkg.name, source: './', description: pkg.description, category: 'research' }],
  });
  out['.cursor-plugin/plugin.json'] = json({ ...baseManifest, skills: list.skills.map((s) => 'skills/' + s.name) });
  out['.codex-plugin/plugin.json'] = json({ ...baseManifest, skills: list.skills.map((s) => 'skills/' + s.name) });
  out['gemini-extension.json'] = json({ name: pkg.name, version: pkg.version, description: pkg.description, contextFileName: 'AGENTS.snippet.md', skills: list.skills.map((s) => 'skills/' + s.name) });
  out['skills.sh.json'] = json({
    name: pkg.name, version: pkg.version, homepage: pkg.homepage, repository: repoUrl,
    packs: list.packs || {},
    skills: list.skills.map((s) => ({
      name: s.name, version: metaBySkill[s.name].version, layer: s.layer, packs: s.packs || [],
      path: 'skills/' + s.name, description: metaBySkill[s.name].desc,
    })),
  });

  for (const s of list.skills) {
    const title = s.name.split('-').map((w) => w[0].toUpperCase() + w.slice(1)).join(' ');
    const shortDesc = s.line.replace(/"/g, "'");
    out['skills/' + s.name + '/agents/openai.yaml'] = 'interface:\n  display_name: "' + title + '"\n  short_description: "' + shortDesc + '"\n  default_prompt: "Use the ' + s.name + ' skill for this investing request."\n';
  }

  const snippetLines = [
    '# Investor Skills — Agent Routing Snippet',
    '',
    'When working on public-equity research, filings, valuation, or fact-checking, load `investor-research-router` first (or jump straight to a skill below). Never invent numbers from memory when a filing script can fetch primary SEC EDGAR data.',
    '',
    ...['router', 'workflow', 'data', 'model', 'reference', 'style', 'gate'].map((layer) => {
      const names = list.skills.filter((s) => s.layer === layer).map((s) => '`' + s.name + '`');
      return names.length ? '- **' + layer + ':** ' + names.join(', ') : null;
    }).filter(Boolean),
    '',
    'Always lead with GAAP/IFRS, cite filing dates and accession URLs, label claims (`[reported]`, `[calculated]`, `[inferred]`, `[forecast]`, `[opinion]`), include a "What we could not verify" box, and never give buy/sell advice.',
    '',
  ];
  out['AGENTS.snippet.md'] = snippetLines.join('\n');

  const llmsLines = [
    '# ' + pkg.name + ' (v' + pkg.version + ')',
    '',
    '> ' + pkg.description,
    '',
    '## Docs',
    '- [README](' + repoUrl + '/blob/main/README.md)',
    '- [Privacy and Network Policy](' + repoUrl + '/blob/main/docs/privacy.md)',
    '- [Tests and Limits](' + repoUrl + '/blob/main/docs/tests-and-limits.md)',
    '- [Changelog](' + repoUrl + '/blob/main/CHANGELOG.md)',
    '',
    '## Skills',
    ...list.skills.map((s) => '- [' + s.name + '](' + repoUrl + '/blob/main/skills/' + s.name + '/SKILL.md): ' + s.line),
    '',
  ];
  out['llms.txt'] = llmsLines.join('\n');

  return out;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
  const checkOnly = process.argv.includes('--check');
  const files = build(root);
  const stale = [];
  for (const [f, text] of Object.entries(files)) {
    const abs = path.join(root, f);
    const cur = fs.existsSync(abs) ? fs.readFileSync(abs, 'utf8') : null;
    if (cur !== text) {
      stale.push(f);
      if (!checkOnly) {
        fs.mkdirSync(path.dirname(abs), { recursive: true });
        fs.writeFileSync(abs, text);
        console.log('wrote ' + f);
      }
    }
  }
  if (checkOnly && stale.length) {
    console.error('Out of date:', stale.join(', '));
    process.exit(1);
  }
}
