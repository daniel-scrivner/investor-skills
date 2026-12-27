// The commands. This file prints and asks. The files are read and written in files.mjs.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { RECEIPT, catalog, packageInfo, look, write, remove, installed } from './files.mjs';

const HELP = `investor-skills: skills for AI apps that read company filings.

  npx investor-skills                    list the skills, then offer to install them
  npx investor-skills add <name>         install one or more by name, or --all
  npx investor-skills update [name]      show what a newer version would change, then ask
  npx investor-skills remove <name>      take a skill out again
  npx investor-skills list               list the skills and where they are installed

  --app <name>    claude, codex, cursor, gemini, copilot or opencode. More than one: claude,codex
  --dir <folder>  any other skills folder, such as .claude/skills in a project
  --dry-run       show every file, write nothing
  --yes, -y       go ahead without asking. A file you edited is still kept
  --version, --help

npx may keep an old copy. For the newest: npx investor-skills@latest update`;

// Where each app looks for skills that belong to the user. Claude Code has its own folder. The others share one.
function apps(home, env) {
  const claude = env.CLAUDE_CONFIG_DIR ? path.resolve(env.CLAUDE_CONFIG_DIR) : path.join(home, '.claude');
  const shared = path.join(home, '.agents', 'skills');
  return {
    claude: { label: 'Claude Code', sign: claude, dir: path.join(claude, 'skills') },
    codex: { label: 'Codex', sign: path.join(home, '.codex'), dir: shared },
    cursor: { label: 'Cursor', sign: path.join(home, '.cursor'), dir: shared },
    gemini: { label: 'Gemini CLI', sign: path.join(home, '.gemini'), dir: shared },
    copilot: { label: 'GitHub Copilot', sign: path.join(home, '.copilot'), dir: shared },
    opencode: { label: 'OpenCode', sign: path.join(home, '.config', 'opencode'), dir: shared },
  };
}

class Stop extends Error {
  constructor(message, code = 1) { super(message); this.code = code; }
}

function parse(argv) {
  const o = { names: [], app: [], dir: '', dry: false, yes: false, all: false, help: false, version: false };
  const value = (i, flag) => {
    // An empty value, as from a shell variable that is not set, must not end up meaning "every folder".
    if (argv[i + 1] === undefined || argv[i + 1].startsWith('-') || !argv[i + 1].replace(/[\s,]/g, '')) throw new Stop(`${flag} needs a value.`, 2);
    return argv[i + 1];
  };
  for (let i = 0; i < argv.length; i++) {
    const cut = argv[i].startsWith('--') ? argv[i].indexOf('=') : -1;
    if (cut > 0) argv = [...argv.slice(0, i), argv[i].slice(0, cut), argv[i].slice(cut + 1), ...argv.slice(i + 1)];
    const a = argv[i];
    if (a === '--app') o.app.push(...value(i++, a).split(',').map((s) => s.trim().toLowerCase()).filter(Boolean));
    else if (a === '--dir') o.dir = value(i++, a);
    else if (a === '--dry-run') o.dry = true;
    else if (a === '--yes' || a === '-y') o.yes = true;
    else if (a === '--all') o.all = true;
    else if (a === '--help' || a === '-h') o.help = true;
    else if (a === '--version' || a === '-v') o.version = true;
    else if (a.startsWith('-')) throw new Stop(`There is no option ${a}. Try --help.`, 2);
    else o.names.push(a);
  }
  o.command = o.names.shift() || '';
  return o;
}

