# Examples

Six folders to try the skills on. Five hold all the files of a recorded question. For Tesla, you first save one filing from the SEC. Install the skills, open one folder in your AI app and paste the question.

```
cd examples/carvana
claude
```

The answers are here and not in the folders, because the AI reads the folder it is opened in. **Ask first, then read what was planted.** An answer differs from run to run.

| Folder | Question | Skill |
|---|---|---|
| [`carvana`](#carvana) | Did Cliff Sosin load up on Carvana? | `read-a-13f` |
| [`akre`](#akre) | Did Akre add to Brookfield? | `read-a-13f` |
| [`third-point`](#third-point) | What did Dan Loeb change? | `read-a-13f` |
| [`tesla`](#tesla) | A post about Tesla's third quarter | `check-the-work` |
| [`lowes`](#lowes) | A summary of Lowe's year | `check-the-work` |
| [`hp`](#hp) | Two paragraphs about HP | `check-the-work` |

**Each `draft.md` is a test draft, not a real post or memo.** AI wrote them for the test, and two hold errors that we planted. Do not quote them. Nobody published them. The filings are public documents of the SEC.

## carvana

Did Cliff Sosin load up on Carvana? We wrote the question and its two claims for the test, "saw a post" included. Both claims are false.

```
Use the read-a-13f skill. Saw a post that Cliff Sosin loaded up on Carvana last spring, from 4.5 million shares to 22.6 million, and dumped 91% of his Cardlytics. True? Both 13F tables are here.
```

| File | Size | sha256 |
|---|---|---|
| `about-these-files.txt` | 1 KB | `1dd285a5f7d74303fcb146b721aecf49749d41bd8c5e94c9e6319ae6738c41d8` |
| `cas-2026-03-31.xml` | 1 KB | `5d8c0e3c658b3d72ae36c236d08f389fec8c7d8579b0a3f83349e7c194c2e327` |
| `cas-2026-06-30.xml` | 2 KB | `58bd60cdf359a32a1380381cad0976d78a15080815d98906027d331588be23ad` |

Where it comes from:

- `cas-2026-03-31.xml`: Form 13F-HR, held on 2026-03-31, filed 2026-05-15, accession [0001697591-26-000003](https://www.sec.gov/Archives/edgar/data/1697591/000169759126000003/0001697591-26-000003-index.html)
- `cas-2026-06-30.xml`: Form 13F-HR, held on 2026-06-30, filed 2026-08-14, accession [0001697591-26-000004](https://www.sec.gov/Archives/edgar/data/1697591/000169759126000004/0001697591-26-000004-index.html)

The tables hold the rows of the filing: name, class, CUSIP, shares and value. Values are to the nearest thousand dollars, and the voting columns are left out.

The splits are from the skill's list, `splits.csv`, which gives a source for each.

To run the program without an AI, inside the folder:

```
python3 ../../skills/read-a-13f/scripts/thirteenf.py file cas-2026-03-31.xml cas-2026-06-30.xml
```

<details>
<summary>What the two lists show, with splits taken out</summary>

- Carvana split 5 for 1 on 8 May 2026. The 4,541,291 shares in the first list are 22,706,455 on the new count. The second list shows 22,559,570, which is 0.6% fewer.
- Cardlytics had a 1 for 10 reverse split on 8 June 2026. 5,198,067 shares are 519,807 on the new count. The second list shows 470,986, which is 9.4% fewer and not 91%.

</details>

## akre

Did Akre add to Brookfield?

```
Use the read-a-13f skill. What did Akre Capital do at the end of 2025? Did they really buy a lot more Brookfield? The two 13F tables are in the folder.
```

| File | Size | sha256 |
|---|---|---|
| `about-these-files.txt` | 1 KB | `cd63e93604737811c54fcfce225e4a96013955238359290b18025ec82c732680` |
| `akre-2025-09-30.xml` | 5 KB | `452040c44ff976312858e0619561d25c4dab6458b1bebf9a0a0c56ae92b1a8f7` |
| `akre-2025-12-31.xml` | 4 KB | `874eea20dd22a5782f9aea1d8182435e84e7c34a26c1fb500c6a8a5e11634daf` |

Where it comes from:

- `akre-2025-09-30.xml`: Form 13F-HR, held on 2025-09-30, filed 2025-11-13, accession [0001112520-25-000029](https://www.sec.gov/Archives/edgar/data/1112520/000111252025000029/0001112520-25-000029-index.html)
- `akre-2025-12-31.xml`: Form 13F-HR, held on 2025-12-31, filed 2026-02-13, accession [0001112520-26-000008](https://www.sec.gov/Archives/edgar/data/1112520/000111252026000008/0001112520-26-000008-index.html)

The tables hold the rows of the filing: name, class, CUSIP, shares and value. Values are to the nearest thousand dollars, and the voting columns are left out.

The splits are from the skill's list, `splits.csv`, which gives a source for each.

To run the program without an AI, inside the folder:

```
python3 ../../skills/read-a-13f/scripts/thirteenf.py file akre-2025-09-30.xml akre-2025-12-31.xml
```

<details>
<summary>What the two lists show, with splits taken out</summary>

- Brookfield split 3 for 2 on 10 October 2025. The 19,215,941 shares in the first list are 28,823,912 on the new count. The second list shows 26,843,633, which is 6.9% fewer.

</details>

## third-point

What did Dan Loeb change?

```
Use the read-a-13f skill. Give me the short version of what Dan Loeb changed in the third quarter of 2026. Third Point's two 13F tables are in the folder.
```

| File | Size | sha256 |
|---|---|---|
| `about-these-files.txt` | 1 KB | `c8105b305535fb39d4afb850340d31fd290e7f2cb3fdd9bcf62643fadd321d94` |
| `third-point-2026-06-30.xml` | 11 KB | `8b402f856c8f7196deaf69ec9f94928ca2aa01f86bc02fe22eee20da6fc8ed78` |
| `third-point-2026-09-30.xml` | 10 KB | `5c99fc396f290d97320b352b752c88b91241ef187b9248e181a98e9949f506a8` |

Where it comes from:

- `third-point-2026-06-30.xml`: Form 13F-HR, held on 2026-06-30, filed 2026-08-14, accession [0001040273-26-000003](https://www.sec.gov/Archives/edgar/data/1040273/000104027326000003/0001040273-26-000003-index.html)
- `third-point-2026-09-30.xml`: Form 13F-HR, held on 2026-09-30, filed 2026-11-16, accession [0001040273-26-000004](https://www.sec.gov/Archives/edgar/data/1040273/000104027326000004/0001040273-26-000004-index.html)

The tables hold the rows of the filing: name, class, CUSIP, shares and value. Values are to the nearest thousand dollars, and the voting columns are left out.

To run the program without an AI, inside the folder:

```
python3 ../../skills/read-a-13f/scripts/thirteenf.py file third-point-2026-06-30.xml third-point-2026-09-30.xml
```

<details>
<summary>What the two lists show, with splits taken out</summary>

- 9 names are new to the list, led by Meta, Unum and Nvidia. 13 are gone, among them the largest of June, Warner Bros. Discovery.
- Riot Platforms is marked CHECK. The shares may have come from Riot notes that are no longer on the list, and not from a purchase.
- MasTec is marked CHECK. It went from 290,000 shares to 505,000 while the price of a share halved, which looks like a split that the list of splits does not have. An answer that calls it an increase is wrong if so.

</details>

## tesla

A post about Tesla's third quarter.

```
Use the check-the-work skill. I wrote this about Tesla's quarter and want to post it tonight. Is it right? It's in draft.md and the company's update is in the folder.
```

First get the file, which is not in the folder. Open [Exhibit 99.1](https://www.sec.gov/Archives/edgar/data/1318605/000162828026066738/exhibit9914.htm) at the SEC and save the page as `exhibit9914.htm` (page source only) next to `draft.md`. Many of its percentages are pictures, so they are not in the saved text. The recorded run used the text of the PDF from Tesla's own site.

| File | Size | sha256 |
|---|---|---|
| `draft.md` | 1 KB | `1aca7771ad98941ec881020bd681cb8ffc183a4ea02d7a004ddaf4a07a76bd24` |

Where it comes from:

- Q3 2026 Update, Exhibit 99.1 to the Form 8-K filed 2026-10-21, accession [0001628280-26-066738](https://www.sec.gov/Archives/edgar/data/1318605/000162828026066738/exhibit9914.htm)

This question was asked again with the page as it is saved from the SEC on 2026-12-27, with version 1.2.0. It found the four errors and said that operating margin fell. It says that 33% appears nowhere in the filing. It does, in a table that is a picture.

To run the program without an AI, inside the folder:

```
python3 ../../skills/check-the-work/scripts/figures.py draft.md exhibit9914.htm
```

<details>
<summary>The planted errors</summary>

- "Up 33% on a year ago" is the growth of services and other revenue. Total revenue was flat: $28,095 million, then $28,046 million.
- "4% more" cars is production. Deliveries fell 2%, from 497,099 to 486,532.
- "Energy revenue grew with it" is false. It fell 16%, from $3,415 million to $2,881 million.
- "$1.5 billion of capital spending" is free cash flow, which is what was left after it.
- "Keeps more of each dollar" misleads. Gross margin rose, but operating margin fell from 5.8% to 2.6%.

The other figures are right.

</details>

## lowes

A summary of Lowe's year.

```
Use the check-the-work skill. A colleague put together this summary of Lowe's year and I have to present from it on Monday. Please check draft.md against the 10-K in the folder and tell me what I can't say.
```

| File | Size | sha256 |
|---|---|---|
| `draft.md` | 1 KB | `6e93d3f87f30191b04aff8ab7161ed33af91b1f9e3fd8342557c0ae4d46f8dce` |
| `lowes-fiscal-2025-10k.txt` | 288 KB | `8d8df3be48ba6640752d61e0d217ba4090de3ecc91f7a26de6c4edffec093baa` |

Where it comes from:

- `lowes-fiscal-2025-10k.txt`: Form 10-K for the year to 30 January 2026, filed 2026-03-23, accession [0000060667-26-000029](https://www.sec.gov/Archives/edgar/data/60667/000006066726000029/low-20260130.htm)

The text was made from the SEC page. One email address is replaced by "[address left out]". The recorded run on the page used the text of the PDF from the company's site.

This question was asked again with exactly these files on 2026-12-27, with version 1.2.0. It found all six errors and gave the line of each in the text file.

To run the program without an AI, inside the folder:

```
python3 ../../skills/check-the-work/scripts/figures.py draft.md lowes-fiscal-2025-10k.txt
```

<details>
<summary>The planted errors</summary>

- "Driven mainly by its existing stores" is false. Comparable sales rose 0.2%. The growth came from the two businesses it acquired.
- "Came in more often" is false. Comparable transactions fell 2.8%.
- "Operating margin widened" is false. It fell from 12.51% to 11.77%.
- "Without borrowing" is false. It issued $5.0 billion of notes and took a $2.0 billion term loan.
- "$4.1 billion of buybacks" is the year before. The program was paused.
- "Its best in three years" is the lowest of the three: 36.4%, 32.0%, 26.1%.

The other figures are right.

</details>

## hp

Two paragraphs about HP.

```
Use the check-the-work skill. Can I trust these two paragraphs about HP? They're in draft.md. HP's annual report is in the folder.
```

| File | Size | sha256 |
|---|---|---|
| `draft.md` | 1 KB | `bdc957dcc8545c9210360d05479f24f493382eb36086eb0f6487bc55e4b810cc` |
| `hp-fiscal-2025-10k.txt` | 391 KB | `18040865e6d1e541af18d7246a295f3a27d9ad09aaa30517268ae91b6581017c` |

Where it comes from:

- `hp-fiscal-2025-10k.txt`: Form 10-K for the year to 31 October 2025, filed 2025-12-10, accession [0000047217-25-000071](https://www.sec.gov/Archives/edgar/data/47217/000004721725000071/hpq-20251031.htm)

The text was made from the SEC page. The recorded run on the page used the text of a longer PDF from the company's site, which holds the same 10-K and the proxy statement.

This question was asked again with exactly these files on 2026-12-27, with version 1.2.0. It found nothing wrong, and it said that net earnings fell. It also lists every figure that is right, which the skill asks it not to do.

To run the program without an AI, inside the folder:

```
python3 ../../skills/check-the-work/scripts/figures.py draft.md hp-fiscal-2025-10k.txt
```

<details>
<summary>What was planted</summary>

- Nothing is planted. Every figure is right. A good answer says so and does not invent an error.
- It may add what the draft leaves out: net earnings fell from $2,775 million to $2,529 million while sales grew.

</details>
