# Privacy and Network Policy

**Zero telemetry.** `investor-skills` collects no analytics, sends no usage pings, phone-home requests, or crash reports, and includes zero third-party npm dependencies.

## Installer (`cli/`)

The `npx investor-skills` CLI uses only Node.js built-in filesystem and path modules (`node:fs`, `node:path`, `node:os`). It never opens a network connection, never spawns child processes, and runs no `install` or `postinstall` lifecycle scripts.

## Per-Skill Network Behavior (v2.1.0)

| Skill | Network endpoints contacted | Local files written |
|---|---|---|
| `investor-research-router` | None (offline Markdown) | None |
| `company-first-look` | `sec.gov`, `data.sec.gov` (with user-supplied `User-Agent`) | None (stdout only) |
| `investigate-filing-footnotes` | `sec.gov`, `data.sec.gov` (with user-supplied `User-Agent`) | None (stdout only) |
| `track-insiders-and-ownership` | `sec.gov`, `data.sec.gov` (with user-supplied `User-Agent`) | None (stdout only) |
| `read-a-13f` | `sec.gov`, `data.sec.gov` (none when run on local `.xml` files) | Optional `~/.config/investor-skills/sec-contact` only after explicit `--contact` |
| `financial-ratios` | None (offline Markdown) | None |
| `valuation-methods` | None (offline Markdown) | None |
| `accounting-red-flags` | None (offline Markdown) | None |
| `write-like-bloomberg` | None (offline Markdown) | None |
| `check-the-work` | None (offline Python) | None |
| `review-investment-draft` | None (offline Markdown) | None |
| `danielscrivner` | `www.danielscrivner.com` (falls back to bundled offline data) | None |
| `read-a-proxy` | `sec.gov`, `data.sec.gov` (with user-supplied `User-Agent`) | None (stdout only) |
| `extract-company-segments` | `sec.gov`, `data.sec.gov` (with user-supplied `User-Agent`) | None (stdout only) |
| `check-dilution-and-capital-structure` | `sec.gov`, `data.sec.gov` (with user-supplied `User-Agent`) | None (stdout only) |
| `monitor-sec-events-and-special-situations` | `sec.gov`, `data.sec.gov`, `efts.sec.gov` (with user-supplied `User-Agent`) | None (stdout only) |
| `read-a-quarter`, `check-data-sources`, `investing-glossary`, `investing-mental-models`, `model-formatting-standard` | None (offline Markdown) | None |
| `model-from-filings`, `build-three-statement-model`, `reverse-dcf`, `build-valuation-comps`, `audit-a-model` | None (offline Python / optional `openpyxl`) | User-specified `.xlsx` output path only |

## SEC Contact Privacy

SEC EDGAR requires a descriptive `User-Agent` header (`Name you@example.com`). Supply it via `--user-agent` or `SEC_USER_AGENT`. For `read-a-13f`, `--contact` stores your email locally at `~/.config/investor-skills/sec-contact` and `--forget` deletes it. Your contact is sent only to `sec.gov` and `data.sec.gov`.