export async function run(argv, { home = os.homedir(), env = process.env, cwd = process.cwd(), ask = null, out = console.log, err = console.error } = {}) {
  const short = (p) => (p === home || p.startsWith(home + path.sep) ? `~${p.slice(home.length)}` : p);
  const yes = async (question) => /^y(es)?$/i.test(await ask(`${question} [y/N]`));

  try {
    const o = parse(argv);
    if (o.help || o.command === 'help') return out(HELP), 0;
    if (o.version) return out(packageInfo.version), 0;

    if (!path.isAbsolute(home)) throw new Stop('Your home folder is not known, because HOME is empty.');
    const known = apps(home, env), skills = catalog();
    for (const a of o.app) if (!Object.hasOwn(known, a)) throw new Stop(`"${a}" is not an app this knows. Known: ${Object.keys(known).join(', ')}. For any other, give its skills folder with --dir.`, 2);

    // Folders to work in, each once, with the apps that read it.
    const folders = (ids) => {
      const by = new Map();
      for (const id of ids) by.set(known[id].dir, [...(by.get(known[id].dir) || []), known[id].label]);
      return [...by].map(([dir, labels]) => ({ dir, label: labels.join(', ') }));
    };
    const named = [...(o.dir ? [{ dir: path.resolve(cwd, o.dir.replace(/^~(?=$|[\\/])/, home)), label: 'Your folder' }] : []), ...folders([...new Set(o.app)])];
    const everywhere = named.length ? named : folders(Object.keys(known));
    const found = Object.keys(known).filter((id) => fs.existsSync(known[id].sign));

    const pick = (names) => names.map((n) => {
      const s = skills.find((x) => x.name === n);
      if (!s) throw new Stop(`There is no skill "${n}". There are: ${skills.map((x) => x.name).join(', ')}.`, 2);
      return s;
    });

    const list = () => {
      const wide = Math.max(...skills.map((s) => s.name.length));
      out(`investor-skills ${packageInfo.version}\n`);
      for (const s of skills) {
        out(`  ${s.name.padEnd(wide)}  ${s.version}  ${s.line}`);
        out(`  ${' '.repeat(wide)}  Needs ${s.needs}`);
        for (const f of everywhere) {
          const have = installed(f.dir, s.name);
          if (have) out(`  ${' '.repeat(wide)}  Installed: ${short(path.join(f.dir, s.name))}, ${have.version || 'not by this program'}`);
        }
      }
    };

    // Shows every file first, asks about each one the reader changed, then writes. With mustAgree and nobody to ask, it only shows.
    const apply = async (jobs, mustAgree) => {
      let toWrite = 0, trouble = 0;
      const plans = jobs.map(({ skill, folder }) => ({ ...look(folder.dir, skill), skill, folder }));
      for (const plan of plans) {
        const { skill, folder } = plan;
        const at = (f) => short(path.join(folder.dir, skill.name, f));
        out(`\n${skill.name} ${plan.from && plan.from !== skill.version ? `${plan.from} to ` : ''}${skill.version}, for ${folder.label}`);
        if (plan.stop) { out(`  ${plan.stop}`); plan.files = []; trouble++; continue; }
        const word = { new: 'new', change: 'change', drop: 'delete, no longer part of the skill', clash: 'EDITED by you, and the new version differs', yours: 'edited by you, kept', left: 'edited by you and no longer part of the skill, kept' };
        for (const f of plan.files) if (word[f.what]) out(`  ${at(f.path)}  (${word[f.what]})`);
        const n = plan.files.filter((f) => ['new', 'change', 'drop'].includes(f.what)).length, c = plan.files.filter((f) => f.what === 'clash').length;
        plan.work = n > 0 || plan.receipt; toWrite += plan.work || c ? 1 : 0;
        if (plan.work || c) out(`  ${at(RECEIPT)}  (${plan.from ? 'change' : 'new'}: a list of these files and their checksums)`);
        else out('  Nothing to change.');
      }
      if (!toWrite) return trouble ? 1 : 0;
      if (o.dry) return out('\nDry run. Nothing was written.'), trouble ? 1 : 0;
      if (mustAgree && !ask && !o.yes) return out('\nNothing was written. To go ahead, run it again with --yes.'), trouble ? 1 : 0;

      for (const plan of plans) {
        const clash = plan.files.filter((f) => f.what === 'clash'); if (!clash.length) continue;
        const at = path.join(plan.folder.dir, plan.skill.name), asks = ask && !o.yes;
        if (!plan.from) { // a folder of this name that something else put there: all of it or none of it
          const take = asks && await yes(`\n${short(at)} was not put there by this program. Replace the ${clash.length} file${clash.length > 1 ? 's' : ''} that differ?`);
          if (take) clash.forEach((f) => { f.what = 'change'; });
          else { out(`\n${short(at)} was not put there by this program, so it was left alone.`); plan.files = []; plan.work = false; trouble++; }
          continue;
        }
        for (const f of clash) {
          const take = asks && await yes(`\nYou edited ${short(path.join(at, f.path))}. Replace it with the new version? Your changes are lost.`);
          f.what = take ? 'change' : asks ? 'yours' : 'kept';
          if (!take) out(`Kept your ${short(path.join(at, f.path))}.`);
        }
        plan.work = true;
      }
      const todo = plans.filter((p) => p.work);
      if (!todo.length) return trouble ? 1 : 0;
      if (ask && !o.yes && !await yes('\nWrite these files?')) return out('Nothing was written.'), 0;
      for (const plan of todo) { write(plan.folder.dir, plan.skill, plan); out(`${plan.skill.name} ${plan.skill.version} is in ${short(path.join(plan.folder.dir, plan.skill.name))}`); }
      out('\nOpen a new session in your app so that it sees the change.');
      return trouble ? 1 : 0;
    };

    const add = async (chosen) => {
      let where = named;
      if (!where.length) {
        where = folders(found);
        if (!where.length) throw new Stop(`No AI app was found in ${short(home) === '~' ? 'your home folder' : home}. Say where: --app claude, --app codex, --app cursor, or --dir <folder>.`);
        if (where.length > 1 && !ask) throw new Stop(`Found ${found.map((id) => known[id].label).join(', ')}. Say which: --app ${found.join(', --app ')}, or --app ${found.join(',')}.`);
      }
      return await apply(where.flatMap((folder) => chosen.map((skill) => ({ skill, folder }))), false);
    };

    switch (o.command) {
      case '': {
        if (o.all) throw new Stop('To install all of them: npx investor-skills add --all', 2);
        list();
        if (!ask || o.dry) return out('\nTo install one: npx investor-skills add <name>. Nothing was written.'), 0;
        const said = await ask(`\nInstall which? Type names, or "all". Enter for none:`);
        if (!said) return out('Nothing was written.'), 0;
        return await add(/^all$/i.test(said) ? skills : pick(said.split(/[\s,]+/).filter(Boolean)));
      }
      case 'list': case 'ls': return list(), 0;
      case 'add': case 'install': {
        if (!o.names.length && !o.all) throw new Stop(`Say which skill, or --all. There are: ${skills.map((s) => s.name).join(', ')}.`, 2);
        return await add(o.all ? skills : pick([...new Set(o.names)]));
      }
      case 'update': case 'sync': {
        const chosen = o.names.length ? pick([...new Set(o.names)]) : skills, jobs = [];
        for (const folder of everywhere) for (const skill of chosen) if (installed(folder.dir, skill.name)?.version) jobs.push({ skill, folder });
        if (!jobs.length) return out(`Nothing installed by this program was found in ${everywhere.map((f) => short(f.dir)).join(' or ')}.`), o.names.length ? 1 : 0;
        return await apply(jobs, true);
      }
      case 'remove': case 'rm': case 'uninstall': {
        if (!o.names.length && !o.all) throw new Stop('Say which skill, or --all.', 2);
        // A skill that has left the package can still be removed, so the name is only checked for its form.
        const names = o.all ? skills.map((s) => s.name) : [...new Set(o.names)];
        for (const n of names) if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(n)) throw new Stop(`"${n}" is not the name of a skill.`, 2);
        const plans = []; let trouble = 0;
        for (const folder of everywhere) for (const name of names) {
          const have = installed(folder.dir, name); if (!have) continue;
          const at = path.join(folder.dir, name);
          if (!have.version) { out(`\n${short(at)} was not put there by this program, so it is left alone.`); trouble++; continue; }
          const plan = remove(folder.dir, name); plans.push({ at, name, plan });
          out(`\n${name} ${have.version}, for ${folder.label}`);
          for (const f of plan.files) out(`  ${short(path.join(at, f.path))}  (${f.edited ? 'EDITED by you' : 'delete'})`);
          for (const f of plan.others) out(`  ${short(path.join(at, f))}  (not from this program, kept)`);
        }
        if (!plans.length) return trouble ? 1 : (out(`Not installed: ${names.join(', ')}.`), 1);
        if (o.dry) return out('\nDry run. Nothing was deleted.'), 0;
        if (!ask && !o.yes) return out('\nNothing was deleted. To go ahead, run it again with --yes.'), 0;
        for (const { at, plan } of plans) for (const f of plan.files.filter((x) => x.edited)) f.keep = !(ask && !o.yes && await yes(`\nYou edited ${short(path.join(at, f.path))}. Delete it?`));
        if (ask && !o.yes && !await yes('\nDelete these files?')) return out('Nothing was deleted.'), 0;
        for (const { at, name, plan } of plans) { const left = plan.go(); out(left.length ? `${name} is removed. Kept: ${left.map((f) => short(path.join(at, f))).join(', ')}` : `${name} is removed from ${short(at)}`); }
        const contact = path.join(home, '.config', 'investor-skills', 'sec-contact');
        if (names.includes('read-a-13f') && fs.existsSync(contact)) out(`The contact you gave for the SEC is still in ${short(contact)}. Delete that file if you no longer want it kept.`);
        return trouble ? 1 : 0;
      }
      default: throw new Stop(`There is no command "${o.command}". Try --help.`, 2);
    }
  } catch (e) {
    if (e instanceof Stop) return err(e.message), e.code;
    if (e?.code && e.path) return err(`Could not read or write ${short(e.path)}: ${e.code}. Some of the files listed above may be in place already. Run the same command again to finish.`), 1;
    throw e;
  }
}
