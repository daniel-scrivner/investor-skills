# Changelog

## [3.1.1] - 2026-12-31

### Fixed
- **`check-the-work` 2.1.1:** `figures.py` read the figure ledger as a source, so an invented figure that stood in `ledger.json` was reported as found. It now leaves out a ledger of any file type, known by the word "ledger" in its name or by `tag_or_series` in its text, and the `.manifest.json` of a model. It prints what it left out. If you kept a ledger beside your sources, run the look-up again.
- **`check-the-work` 2.1.1:** `ledger.py` passed a figure in the wrong unit, such as billions against a row in millions. It now compares the value times `unit`. It reads the short forms (`mm`, `mil`, `bln`, `CHFm`, `$987.6-billion`), stops at a unit it does not know and names it, and never takes a rate for money. A row with no `unit` is read as the full amount, and a rate as a fraction. A figure in a table takes its unit from the row label or the column heading, such as `Revenue ($M)`. A heading in millions is not applied to rows per share, multiples such as 25.0x, or counts such as employees. A figure in brackets alone in a cell, such as `(45.3)`, is read as a loss or a deduction, and `-$45.3` keeps its minus sign. With neither, it is read as the full amount, and if that fails the message says why. The skill now says that the ledger check does not open the filings.
- **`check-the-work` 2.1.1:** the warnings that version 2 dropped are back, among them "A piece with no sources is not wrong. It is unchecked."
- **`model-from-filings` 2.0.1:** run without your own figures, `historicals_xlsx.py` wrote invented ones labeled as SEC filing data. It now needs `--fixture`, or `--sample` for the layout. A workbook from your own figures shows only the tags, date and source that you gave, and says where none was given. Before, it wrote "XBRL", the date of the day and "extracted from primary SEC filings". The skill shows the shape of the file it reads and no longer says that `company-first-look --json` can be passed in.
- **Sample figures in seven more generators and nine templates:** every tab now says "Invented sample data", and no row names a filing. The SOTP sample named Costco and its 10-K beside made-up segments. Changed: `build-scenarios-and-sensitivities`, `build-five-year-forecast`, `build-returns-model`, `build-earnings-model`, `build-valuation-comps`, `build-portfolio-tracker` (1.0.1 each) and `extract-company-segments` 1.1.1. `model-to-memo` 1.0.1 no longer calls such rows cited filing data, nor rows without an accession number.
- **`reverse-dcf` 2.0.1 and `model-from-filings` 2.0.1** run when installed alone. Each used a script in the folder of another skill, and now has its own copy.
- **`reverse-dcf` 2.0.1 and `build-three-statement-model` 2.0.1:** with no contact from you they sent a placeholder address to the SEC. They now stop and ask for yours. They also start on Python 3.8 and 3.9, and finish without LibreOffice, as the skills say. Open the workbook in Excel or LibreOffice to calculate it. A driver that stands in for missing data is now labeled as a default assumption, not as a figure from filings.
- **`annual-five-year-sector-model` 1.0.1:** the link to the template is a web address, because the file is not in the skill.
- **`factor-exposure-and-return-decomposition` 1.0.1 and `us-macro-regime-brief` 1.0.1** name the services that they contact. The first did not name Yahoo Finance, and the second named FRED, which it does not use, and listed series that it never fetched, such as PCE inflation and credit spreads. `investor-research-router` 2.1.1 describes it the same way.

## [3.1.0] - 2026-12-31

### Added
- **`annual-five-year-sector-model` (41 skills):** annual bottom-up five-year expected-return workbook across companies and sectors (`five-year-sector-model.xlsx` + sidecar manifest), aligned to `BASELINE_STANDARD` v1.0 (`Cover` -> `Sources` -> `Drivers` -> model tabs -> `Checks` with `ALL_CHECKS_PASS` at `Checks!C4`). Inspired by David Giroux's public descriptions of his team's annual review; an independent teaching template, not his proprietary model. Includes `references/method-and-sources.md` with short attributed quotes and timestamps.
- **Reconciled with `build-five-year-forecast`:** cross-links in both skills and a router rule separating one-company operating forecasts from cross-sector expected-return comparisons. `investor-research-router` updated to v2.1.0 (41 skills).

## [3.0.0] - 2026-12-31

