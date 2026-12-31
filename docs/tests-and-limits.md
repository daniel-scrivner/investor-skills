# Test results and limits

## v3.1.1 (repairs, 41 skills, December 31, 2026)

- **New tests (`tests/v311.test.mjs`):** 17, one or more for each repair in the [changelog](../CHANGELOG.md). Each failed before its repair and passes on 3.1.1. The whole suite is 61 tests, and all pass.
- **No live requests:** the programs that read SEC data ran on made-up company facts in the SEC's format. Yahoo Finance and the macro services were not called.
- **Templates:** only labels changed in the nine sample workbooks. The calculated values are those of 3.1.0, and the workbooks were not calculated again.

## v3.1.0 (annual-five-year-sector-model, 41 skills, December 31, 2026)

- Added `annual-five-year-sector-model` and `templates/models/five-year-sector-model.xlsx` (+ manifest), LibreOffice-recalculated with `ALL_CHECKS_PASS = TRUE` (9 of 9) and `audit_model.py` PASS (0 critical, 0 warnings).
- EXAMPLE data only in the shipped template; utility FCF-basis IRRs are negative in the example (illustrative).

## v3.0.0 (Wave 3 — Complete 40-Skill Catalog + BASELINE_STANDARD v1.0, December 31, 2026)

- **Complete 40-skill catalog:** Added all 14 Wave 3 skills (8 core research/macro/factor/portfolio/notebook/desk skills + 6 institutional Excel/model skills). `drafts/` is now empty.
- **`BASELINE_STANDARD.md` v1.0 alignment:** All 10 model skills and all 10 shipped templates (plus the Google Sheets `GOOGLEFINANCE` copy = 11 `.xlsx` files in `templates/models/`) follow `BASELINE_STANDARD` v1.0 (Arial 10pt, `#1F4E79` navy / `#D9E1F2` slate / `#F2F2F2` grey, `Cover` -> `Sources` -> `Drivers` -> Statements -> `Checks` with `ALL_CHECKS_PASS`, Named Ranges, sidecar `.manifest.json`, zero circularity, formula-only sensitivity grids).
- **Live SEC XBRL 3-statement & DCF/Reverse-DCF generators:** Upgraded `build-three-statement-model` and `reverse-dcf` with full cell-level SEC EDGAR XBRL citations (75 citations on COST 3-statement, 40 citations on COST DCF/Reverse DCF, `bs_max_err_m = 0`, `ALL_CHECKS_PASS = TRUE`).
- **Verification:** `check: ok`, `leak-scan: clean`, all unit tests pass, all 11 Excel templates pass `audit-a-model` with 0 critical errors, routing eval >= 90% across all 40 skills, Codex CLI cross-model review completed.

## v2.1.0 (Wave 2 — 26 Skills Including Institutional Excel Models, December 31, 2026)

- **Catalog expansion:** Added 14 new skills (10 core research + 4 institutional Excel model skills) and upgraded 7 Wave 1 skills, bringing the catalog to 26 skills with the new `models` pack.
- **Excel model templates & LibreOffice verification:** Generated and recalculated all 4 templates (`templates/models/historicals-from-filings.xlsx`, `three-statement-model.xlsx`, `dcf-and-reverse-dcf.xlsx`, `comps.xlsx`) via LibreOffice headless; every workbook passes `audit-a-model` with 0 critical errors and `0.00` balance-sheet checks.
- **Live SEC EDGAR smoke tests:** Verified `proxy_fetch.py`, `segments_extract.py`, `dilution_check.py`, and `sec_events.py` against live SEC EDGAR filings.
- **Repo invariants, leak scan, unit tests & routing eval:** All checks pass across all 26 skills (>= 90% top-1 routing accuracy).

## v2.0.0 (Wave 1 — 12 Skills, December 31, 2026)

