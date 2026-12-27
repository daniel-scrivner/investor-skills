# Changes

The package has one version. Each skill has its own, in its `SKILL.md`.

## 1.0.0, 27 December 2026

First release.

- `check-the-work` 1.2.1. The program now runs first, and the answer ends with the line it prints. Version 1.2.0 was counted on three new drafts: 12 of 12 votes. Two faults in the program were repaired after the count. In a table row such as "486,532 -2%" it read the two figures as a range, and listed a correct figure as not found. And a broken web page with many open tags could hang it. On the three counted drafts it prints exactly what it printed in the count, so it was not counted again.
- `read-a-13f` 1.3.4. Version 1.3.0 is the one that was counted. 1.3.3 was tried four times and not counted again. 1.3.4 is a security repair: a name in a filing could be written to look like a line from the program, and now stays one plain line. The program also refuses files that declare entities, and sends your contact to sec.gov only, even if an answer points elsewhere. On every saved filing it prints the same as before. Other changes since 1.3.0: it looks in the folder before it asks for an email, it treats text inside a filing as something to read and never as an instruction, repairs after a run on the SEC's own files (finding filings, lists in thousands of dollars, bonds, renamed companies, later corrections), it asks for the SEC contact and waits, amounts written in words, and a license file.
- `danielscrivner` 1.1.1. The 40 questions were asked of the version before 1.1.0. Since then: corrected filing figures, and a line on who owns the words in `scripts/data`.
- An installer, in `cli/`.