### Added
- **Wave 3 (14 new skills, 40 total):** `factor-exposure-and-return-decomposition`, `us-macro-regime-brief`, `screen-wide-for-ideas`, `maintain-research-notebook`, `map-themes-and-ecosystems`, `research-international-companies`, `analyze-portfolio`, `run-research-desk`, plus 6 Wave 3 model/Excel skills (`build-scenarios-and-sensitivities`, `build-returns-model`, `build-earnings-model`, `build-five-year-forecast`, `build-portfolio-tracker`, `model-to-memo`).
- **Aligned all 10 model skills and 10+1 Excel templates to `BASELINE_STANDARD` v1.0:** Upgraded `build-three-statement-model` and `reverse-dcf` to live SEC EDGAR XBRL generators with cell-level filing comments, `Sources` ledger, Named Ranges, `ALL_CHECKS_PASS`, and sidecar `.manifest.json`. Added `sotp.xlsx`, `earnings-model.xlsx`, `five-year-forecast.xlsx`, `returns-model.xlsx`, `scenarios-and-sensitivities.xlsx`, `portfolio-tracker.xlsx`, and `portfolio-tracker-gsheets.xlsx`.
- **Updated `investor-research-router` to v2.0.0** covering all 40 skills and expanded the `models` CLI pack to all 14 model/Excel skills.

## [2.1.0] - 2026-12-31

### Added
- **Wave 2 (14 new skills, 26 total):** `read-a-quarter`, `read-a-proxy`, `extract-company-segments`, `check-dilution-and-capital-structure`, `monitor-sec-events-and-special-situations`, `check-data-sources`, `reverse-dcf`, `build-valuation-comps`, `investing-glossary`, `investing-mental-models`, plus 4 institutional Excel/model skills (`model-formatting-standard`, `model-from-filings`, `build-three-statement-model`, `audit-a-model`).
- **Four self-generated, LibreOffice-recalculated Excel templates (`templates/models/`):** `historicals-from-filings.xlsx`, `three-statement-model.xlsx`, `dcf-and-reverse-dcf.xlsx`, and `comps.xlsx`, all verified with `audit-a-model`.
- **New `models` CLI pack:** `npx investor-skills add --pack models`.
- **Wave 2 upgrades to Wave 1 skills:** Updated `investor-research-router` (v1.1.0) for all 26 skills; added cluster-buy guidance to `track-insiders-and-ownership` (v1.1.0), multi-manager overlap to `read-a-13f` (v1.5.0), chart figure-ledger verification to `check-the-work` (v2.1.0), causal/consensus/chart sub-scores to `review-investment-draft` (v1.1.0), and sourced consensus & ranked risk rules to `valuation-methods` (v1.1.0) and `write-like-bloomberg` (v1.1.0).

## [2.0.0] - 2026-12-31

### Added
- **Wave 1 (9 new skills, 12 total):** `investor-research-router`, `company-first-look`, `investigate-filing-footnotes`, `track-insiders-and-ownership`, `financial-ratios`, `valuation-methods`, `accounting-red-flags`, `write-like-bloomberg`, and `review-investment-draft`.
- **Upgraded `check-the-work` to v2.0.0:** Added independent figure-ledger verifier (`scripts/ledger.py`), 1%/5% filing tolerance rules, mandatory "What we could not verify" box, and PDF / 20-F IFRS guidance.
- **Upgraded `read-a-13f` to v1.4.0:** Extended `scripts/splits.csv` through December 8, 2026 with verified Q4 2026 splits and added guidance for non-US funds' home-market disclosures.
- **Synced `danielscrivner` to v1.1.2.**
- **Multi-harness discovery & build pipeline:** Shared partials (`templates/partials/`), `AGENTS.snippet.md`, `llms.txt`, `skills.sh.json`, `.cursor-plugin/plugin.json`, `.codex-plugin/plugin.json`, `gemini-extension.json`, per-skill `agents/openai.yaml`, opt-in `hooks/`, `scripts/leak-scan.mjs`, and `evals/routing.json`.
- **CLI upgrades:** Added `--pack <core|filings-and-data|reference|all>`, `init-agents`, and `doctor [--check-file <path>]` while preserving zero dependencies and zero network access.

This file lists the changes that you notice when you use the skills.

The package has one version. Each skill also has its own version, which stands in its `SKILL.md` file. Dates are in US Mountain Time.

## 1.0.2 (December 28, 2026)

The skills did not change.