- **Repo & manifest invariants (`npm run check`):** All 12 skills pass frontmatter, quoted version, MIT `LICENSE`, description length (<= 320 chars), catalog budget (<= 9,600 chars), zero `$<digit>`, zero load-time `!`cmd``, partial injection drift, orphan-reference, and multi-harness manifest sync checks.
- **Public leak scan (`npm run leak-scan`):** Clean across all public files.
- **CLI security & unit tests (`tests/cli.test.mjs` + `tests/wave1.test.mjs`):** Pure filesystem CLI invariant verified (zero network, zero child processes, zero eval/dynamic import); `--pack`, `init-agents`, and `doctor` verified.
- **Offline script & figure-ledger tests:** Verified `first_look.py`, `insiders.py`, `footnotes_drift.py`, `ledger.py`, `figures.py`, `thirteenf.py`, and `ds.mjs`.
- **Routing eval (`npm run eval-routing`):** 64-case deterministic routing suite across all 12 skills, near-misses, negatives, and multi-skill workflows (>= 90% top-1 accuracy).
- **Live SEC EDGAR smoke & unseen-issuer verification:** Verified against Costco (`COST`) plus 3 unseen issuers (including a Form 20-F foreign filer and a non-December fiscal year-end filer), plus `read-a-13f` unseen-filing retest and `check-the-work` PDF/20-F ledger checks.

