# Test results and limits

This page gives the scores and the known limits of the three skills. For a short version, see [What the tests show](../README.md#what-the-tests-show) in the README.

## How the filing skills were tested

Each case is one question with its files. The same AI, Claude Sonnet, answered it with the skill and without it, two times each. Claude Opus judged the answers. Two judges read each pair, in opposite orders, and did not know which answer came from the skill.

Three cases give 12 votes. A skill had to win 10 votes to pass, and two of the three cases. It also had to make no more serious errors than the same AI without it. We wrote the rules before the first run.

Eight skills took the test, and two passed. `check-the-work` and `read-a-13f` are the two.

`danielscrivner` had a different test: 40 questions about danielscrivner.com. Version 1.0.0 answered 39 correctly. The same AI with web search answered 32 of an earlier version of those questions, so do not compare the two scores directly.

## Votes for each version

Each new test used new cases.

| Skill and version | Votes won | Facts right, with the skill | Facts right, without it | False statements, with the skill | False statements, without it |
|---|---|---|---|---|---|
| `check-the-work` 1.0 | 10 of 12 | 35 of 40 | 33 of 40 | 2, both serious | 4, of which 2 serious |
| `check-the-work` 1.1.0 | 12 of 12 | 29 of 30 | 26 of 30 | 6, none serious | 3, of which 2 serious |
| `check-the-work` 1.2.0 | 12 of 12 | 23 of 24 | 15 of 24 | 1, not serious | 6, of which 4 serious |
| `read-a-13f` 1.0 | 9 of 12, missed | 13 of 16 | 10 of 16 | 5, of which 1 serious | 6, all serious |
| `read-a-13f` 1.1 | 10 of 12 | 19 of 26 | 7 of 26 | 14, of which 6 serious | 27, of which 20 serious |
| `read-a-13f` 1.3.0 | 12 of 12 | 26 of 28 | 12 of 28 | 5, none serious | 16, of which 13 serious |

The versions in this repository are newer. The [changelog](../CHANGELOG.md) lists what changed after each test.

## What the votes do not show

- No person judged the answers.
- Claude Sonnet wrote every answer. No other model took the test.
- All runs were in Claude Code on a Mac. In other apps, we tried only the install. The automatic tests of the programs also pass on Ubuntu.
- Eight of the 12 votes for `check-the-work` 1.1.0 were close, and four of the 12 for 1.2.0.
- The list of splits comes from the filings of 41 investors. The test cases for `read-a-13f` 1.3.0 come from the same 41 investors.

## Known faults in the Carvana answer

The README quotes one line of this answer. We recorded it on December 26, 2026, with Claude Sonnet 4.6 and `read-a-13f` 1.3.0. The answer is right about both claims, and it still has faults:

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

## Limits of `danielscrivner`

- **It searches a copy.** The index and the filing data came with the skill. It reads the pages themselves from the live site.
- **It can guess from a title.** In tests, an answer sometimes said what a piece was about without reading it.
- **It helps least with general questions.** If a question named no source, its answers were level with the answers of the AI alone.
- **A mistake can still slip through.** We compared the 13F figures with the SEC's files in December 2026. Open the filing for a figure that matters.
- **The web comparison is older than the skill.** The AI with web search answered an earlier version of the 40 questions. One of its misses came from a page of the site that had wrong figures then.
