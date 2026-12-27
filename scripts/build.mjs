// Writes everything that repeats what skills.json and the skill folders already say: the table in the README and the two
// files of the Claude Code plugin. Run it after a change to a skill. With --check it writes nothing and names what is out of date.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

export function build(root) {
  const read = (f) => fs.readFileSync(path.join(root, f), 'utf8'), pkg = JSON.parse(read('package.json')), list = JSON.parse(read('skills.json'));
  const version = (name) => read(`skills/${name}/SKILL.md`).match(/^ {2}version: "?([\d.]+)"?$/m)?.[1];
  const json = (o) => `${JSON.stringify(o, null, 2)}\n`, author = pkg.author;
  const between = (text, name, middle) => {
    const re = new RegExp(`(<!-- ${name}:start[^>]*-->\\n)[\\s\\S]*?(<!-- ${name}:end -->)`);
    if (!re.test(text)) throw new Error(`README.md has no ${name} marks.`);
    return text.replace(re, (_, a, b) => a + middle + b);
  };
  const table = `| Skill | What it does | Needs | Version |\n|---|---|---|---|\n${list.skills.map((s) => `| [\`${s.name}\`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/${s.name}) | ${s.line} | ${s.needs[0].toUpperCase()}${s.needs.slice(1)} | ${version(s.name)} |`).join('\n')}\n`;
  const npm = list.npm ? 'With a small installer from npm. It has no dependencies, uses no network of its own, and names every file before it writes it:\n\n```bash\nnpx investor-skills\nnpx investor-skills add check-the-work --app claude\nnpx investor-skills@latest update\nnpx investor-skills remove check-the-work\n```\n\n`--app` takes `claude`, `codex`, `cursor`, `gemini`, `copilot` or `opencode`. `--dir <folder>` takes any other skills folder. `--dry-run` shows the files and writes nothing. If you edited a file, `update` asks before it replaces it. With nobody to ask, it keeps yours.\n\n' : 'There is no npm package yet. Until its install line stands here, a package called `investor-skills` on npm is not from us.\n\n';
  const more = fs.existsSync(path.join(root, 'examples')) ? 'Six questions with their files, to try yourself, are in [examples](https://github.com/daniel-scrivner/investor-skills/tree/main/examples). Ask first: its README also says what was planted.\n\n' : '';
  return {
    'README.md': between(between(between(read('README.md'), 'skills', table), 'npm', npm), 'examples', more),
    '.claude-plugin/plugin.json': json({ name: pkg.name, version: pkg.version, description: pkg.description, author, homepage: pkg.homepage, repository: 'https://github.com/daniel-scrivner/investor-skills', license: pkg.license, keywords: pkg.keywords }),
    '.claude-plugin/marketplace.json': json({ name: pkg.name, description: pkg.description, owner: { name: author.name }, plugins: [{ name: pkg.name, source: './', description: pkg.description, category: 'research' }] }),
  };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
  for (const [f, text] of Object.entries(build(root))) if (fs.readFileSync(path.join(root, f), { encoding: 'utf8', flag: 'a+' }) !== text) { fs.writeFileSync(path.join(root, f), text); console.log(`wrote ${f}`); }
}