This page gives the scores and the known limits of the three skills. For a short version, see [What the tests show](../README.md#what-the-tests-show) in the README.

## How the filing skills were tested

Each case is one question with its files. The same AI, Claude Sonnet, answered it with the skill and without it, two times each. Claude Opus judged the answers. Two judges read each pair, in opposite orders, and did not know which answer came from the skill.

Three cases give 12 votes. A skill had to win 10 votes to pass, and two of the three cases. It also had to make no more serious errors than the same AI without it. We wrote the rules before the first run.

Eight skills took the test, and one passed.

- `check-the-work`: 12 of 12, on cases its skill had never touched. Passed.
- `read-a-13f`: 12 of 12, but not a clean test. Not counted as passed.

`danielscrivner` had a different test: 40 questions about danielscrivner.com. Version 1.0.0 answered 39 correctly. The same AI with web search answered 32 of an earlier version of those questions, so do not compare the two scores directly.

## Why `read-a-13f` does not count as passed

`read-a-13f` got 12 of 12. We don't count it as passed. Its list of stock splits already held the splits that decided two of the three cases, and we had repaired its program on filings used in the test. Its one count on cases it had never touched got 9 of 12, one short of the mark. It needs a new test on new filings.

We found this on December 27, 2026, when we compared each tested version with its cases. This is what we found for each case:

| Version | Case | Votes | What we found |
|---|---|---|---|
| 1.0 | Egerton, Amphenol | 4 of 4 | Clean. |
| 1.0 | Tepper, Apple | 2 of 4 | Clean. |
| 1.0 | Spier, no changes | 3 of 4 | Clean. |
| 1.1 | Coleman, software shares | 2 of 4 | Not clean. We repaired the split check after we saw these filings. |
| 1.1 | Aschenbrenner, smaller fund | 4 of 4 | Not clean. We finished the version after we saw the output for these filings. |
| 1.1 | Druckenmiller | 4 of 4 | Not clean. We repaired the program for renamed shares because of this case. |
| 1.3.0 | Sosin, Carvana | 4 of 4 | Not clean. The list held both splits that decide the case, and we had repaired the program on these filings. |
| 1.3.0 | Akre, Brookfield | 4 of 4 | Not clean. The list held the split that decides the case. |
| 1.3.0 | Loeb, third quarter | 4 of 4 | Not clean. We changed the rule for split warnings after a check that included these filings. |

For `check-the-work`, we found nothing from its nine cases in the tested versions. Its three results stand.

This comparison finds names, figures, phrases, and recorded changes. It cannot show what the author had in mind. The same author wrote the skills and the cases.

## Votes for each version

The votes are as the judges gave them. In a clean test, the skill had never touched the cases.

| Skill and version | Votes | Clean test | Facts right, with the skill | Facts right, without it | False statements, with the skill | False statements, without it |
|---|---|---|---|---|---|---|
| `check-the-work` 1.0 | 10 of 12 | Yes | 35 of 40 | 33 of 40 | 2, both serious | 4, of which 2 serious |
| `check-the-work` 1.1.0 | 12 of 12 | Yes | 29 of 30 | 26 of 30 | 6, none serious | 3, of which 2 serious |
| `check-the-work` 1.2.0 | 12 of 12 | Yes | 23 of 24 | 15 of 24 | 1, not serious | 6, of which 4 serious |
| `read-a-13f` 1.0 | 9 of 12, missed | Yes | 13 of 16 | 10 of 16 | 5, of which 1 serious | 6, all serious |
| `read-a-13f` 1.1 | 10 of 12, not counted as passed | No | 19 of 26 | 7 of 26 | 14, of which 6 serious | 27, of which 20 serious |
| `read-a-13f` 1.3.0 | 12 of 12, not counted as passed | No | 26 of 28 | 12 of 28 | 5, none serious | 16, of which 13 serious |

The versions in this repository are newer. The [changelog](../CHANGELOG.md) lists what changed after each test.

## What the votes do not show

- No person judged the answers.
- Claude Sonnet wrote every answer. No other model took the test.
- All runs were in Claude Code on a Mac. In other apps, we tried only the install. The automatic tests of the programs also pass on Ubuntu.
- Eight of the 12 votes for `check-the-work` 1.1.0 were close, and four of the 12 for 1.2.0.
- The list of splits comes from the filings of 41 investors. The test cases for `read-a-13f` 1.3.0 come from the same 41 investors.

## Known faults in the Carvana answer

The README quotes one line of this answer. We recorded it on December 26, 2026, with Claude Sonnet 4.6 and `read-a-13f` 1.3.0. This is one of the cases that were not clean: the skill's list already held both splits. The answer is right about both claims, and it still has faults:

- It opens with working notes. The skill tells the AI to leave them out.
- It says that the fund "exited" Capital One. A filing shows what a fund held on one day. It does not show a trade.
- It says that no other split explains the fall in Cardlytics. It looked only in the list of the skill.

The two filings are for [March 31, 2026](https://www.sec.gov/Archives/edgar/data/1697591/000169759126000003/0001697591-26-000003-index.html) and [June 30, 2026](https://www.sec.gov/Archives/edgar/data/1697591/000169759126000004/0001697591-26-000004-index.html). The example files hold their rows, with values to the nearest thousand dollars.

## Limits of `check-the-work`

- **The AI can skip the program.** It did so in 5 of the 12 runs with versions 1.0 and 1.1.0. It ran the program in all six runs with version 1.2.0.
- **The program matches figures, not meaning.** It can match a right figure to a wrong row. Open the row.
- **It can miss a mistake that has right figures.** In one of two runs, it did not mark the claim that Chipotle "keeps more of every dollar it sells". That claim was false.
- **The AI without the skill finds most wrong numbers too.** In the last test, the skill found 11 of 12 planted mistakes. The AI without it found 9.
- **It can name a wrong page.** The six false statements of version 1.1.0 were page numbers. Search for the words instead.
- **It misses some table layouts.** If a table prints a percentage without a percent sign, the program can report it as not found.
- **It is slower.** In the last test, an answer took 160 seconds on average, and 77 seconds without the skill.
- **It does not read PDF files.** Save the filing as text or as a web page.

## Limits of `read-a-13f`

- **The list of splits ends on September 30, 2026.** It does not hold every split. If a change looks like a missing split, the program prints `CHECK`.
- **A 13F leaves things out.** It has no cash, no short positions, and no private companies. It leaves out most foreign shares. It comes out up to 45 days after the quarter.
- **Two lists do not show a trade.** Shares can also move to another account or to a client.
- **A 13F shows an option at the value of the shares it covers.** The filing gives no price paid, strike, or end date.
- **It does not notice two different funds.** If you give it lists from two funds, it compares them and gives no warning. Check the name of the fund on both cover pages.

## Limits of `danielscrivner`

- **It searches a copy.** The index and the filing data came with the skill. It reads the pages themselves from the live site.
- **It can guess from a title.** In tests, an answer sometimes said what a piece was about without reading it.
- **It helps least with general questions.** If a question named no source, its answers were level with the answers of the AI alone.
- **A mistake can still slip through.** We compared the 13F figures with the SEC's files in December 2026. Open the filing for a figure that matters.
- **The web comparison is older than the skill.** The AI with web search answered an earlier version of the 40 questions. One of its misses came from a page of the site that had wrong figures then.
