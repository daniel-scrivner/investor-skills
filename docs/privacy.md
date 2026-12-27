# Privacy

This page lists what each program sends, where it goes, and what stays on your computer.

Your AI app is separate from the skills. It sends what it reads to its own maker, as it does without a skill.

## The `check-the-work` skill

- The program sends nothing. It only reads the files that you name.
- If you give it no sources, your AI app may look for the filings on the web.

## The `read-a-13f` skill

- If both filings are in your folder, the program sends nothing.
- To get a filing, the program asks sec.gov and data.sec.gov. The SEC wants a contact with each request, so the skill asks you for an email address.
- The program sends that address only to the SEC. The skill tells the AI never to guess an address, or to take one from your files.
- The program keeps the address on your computer, in `~/.config/investor-skills/sec-contact`.
- If the list of splits does not hold a split, your AI app may look for it on the web.

To delete the saved address, run this command. It works from any folder:

```bash
rm ~/.config/investor-skills/sec-contact
```

## The `danielscrivner` skill

- The program asks for public pages of www.danielscrivner.com, under the name `danielscrivner-skill`.
- It does not send your question or your search words.
- It keeps each page for one hour in `~/.cache/danielscrivner-site`.

## The installers

The `investor-skills` installer on npm is part of this project. It sends nothing. `npx` downloads it from the npm registry.

The `skills` command comes from Vercel, not from this project. It reports installs to skills.sh. To turn the reports off, put a setting in front of the command:

```bash
DISABLE_TELEMETRY=1 npx skills add daniel-scrivner/investor-skills
```
