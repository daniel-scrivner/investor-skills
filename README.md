# investor-skills

Skills that teach an AI app to work from the filing.

A skill is a folder with instructions in plain text and, here, a small program. Your AI app reads it when your question fits.

<!-- skills:start (written by scripts/build.mjs) -->
| Skill | What it does | Needs | Version |
|---|---|---|---|
| [`check-the-work`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/check-the-work) | Checks a draft against its sources, figure by figure. | Python 3.8 or later | 1.2.1 |
| [`read-a-13f`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/read-a-13f) | Reads a fund's 13F filing and what changed, in shares. | Python 3.8 or later, and the internet to fetch filings | 1.3.4 |
| [`danielscrivner`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/danielscrivner) | Searches, reads and quotes danielscrivner.com, with links. | Node 20 or later, and the internet | 1.1.1 |
<!-- skills:end -->

They are a way to read and think. Not investment advice.

## Install

With the open [skills](https://github.com/vercel-labs/skills) command, for Claude Code, Codex, Cursor and others:

```bash
npx skills add daniel-scrivner/investor-skills
```

It needs Node 22.20 or later. One skill only:

```bash
npx skills add daniel-scrivner/investor-skills --skill check-the-work
```

As a plugin, inside Claude Code:

```
/plugin marketplace add daniel-scrivner/investor-skills
/plugin install investor-skills@investor-skills
```

<!-- npm:start (written by scripts/build.mjs) -->
There is no npm package yet. Until its install line stands here, a package called `investor-skills` on npm is not from us.

<!-- npm:end -->
By hand: copy a folder from `skills/` into the skills folder of your app. Claude Code reads `~/.claude/skills`. Codex and Cursor read `~/.agents/skills`.

## One real run

A post said that Cliff Sosin's fund had loaded up on Carvana. This was asked on 26 December 2026, in Claude Code with Claude Sonnet 4.6 and `read-a-13f` 1.3.0, with the fund's two lists in the folder:

> Saw a post that Cliff Sosin loaded up on Carvana last spring, from 4.5 million shares to 22.6 million, and dumped 91% of his Cardlytics. True? Both 13F tables are here.

The skill's program compares the two lists. You can run it yourself, without an AI and without the internet:

```bash
python3 skills/read-a-13f/scripts/thirteenf.py file examples/carvana/cas-2026-03-31.xml examples/carvana/cas-2026-06-30.xml
```

Part of what it prints:

```
    CARVANA CO CL A                  CL A             22,706,455 ->     22,559,570     -0.6%  78.9% now   about $9.7M
        SPLIT: 5-for-1 split on 2026-05-08. 4,541,291 shares as filed are 22,706,455 on the new count. The change shown is after this. https://stockanalysis.com/stocks/cvna/
    CARDLYTICS, INC.                 COM                 519,807 ->        470,986     -9.4%  0.1% now    about $219,130
        SPLIT: 1-for-10 reverse split on 2026-06-08. 5,198,067 shares as filed are 519,807 on the new count. The change shown is after this. https://stockanalysis.com/stocks/cdlx/
```

From the answer:

> Both claims are wrong in the same way: each one mistakes a stock split for a trade. [...] Sosin did not load up on Carvana. The position was barely touched.

The same model without the skill answered: "Both claims check out against the 13F filings."

The skill's answer was not clean. It opened with two sentences of working notes, and it wrote that the fund "exited" Capital One. A filing shows what was held on a day, not a trade.

The two lists hold the rows of the public filings for [31 March](https://www.sec.gov/Archives/edgar/data/1697591/000169759126000003/0001697591-26-000003-index.html) and [30 June 2026](https://www.sec.gov/Archives/edgar/data/1697591/000169759126000004/0001697591-26-000004-index.html), with dollars to the nearest thousand.

<!-- examples:start (written by scripts/build.mjs) -->
Six questions with their files, to try yourself, are in [examples](https://github.com/daniel-scrivner/investor-skills/tree/main/examples). Ask first: its README also says what was planted.

<!-- examples:end -->
## How they were tested

| Skill | Test | Result |
|---|---|---|
| `check-the-work` 1.2.0 | Three drafts, each run twice, against the same AI without the skill | 12 of 12 blind votes. 1 false statement, not serious. Without the skill: 6, four serious |
| `read-a-13f` 1.3.0 | Three pairs of filings, each run twice, against the same AI without the skill | 12 of 12 blind votes. 5 false statements, none serious. Without the skill: 16, 13 serious |
| `danielscrivner`, before 1.1.0 | 40 questions about the site | 39 right. Plain web browsing: 32 |

AI wrote the answers and AI judged them: Claude Sonnet and Claude Opus. No investor has compared them. On other cases, earlier versions of `check-the-work` got 10 and then 12 of 12, and earlier versions of `read-a-13f` got 9 and then 10. Each skill has changed since it was tested. The [changelog](https://github.com/daniel-scrivner/investor-skills/blob/main/CHANGELOG.md) says how.

## Limits

- A skill makes some mistakes less likely. It does not make an AI right. Open the filing for any number that matters.
- `check-the-work`: the AI can skip the program. It ran in all six counted runs of 1.2.0, and in 7 of the 12 runs of the two versions counted before it. If the answer does not end with a line that starts with "Look-up:", ask for it. The program finds where a figure stands in a source. It cannot tell whether it is the right figure.
- `read-a-13f`: its list of splits ends on 30 September 2026 and does not hold every split. It was made from the lists of 41 investors, and the test cases came from the same 41. A 13F leaves out short positions, cash and most foreign shares, and comes out about 45 days late.
- `danielscrivner` searches the copy of the site's index that came with it, and reads pages from the live site.
- The tests were in Claude Code. In other apps the files are where the app looks for them, and nobody has counted the answers.
- Tried on a Mac. Nobody has tried Windows.

## What leaves your computer

- `check-the-work`: its program sends nothing. If you give it no sources, your AI may look for the filings on the web.
- `read-a-13f`: nothing if you give it the files. To fetch a filing it asks sec.gov, which wants a contact with each request. The skill asks you for one, keeps it in `~/.config/investor-skills/sec-contact`, and sends it only to sec.gov.
- `danielscrivner`: requests for public pages of www.danielscrivner.com, under the name `danielscrivner-skill`. What you search for is not sent. It keeps each page for an hour in `~/.cache/danielscrivner-site`.
- The `skills` command is not ours. It reports installs to skills.sh unless you set `DISABLE_TELEMETRY=1`.

Your AI app sends what it reads to its own maker, as it always does.

## License

MIT, Copyright (c) 2026 Blackletter Capital LLC. See [LICENSE](https://github.com/daniel-scrivner/investor-skills/blob/main/LICENSE).

The MIT license covers the instructions and the code. The words in scripts/data belong to their owners.

Made by [Daniel Scrivner](https://www.danielscrivner.com).
