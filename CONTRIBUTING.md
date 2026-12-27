# Contributing

Found a wrong number or a missed split? Open an issue with the filing's address and the row. That helps most.

To change a skill:

1. Edit the files in `skills/<name>/` and raise the version in its `SKILL.md`.
2. Run `npm run build`, which writes the table in the README and the plugin files.
3. Run `npm test`. It needs Node 22 or later and Python 3.8 or later, and no internet.

To add a skill: a folder in `skills/` and one line in `skills.json`. A new skill must first take a blind test against the same AI without it, on cases that the skill has never touched. `read-a-13f` is here without a clean pass: see [why it does not count as passed](docs/tests-and-limits.md#why-read-a-13f-does-not-count-as-passed).

House rules for the text: no dollar sign before a digit in a `SKILL.md`, because Claude Code reads it as an argument. For a 13F write "reported fewer shares", not "sold". No advice to buy or sell.

What you send in comes under the MIT license.
