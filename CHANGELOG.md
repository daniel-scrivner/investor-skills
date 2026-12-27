# Changelog

This file lists the changes that you notice when you use the skills.

The package has one version. Each skill also has its own version, which stands in its `SKILL.md` file. Dates are in US Mountain Time.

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

If you downloaded a skill from danielscrivner.com before you read this, replace it with the copy from this repository. The copies on danielscrivner.com may still be older. Use the ones here. The README has [the steps](README.md#install-the-skills).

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
