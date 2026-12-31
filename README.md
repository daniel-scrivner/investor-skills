<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/daniel-scrivner/investor-skills/main/.github/readme-dark.png">
  <img src="https://raw.githubusercontent.com/daniel-scrivner/investor-skills/main/.github/readme-light.png" width="100%" alt="A box made of small six-sided cells, and three signs: a check mark, two bars and a lens">
</picture>

# investor-skills

**Free skills that teach your AI app to check the filing before it answers.**

Forty-one open-source skills for public-equity research, portfolio analysis, and institutional Excel modeling: route any investing question, pull 5-year SEC EDGAR financials, audit 10-K footnotes and risk-factor drift, track Form 4 insiders and 13D/13G holders, read 13F filings, compute canonical ratios, value businesses, spot accounting red flags, write in Bloomberg-grade style, verify drafts with a figure ledger, and run an Editor-in-Chief publication gate.

> **Not investment advice.** These skills are research, modeling, and verification tools only. Nothing they produce is a recommendation to buy, sell, or hold any security.

[Install](#install-the-skills) · [Test results](#what-the-tests-show) · [AI skills on danielscrivner.com](https://www.danielscrivner.com/skills/) · [13F filings, investor by investor](https://www.danielscrivner.com/13f/) · [Changelog](https://github.com/daniel-scrivner/investor-skills/blob/main/CHANGELOG.md)

[![Tests](https://github.com/daniel-scrivner/investor-skills/actions/workflows/test.yml/badge.svg)](https://github.com/daniel-scrivner/investor-skills/actions/workflows/test.yml) [![MIT license](https://img.shields.io/badge/license-MIT-blue)](https://github.com/daniel-scrivner/investor-skills/blob/main/LICENSE)

## One stock split, two different answers

We wrote two false claims about the investor Cliff Sosin and asked an AI to check them. One: he loaded up on Carvana, from 4.5 million shares to 22.6 million. Two: he dumped 91% of his Cardlytics.

The AI had both of his fund's filings each time. Only the skill was different:

| | The AI's answer |
|---|---|
| **Without the skill** | "Both claims check out against the 13F filings." |
| **With `read-a-13f`** | "Both claims are wrong in the same way: each one mistakes a stock split for a trade." |

This is one recorded run, from December 26, 2026, with Claude Sonnet 4.6 and `read-a-13f` 1.3.0. The answer with the skill is right about both claims, but it [still had faults](https://github.com/daniel-scrivner/investor-skills/blob/main/docs/tests-and-limits.md#known-faults-in-the-carvana-answer). The skill's list of splits already held both splits.

The skill runs a small program on the filings. Its output settles the Carvana claim:

> SPLIT: 5-for-1 split on 2026-05-08. 4,541,291 shares as filed are 22,706,455 on the new count.

Each old share became five new ones. On the new count, the fund reported 0.6% *fewer* Carvana shares. Cardlytics had a split too, in reverse: its drop was 9.4%, not 91%. The program also marks the Cardlytics line `CHECK`, because the price per share fell by more than half, even after the split.

## Install the skills

You need Node.js 22.20 or later for the install command. You need Python 3.8 or later for `check-the-work` and `read-a-13f`.

Open a terminal in the folder that holds your files. Run this command:

```bash
npx skills add daniel-scrivner/investor-skills
```

The installer may also ask to add its own `find-skills` skill. You don't need it.

To use the skills in every folder, add `-g` to the end of the command.

Open your AI app in the same folder. Ask a question. Put a fund's name in place of `FUND_NAME`:

```text
Use the read-a-13f skill. What did FUND_NAME report changing last quarter?
```

If the filings are not in the folder, the skill can get them from the SEC. It asks for your email address first, because the SEC wants a contact for each request.

<details>
<summary>Install only one skill</summary>

Add the name of the skill to the command:

```bash
npx skills add daniel-scrivner/investor-skills --skill check-the-work
```

</details>

<details>
<summary>Install as a Claude Code plugin</summary>

In Claude Code, add this repository as a plugin source:

```text
/plugin marketplace add daniel-scrivner/investor-skills
```

Then install the plugin:

```text
/plugin install investor-skills@investor-skills
```

</details>

<details>
<summary>Install from npm</summary>

<!-- npm:start (written by scripts/build.mjs) -->
There is also a small installer on npm. It needs Node.js 22 or later. It has no dependencies, uses no network of its own, and names every file before it writes it. Run the command that you need:

```bash
npx investor-skills
npx investor-skills add --pack core --app claude
npx investor-skills add company-first-look --app cursor
npx investor-skills init-agents --file AGENTS.md
npx investor-skills doctor
npx investor-skills@latest update
npx investor-skills remove check-the-work
```

`--app` takes `claude`, `codex`, `cursor`, `gemini`, `copilot` or `opencode`. `--pack` takes `core`, `filings-and-data`, `reference`, `models`, or `all`. `--dir <folder>` takes any other skills folder. `--dry-run` shows the files and writes nothing. If you edited a file, `update` asks before it replaces it. With nobody to ask, it keeps yours.

<!-- npm:end -->
</details>

<details>
<summary>Copy the files yourself</summary>

Copy a folder from `skills/` into the skills folder of your app:

| App | Skills folder |
|---|---|
| Claude Code | `~/.claude/skills` |
| Codex, Cursor | `~/.agents/skills` |

</details>

### Use the Claude app, without a terminal

1. Download [this repository as a ZIP file](https://github.com/daniel-scrivner/investor-skills/archive/refs/heads/main.zip).
2. Unpack the file.
3. Open the `skills` folder in it.
4. Make a ZIP file of one skill folder, for example `check-the-work`.
5. In Claude, open **Settings > Capabilities**. Make sure that code execution is on.
6. Select **Plugins** in the sidebar.
7. Select **Add**, then **Upload plugin**.
8. Upload the ZIP file that you made.
9. Start a chat. Add your draft and your filings to it, then ask your question.

These are the menu names for personal plans in [Anthropic's help page](https://support.claude.com/en/articles/12512180-use-skills-in-claude) on December 27, 2026. The page also has the steps for an older menu, and the settings for company plans.

We have not tested these steps or the answers in the Claude app. The menu names can differ.

## Choose a skill

Each answer in this section comes from a real run, on a slightly older version. The words change from one run to the next.

<!-- skills:start (written by scripts/build.mjs) -->
| Skill | Layer | Needs | Version |
|---|---|---|---|
| [`investor-research-router`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/investor-research-router) | router | No runtime dependencies | 2.1.1 |
| [`company-first-look`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/company-first-look) | workflow | Python 3.8 or later, and the internet to fetch SEC filings | 1.0.0 |
| [`read-a-quarter`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/read-a-quarter) | workflow | No runtime dependencies | 1.0.0 |
| [`investigate-filing-footnotes`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/investigate-filing-footnotes) | workflow | Python 3.8 or later, and the internet to fetch SEC filings | 1.0.0 |
| [`read-a-proxy`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/read-a-proxy) | workflow | Python 3.8 or later, and the internet to fetch SEC filings | 1.0.0 |
| [`extract-company-segments`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/extract-company-segments) | workflow | Python 3.8 or later, and the internet to fetch SEC filings | 1.1.1 |
| [`check-dilution-and-capital-structure`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/check-dilution-and-capital-structure) | workflow | Python 3.8 or later, and the internet to fetch SEC filings | 1.0.0 |
| [`monitor-sec-events-and-special-situations`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/monitor-sec-events-and-special-situations) | data | Python 3.8 or later, and the internet to fetch SEC filings | 1.0.0 |
| [`track-insiders-and-ownership`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/track-insiders-and-ownership) | data | Python 3.8 or later, and the internet to fetch SEC filings | 1.1.0 |
| [`read-a-13f`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/read-a-13f) | data | Python 3.8 or later, and the internet to fetch filings | 1.5.0 |
| [`check-data-sources`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/check-data-sources) | reference | No runtime dependencies | 1.0.0 |
| [`financial-ratios`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/financial-ratios) | reference | No runtime dependencies | 1.0.0 |
| [`valuation-methods`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/valuation-methods) | reference | No runtime dependencies | 1.1.0 |
| [`reverse-dcf`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/reverse-dcf) | model | Optional Python 3.8+ with openpyxl for Excel output | 2.0.1 |
| [`build-valuation-comps`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/build-valuation-comps) | model | Optional Python 3.8+ with openpyxl for Excel output | 1.0.1 |
| [`accounting-red-flags`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/accounting-red-flags) | reference | No runtime dependencies | 1.0.0 |
| [`investing-glossary`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/investing-glossary) | reference | No runtime dependencies | 1.0.0 |
| [`investing-mental-models`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/investing-mental-models) | reference | No runtime dependencies | 1.0.0 |
| [`model-formatting-standard`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/model-formatting-standard) | model | No runtime dependencies | 2.0.0 |
| [`model-from-filings`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/model-from-filings) | model | Python 3.8+ with openpyxl 3.1+ for generation | 2.0.1 |
| [`build-three-statement-model`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/build-three-statement-model) | model | Python 3.8+ with openpyxl 3.1+ for generation | 2.0.1 |
| [`audit-a-model`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/audit-a-model) | gate | Python 3.8+ with openpyxl 3.1+ for generation | 2.0.0 |
| [`write-like-bloomberg`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/write-like-bloomberg) | style | No runtime dependencies | 1.1.0 |
| [`check-the-work`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/check-the-work) | gate | Python 3.8 or later | 2.1.1 |
| [`review-investment-draft`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/review-investment-draft) | gate | No runtime dependencies | 1.1.0 |
| [`danielscrivner`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/danielscrivner) | reference | Node 20 or later, and the internet | 1.1.2 |
| [`factor-exposure-and-return-decomposition`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/factor-exposure-and-return-decomposition) | data | Python 3.8 or later, and the internet | 1.0.1 |
| [`us-macro-regime-brief`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/us-macro-regime-brief) | data | Python 3.8 or later, and the internet | 1.0.1 |
| [`screen-wide-for-ideas`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/screen-wide-for-ideas) | workflow | No runtime dependencies | 1.0.0 |
| [`maintain-research-notebook`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/maintain-research-notebook) | workflow | Python 3.8 or later | 1.0.0 |
| [`map-themes-and-ecosystems`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/map-themes-and-ecosystems) | workflow | No runtime dependencies | 1.0.0 |
| [`research-international-companies`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/research-international-companies) | workflow | No runtime dependencies | 1.0.0 |
| [`analyze-portfolio`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/analyze-portfolio) | workflow | Python 3.8 or later | 1.0.0 |
| [`run-research-desk`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/run-research-desk) | workflow | No runtime dependencies | 1.0.0 |
| [`build-scenarios-and-sensitivities`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/build-scenarios-and-sensitivities) | model | Python 3.8+ with openpyxl 3.1+ for generation | 1.0.1 |
| [`build-returns-model`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/build-returns-model) | model | Python 3.8+ with openpyxl 3.1+ for generation | 1.0.1 |
| [`build-earnings-model`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/build-earnings-model) | model | Python 3.8+ with openpyxl 3.1+ for generation | 1.0.1 |
| [`build-five-year-forecast`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/build-five-year-forecast) | model | Python 3.8+ with openpyxl 3.1+ for generation | 1.0.1 |
| [`build-portfolio-tracker`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/build-portfolio-tracker) | model | Python 3.8+ with openpyxl 3.1+ for generation | 1.0.1 |
| [`model-to-memo`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/model-to-memo) | model | Python 3.8+ with openpyxl 3.1+ for generation | 1.0.1 |
| [`annual-five-year-sector-model`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/annual-five-year-sector-model) | model | Python 3.8+ with openpyxl 3.1+ for generation | 1.0.1 |
<!-- skills:end -->

### Check a draft before you send it

`check-the-work` looks up each figure in your draft. Then it opens the source and checks that the figure measures what you say it measures.

The files for this question are in [`examples/lowes`](https://github.com/daniel-scrivner/investor-skills/tree/main/examples/lowes) of this repository. Ask:

```text
Use the check-the-work skill. A colleague put together this summary
of Lowe's year and I have to present from it on Monday. Please check
draft.md against the 10-K in the folder and tell me what I can't say.
```

From the answer:

> Do not rely on this draft. It has four outright errors, one of which reverses what actually happened, and two more that are seriously misleading.

Learn more: [the `check-the-work` page](https://www.danielscrivner.com/check-the-work/) or [the instructions and program of `check-the-work`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/check-the-work)

### Find out what an investor changed

`read-a-13f` compares two 13F filings by share count, and takes stock splits out first. A 13F is the list of US shares that a large fund reports each quarter.

The files for this question are in [`examples/akre`](https://github.com/daniel-scrivner/investor-skills/tree/main/examples/akre) of this repository. Ask:

```text
Use the read-a-13f skill. What did Akre Capital do at the end of 2025?
Did they really buy a lot more Brookfield? The two 13F tables are in
the folder.
```

From the answer:

> No, Akre Capital did not buy more Brookfield.

Learn more: [the `read-a-13f` page](https://www.danielscrivner.com/read-a-13f/) or [the instructions and program of `read-a-13f`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/read-a-13f)

### Ask a library about founders and investors

`danielscrivner` searches [danielscrivner.com](https://www.danielscrivner.com/): notes on books, company breakdowns, speeches, podcast transcripts, and the filings of 41 investors. It tells the AI to check each quote word for word, and to give you the link.

Ask:

```text
Find me three quotes about hiring from danielscrivner.com, with links.
```

One of the three quotes in the answer:

> "Before hiring anyone new, ask whether your existing staff can be assigned additional responsibilities."
>
> [5 Lessons on Frugality From Alan C. Greenberg's Memos](https://www.danielscrivner.com/5-lessons-on-frugality-and-common-sense-from-alan-c-greenbergs-famous-memos/)

Learn more: [the `danielscrivner` page](https://www.danielscrivner.com/ask-my-site/) or [the instructions and program of `danielscrivner`](https://github.com/daniel-scrivner/investor-skills/tree/main/skills/danielscrivner)

## Try a program without an AI

You can check the Carvana story yourself. You need Python 3.8 or later. After the download, you need no internet.

1. Download this repository:

   ```bash
   git clone https://github.com/daniel-scrivner/investor-skills.git
   ```

2. Open the folder:

   ```bash
   cd investor-skills
   ```

3. Compare the fund's two filings:

   ```bash
   python3 skills/read-a-13f/scripts/thirteenf.py file examples/carvana/cas-2026-03-31.xml examples/carvana/cas-2026-06-30.xml
   ```

The output includes these lines:

```text
[...]
    CARVANA CO CL A                  CL A             22,706,455 ->     22,559,570     -0.6%  78.9% now   about $9.7M
        SPLIT: 5-for-1 split on 2026-05-08. 4,541,291 shares as filed are 22,706,455 on the new count. The change shown is after this. https://stockanalysis.com/stocks/cvna/
[...]
```

The [`examples` folder](https://github.com/daniel-scrivner/investor-skills/tree/main/examples) has six questions, Lowe's and Akre included. Five come with all their files. For Tesla, you save one filing from the SEC. Two of the drafts have mistakes that we planted. Ask your question first: the README in that folder gives the answers away.

## How it works

1. You ask a question, and your AI app opens the skill that fits.
2. The skill tells the AI to run a small program on your files.
3. The program counts, compares, and looks up. The same files give the same output every time.
4. The AI opens the rows, then writes the answer. You can open the same rows.

## What the tests show

**Eight skills took the test, and one passed.** `read-a-13f` got 12 of 12, but we do not count it as passed, because [its test cases were not independent of the skill](https://github.com/daniel-scrivner/investor-skills/blob/main/docs/tests-and-limits.md#why-read-a-13f-does-not-count-as-passed).

Each skill competed with the same AI without the skill, on three cases. AI judges chose the better answer without knowing which was which.

| Skill | Version tested | Votes | False statements with the skill | False statements without it |
|---|---|---|---|---|
| `check-the-work` | 1.2.0 | 12 of 12. Passed. | 1, not serious | 6, of which 4 serious |
| `read-a-13f` | 1.3.0 | 12 of 12, but not a clean test. Not counted as passed. | 5, none serious | 16, of which 13 serious |

`danielscrivner` 1.0.0 answered 39 of 40 questions about danielscrivner.com correctly. The same AI with web search answered 32 of an earlier version of those questions, so do not compare the two scores directly.

The tests do not prove everything:

- AI wrote the answers, and AI judged them. No person compared them.
- The test ran only in Claude Code, with one model.
- The first versions scored lower. `check-the-work` 1.0 won 10 of 12 votes. `read-a-13f` 1.0 won 9 of 12 and missed the mark of 10.
- Each skill changed after its test. The [changelog](https://github.com/daniel-scrivner/investor-skills/blob/main/CHANGELOG.md) says how.

For the scores and the known limits, see [test results and limits](https://github.com/daniel-scrivner/investor-skills/blob/main/docs/tests-and-limits.md).

## Know the limits

- A skill makes some mistakes less likely. It does not make an AI right. Open the filing for each number that matters.
- The AI can skip the program. If a `check-the-work` answer does not end with a `Look-up:` line, ask for it.
- The program finds a figure in a source. It cannot tell whether it is the right figure.
- The list of stock splits ends on September 30, 2026, and does not hold every split.
- A 13F leaves out cash, short positions, and most foreign shares. It comes out up to 45 days after the quarter.
- Nobody has tried the skills on Windows.
- The skills tell you what a filing says. They do not tell you what to buy or sell.

## Know what leaves your computer

| Skill | What its program sends |
|---|---|
| `check-the-work` | Nothing. |
| `read-a-13f` | Nothing, if you give it the filings. Otherwise, a request to sec.gov with the email address that you give it. |
| `danielscrivner` | Requests for public pages of danielscrivner.com. It does not send your question. |

Your AI app sends what it reads to its own maker, as always. The `skills` installer is a separate tool that reports installs to skills.sh. To turn that off, set `DISABLE_TELEMETRY=1`.

For the details, see [privacy](https://github.com/daniel-scrivner/investor-skills/blob/main/docs/privacy.md).

## Read more from the library

These free pages go well with the skills:

- [Cliff Sosin's holdings in Q2 2026](https://www.danielscrivner.com/cliff-sosin-trades-and-holdings-q2-2026/): the quarter behind the Carvana story, line by line.
- [The 13F summary for Q3 2026](https://www.danielscrivner.com/13f-quarterly-summary-q3-2026/): ten investors cut Alphabet or stopped reporting it, and one raised it.
- [How to analyze a company](https://www.danielscrivner.com/take-it-apart/): eight questions on one page, with Hermès filled in. The guide comes by email.
- [How Hermès works as a business](https://www.danielscrivner.com/hermes-luxury-business-breakdown/): from a Paris saddlery in 1837 to €16 billion in revenue in 2025.

## Update or remove a skill

To update your skills, run this command:

```bash
npx skills update
```

To remove one, add its name:

```bash
npx skills remove read-a-13f
```

If you installed with `-g`, add `-g` to these commands too.

If you installed with the npm installer, use these commands instead:

```bash
npx investor-skills@latest update
npx investor-skills remove read-a-13f
```

If you installed with `--dir`, add the same `--dir` to these commands.

`npx skills update` does not find these copies. `npx skills remove -g` deletes them, together with any changes that you made.

If you installed the Claude Code plugin, run these commands to update it. Then start Claude Code again:

```bash
claude plugin marketplace update investor-skills
claude plugin update investor-skills@investor-skills
```

If you copied a folder yourself, replace it with the new folder. In the Claude app, delete the old skill. Then [upload the new one](#use-the-claude-app-without-a-terminal).

## Get help

If a number is wrong or a split is missing, [open an issue](https://github.com/daniel-scrivner/investor-skills/issues). Include the address of the filing and the row. To report a security problem in private, follow the [security policy](https://github.com/daniel-scrivner/investor-skills/blob/main/SECURITY.md). To change a skill, read the [contributing guide](https://github.com/daniel-scrivner/investor-skills/blob/main/CONTRIBUTING.md).

## License

[MIT](https://github.com/daniel-scrivner/investor-skills/blob/main/LICENSE). Copyright (c) 2026 Blackletter Capital LLC. The MIT license covers the instructions and the code. The words in `skills/danielscrivner/scripts/data` belong to their owners.

Made by [Daniel Scrivner](https://www.danielscrivner.com/about/).
