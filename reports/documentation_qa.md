# Documentation Quality Assurance Report

**Project** — Crude, Rupee and Nifty Correlation Dashboard  
**Review date** — 25 December 2026  
**Scope** — README, methodology notes, the one-page insight brief and the reports in the current project folder

> **Review result.** All 413 relative links across 11 Markdown files resolved. The [CSV data dictionary](../docs/data_dictionary.csv) contains 71 entries, and every file reference or filename pattern matched an existing project file.

## 1. Current document inventory

The [saved QA CSV](documentation_qa.csv) records an earlier packaging check. It predates several Markdown additions and still lists the former presentation notes. The figures below come from a fresh check of the working project. The CSV remains available as the earlier record.

| Document | Local link occurrences | Missing targets | Result |
|---|---:|---:|---|
| [docs/AI_usage.md](../docs/AI_usage.md) | 31 | 0 | Pass |
| [docs/analysis.md](../docs/analysis.md) | 55 | 0 | Pass |
| [docs/consolidation.md](../docs/consolidation.md) | 48 | 0 | Pass |
| [docs/data_dictionary.md](../docs/data_dictionary.md) | 93 | 0 | Pass |
| [docs/event_review.md](../docs/event_review.md) | 20 | 0 | Pass |
| [docs/returns.md](../docs/returns.md) | 30 | 0 | Pass |
| [README.md](../README.md) | 47 | 0 | Pass |
| [reports/analysis/one_page_insight.md](analysis/one_page_insight.md) | 14 | 0 | Pass |
| [reports/dashboard_validation.md](dashboard_validation.md) | 14 | 0 | Pass |
| [reports/submission.md](submission.md) | 31 | 0 | Pass |
| reports/documentation_qa.md (this report) | 30 | 0 | Pass |
| **Total** | **413** | **0** | **Pass** |

Each occurrence counts once, including repeated references. The check resolves paths relative to the document containing the link. The documentation QA row includes this report’s links to the other documents. External web links and same-page navigation are excluded from this count.

## 2. Evidence and consistency checks

| Check | Evidence examined | Result |
|---|---|---|
| Source integrity | [Frozen inventory](../data/raw/reference_manifest.csv) and files under [`data/raw/`](../data/raw/) | The byte lengths and SHA-256 values match all seven inventory entries. |
| Dictionary coverage | [Markdown inventory](../docs/data_dictionary.md) and the CSV headers | All 71 listed CSV files match their documented row and column counts. The RBI export has four preliminary rows before its header. |
| Main study period | [Compiled prices](../data/processed/compiled.csv) | 2,501 unique price dates from 1 April 2016 through 18 December 2026. |
| Frequency labels | [Return validation](data_quality/return_validation.csv) and the four output files | 2,500 daily, 559 weekly, 127 monthly and 9 calendar-year returns. Each file’s first and last dates match the validation table. |
| Calendar gaps | [Intervals](data_quality/intervals.csv) and [multi-session dates](data_quality/multi_session.csv) | 2,353 single-session intervals plus 147 longer intervals account for all 2,500 matched returns. |
| Committee headline | [Individual outcomes](analysis/risk_pairs.csv) and [loss-rate summary](analysis/risk_checks.csv) | Applying the +0.5% USD/INR and −1% Nifty 50 thresholds gives 25/146 versus 226/2,353, or 17.1% versus 9.6%. |
| Currency comparison | [Common observations](analysis/currency_source_pairs.csv) and [source results](analysis/currency_source_results.csv) | 2,071 opportunities and 47 shared alerts. The Fed gap is +7.83 percentage points. The Indian gap is +4.13 points, with a 95% interval spanning zero. |
| Event evidence | [Timeline](analysis/events.csv), [evidence notes](../docs/event_review.csv) and [event windows](analysis/event_windows.csv) | All 24 dates match their source domains and publication dates. Each event has six comparisons with 20 returns on either side. |
| Dashboard behaviour | [Recorded AppTest results](dashboard_validation.csv) | All 19 scenarios passed in a fresh run. The view names, status values and counts matched the saved rows. |

## 3. How to read the results

**The daily files and session checks use different calendars.** The primary daily file includes returns that span several NSE sessions. Strict calendar checks preserve missing rows and require adjacent valid prices. This explains why both 2,500 and 2,353 appear in the documentation.

**The headline and the exchange-rate comparison use different samples.** A following equity return is available for 2,499 of the 2,500 matched currency returns. Comparing the two exchange-rate sources requires three consecutive closes under both sources and leaves 2,071 opportunities.

**The brief and presentation have separate roles.** The current written brief is [`one_page_insight.md`](analysis/one_page_insight.md). Section 4 of the [submission guide](submission.md) provides a timed outline for a live presentation. No separate slide deck, speaker-notes file or recording is included in this review.

## 4. Scope and limitations

The checks establish that local references resolve and that the selected figures agree with the saved data. They do not establish that external websites are still accessible, that a hosted deployment works or that the committee recommendation will perform out of sample. The project ZIP was outside this review.

To repeat the review after an update, check the Markdown links from their containing folders, resolve the CSV dictionary’s `File` patterns from the project root and compare the documented counts with the rebuilt tables. The [dashboard validation report](dashboard_validation.md) describes how to rerun the interface checks.