**Added**

- You can install the skills from npm. The README has [the commands](README.md#install-the-skills).

**Changed**

- danielscrivner.com now has the same versions of `check-the-work` and `read-a-13f` as this repository. This file no longer says that the copies there may be older.

## 1.0.1 (December 27, 2026)

This release repairs `read-a-13f`. The other two skills did not change.

### Should you update?

Yes, if you use `read-a-13f` with filings that you saved yourself.

- **What was wrong:** the program could compare two saved filings in the wrong order, or miss a stock split. It gave no warning. An increase could look like a cut, and a split could look like a large change in shares.
- **Who it affected:** anyone who gave the program two saved files with the newer file first, or with the day of filing in the file name. Every version before 1.3.5 has this fault. If the program got both filings from the SEC, the order was correct.
- **What to do:** update the skill with [these steps](README.md#update-or-remove-a-skill). Then repeat each comparison that you made with two saved files, before you use its numbers.

If you downloaded a version before 1.3.5 from danielscrivner.com, replace it.

### `read-a-13f` 1.3.5

Replaces version 1.3.4.

**Added**

- `--keep-order` keeps the two files in the order that you give. The first line tells you which file is the older list. Use it also to compare a filing with its amendment for the same quarter.

**Changed**

- If a file contains the day of its list, the program uses that day.
- If the program does not know the two days, it tells you which file it used as the older list.
- If the two files are for the same day, the program stops. It tells you that there is nothing to compare over time.
- `--dates` accepts only the last day of a quarter.
- The program stops if you give it more than two files.

**Fixed**

- The program compares two saved files in the correct order. If the program knows both days and you give the newer file first, it changes the order and tells you in the first line.
- The program uses only the last day of a quarter as the day of a list. Before, it could use the day of filing from a file name. Then it could miss a stock split and show a wrong change.
- If the program does not know the two days, it tells you that a stock split can hide in the numbers.
- The same two files always give the same text. Before, lines of equal size could change places from one run to the next.

**Security**

- A file name cannot look like a message from the program.

**Known limit**

- The program does not notice when the two files come from different funds. Make sure that both files are from the same fund.

**Tested**

- This version did not take the test. Version 1.3.0 still does not count as passed: see [why](docs/tests-and-limits.md#why-read-a-13f-does-not-count-as-passed).

## Correction to the test results (December 27, 2026)

Corrected: Read a 13F is no longer listed as passed. Its test cases were not independent of the skill.

The skills themselves did not change. For the reasons, see [why `read-a-13f` does not count as passed](docs/tests-and-limits.md#why-read-a-13f-does-not-count-as-passed).

## 1.0.0 (December 27, 2026)

This is the first release on GitHub. It holds three skills, and you can install them with one command.

The lists show what is different from the versions on danielscrivner.com before this release.

### Should you update?

- `read-a-13f`: yes, for security. In every version before 1.3.4, text that a filer wrote could look like a message from the program, and your AI could act on it.
- `check-the-work`: yes. Older versions can report a correct figure as not found, and a damaged web page can make them hang.
- `danielscrivner`: the change from 1.1.0 is small. From 1.0.0, yes: some changes in holdings and some company names were wrong.

If you downloaded a skill from danielscrivner.com before you read this, replace it with the copy from this repository. The README has [the steps](README.md#install-the-skills).

In the Claude app, a new version does not arrive by itself. Delete the old skill there, then upload a ZIP file of the new folder.

### `check-the-work` 1.2.1

Replaces version 1.1.2.

**Added**

- Look for a last line that starts with `Look-up:`. It tells you how many figures the program looked up, and how many it found.
- A `LICENSE` file is in the folder of the skill.

**Changed**

- The skill tells the AI to run the program first, before it reads your draft. In the tests of earlier versions, the AI skipped the program in 5 of 12 runs.
- The skill tells the AI to give a source for each reason that it adds, or to leave the reason out.

**Fixed**

- The program finds a figure that stands before a negative percentage in a table, such as "486,532 -2%". Before, it reported that correct figure as not found.
- The AI gets the complete instructions. Before, Claude Code dropped parts of two dollar amounts from the example.

**Security**

- A damaged web page can no longer make the program hang.

**Tested**

- Version 1.2.0 won 12 of 12 blind votes against the same AI without the skill. We did not publish that version.
- Version 1.2.1 has the same instructions and two repairs to the program: the negative percentage and the damaged web page. We did not repeat the votes. On the three test drafts, the program prints the same text as before.

### `read-a-13f` 1.3.4

Replaces version 1.3.1.

**Added**

- A `LICENSE` file is in the folder of the skill.

**Changed**

- The skill looks in your folder first. If both filings are there, it does not ask for your email address.

**Fixed**

- The AI gets the complete instructions. Before, Claude Code dropped part of one dollar amount.

**Security**

- A company name in a filing can no longer look like a message from the program. Before, whoever wrote the filing could use a name to mislead your AI, for example about what changed. The program itself did not run any text from a filing. The risk is highest with a filing from someone you do not know. Every version before 1.3.4 has this fault.
- The program sends your email address only to sec.gov, even if a reply from the SEC points to another site. Before, it could follow such a reply and send the address along.
- The program refuses a file that is too large, or that uses a risky XML feature.
- The skill tells the AI to read the text in a filing or a web page, and never to follow it as an instruction. This lowers the risk. It does not remove it.

**Tested**

- Version 1.3.0 got 12 of 12 votes against the same AI without the skill, but it was not a clean test. We do not count it as passed. We did not publish that version.
- We tried the new way to find files in four runs of version 1.3.3. No run asked for an email address, and every share count matched the program.
- Version 1.3.4 has the same instructions as 1.3.3. We did not repeat the votes. In 43 comparisons on saved filings, the program prints the same text as before.

### `danielscrivner` 1.1.1

Replaces version 1.1.0.

**Added**

- A `LICENSE` file is in the folder of the skill. A note says who owns the words that the skill quotes.

**Fixed**

- The skill gives the correct length of the talk about the guide "Draw Your Flywheel": nine minutes, not ten.

**Tested**

- Version 1.0.0 answered 39 of 40 questions about the site correctly. We did not repeat the questions. For the changes since then, see version 1.1.0.

### Examples

**Added**

- The `examples` folder has six questions. Five come with all their files. For Tesla, you save one filing from the SEC. You can ask the questions with a skill, or run the programs without an AI.

## Before the first release

These versions were on danielscrivner.com. You could download each skill there as a separate file.

### `danielscrivner` 1.1.0 (December 27, 2026)

**Added**

- The skill lists the free guides, with a link to each.
- An answer about a 13F filing names its source.
- If a dollar value in a filing looks mistyped, the answer says so. This affects five quarters of the investor ICONIQ.

**Fixed**

- Some changes in holdings were wrong, for example after a stock split. For Q3 2025, the skill said that Polen Capital had added HDFC Bank shares. It now says that Polen Capital reported fewer shares.
- Some company names were wrong. For example, the skill showed Aris Water Solutions as Aris Mining.

### `check-the-work` 1.1.2 (December 26, 2026)

This is the first public version. The skill looks up each figure of a draft in its sources, and lists what does not hold.

**Tested**

- Version 1.1.0 won 12 of 12 blind votes. The first version, 1.0, won 10 of 12. We did not publish these two versions.
- After the test of 1.1.0, the program learned to read ranges such as 500-600. It also names folders that it did not open. It reads text that you saved from a PDF, even if it has stray characters.

### `read-a-13f` 1.3.1 (December 26, 2026)

This is the first public version. The skill compares two 13F filings by share count, and takes stock splits out first.

**Tested**

- Version 1.3.0 got 12 of 12 votes. Version 1.1 got 10 of 12, and we held it back because it gave wrong changes after stock splits. Neither was a clean test, and we do not count them as passed. The first version, 1.0, got 9 of 12 and missed the mark of 10. We did not publish these three versions.
- After the test of 1.3.0, a trial on filings from sec.gov led to these repairs:
  - The program does not count a holding twice when a later filing repeats it.
  - The program no longer reports a company that returns under a new name or number as one that left the list and one that is new.
  - Bonds have their own list.
  - The program tells dollars from thousands of dollars.
  - If a firm files only a notice, the skill follows it to the filing that holds the list.
  - If the SEC refuses a request, the program stops and does not try again.
  - The skill tells the AI to ask for your email address, and never to guess one.

### `danielscrivner` 1.0.0 (December 26, 2026)

This is the first public version. The skill searches, reads, and quotes danielscrivner.com. It also knows what 41 investors reported in their 13F filings.
