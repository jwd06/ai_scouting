# Product backlog

The product owner sets the priorities. Stories marked **Proposed** are suggestions from the team, waiting for the product
owner to accept them and set their priority. Priorities: **Must**, **Should**, **Could**.

Status: **Done**, **In sprint**, **Ready** (accepted, not started), **Proposed**.

---

## Sprint 1 — Data acquisition and exploration (Done)

| # | Story | Priority | Status |
|---|---|---|---|
| 1.1 | As an analyst, I want every CSV file listed with its columns and data types, so that I know what data is available. | Must | Done |
| 1.2 | As an analyst, I want a data quality report (missing values, duplicates, data types, date ranges), so that I know how far I can trust each table. | Must | Done |
| 1.3 | As a developer, I want the tables for players, clubs, appearances, games, transfers and valuations identified, with the relationships between them, so that I can join them correctly. | Must | Done |
| 1.4 | As an analyst, I want a data dictionary, so that every field's meaning is documented. | Must | Done |
| 1.5 | As a developer, I want ingestion scripts that save cleaned data in a structured format, so that later sprints load data quickly and consistently. | Must | Done |

Acceptance criteria and results: `docs/sprints/sprint-1.md`.

---

## Sprint 2 — Data cleaning and feature engineering (Done)

**Sprint goal:** a tested `player_season_features` table, one row per player per season, where every feature is computed
from the clean data and safe to compare across players.

**Scope (product owner):** all tracked leagues, seasons 2019/20 to 2025/26.

All six stories are done (53 tests pass). Results: `docs/sprints/sprint-2.md`.

From the product owner's checklist, *clean player and club identifiers* and *handle missing and duplicate records* were done
at table level in Sprint 1. What is left of them (orphan rows, mid-season moves, double counting when aggregating) is in
the acceptance criteria of 2.1 and 2.4.

### 2.1 Player-season base table — Must — Done

As a recruitment analyst, I want one row per player per season with minutes, appearances, starts, goals, assists and cards,
split by competition type, so that every later feature starts from the same trusted totals.

- Built from `appearances`, `games` and `game_lineups`. The joins go through `check_join`, so no row is duplicated.
- The totals reconcile exactly with the summed appearances.
- Orphan rows (`*_found = False`) are excluded or kept by an explicit rule, and counted.
- The season club is the club with the most minutes. All of a player's clubs are kept in a list.
- Placeholder club IDs (515, 123, 75) are never treated as real clubs.

### 2.2 Per-90 rates — Must — Done

As an analyst, I want goals, assists, goal contributions and cards per 90 minutes, so that players with different playing
time can be compared fairly.

- Rate = total / minutes × 90, computed in Python.
- A rate is empty when minutes = 0, never 0.
- Tested on hand-made cases.
- League-only and all-competition versions.

### 2.3 Sample-size protection — Must — Done

As a sporting director, I want low-minute players flagged and their rates shrunk toward their position average, so that a
striker with 2 goals in 90 minutes doesn't outrank a proven scorer.

- A minutes threshold setting (default 900) and a `reliable` flag.
- Shrunk per-90 rates from an empirical-Bayes prior per position group, with the prior strength logged.
- A demo shows a low-minute outlier before and after shrinkage, on real data.

### 2.4 Age and experience — Must — Done

As an analyst, I want each player's age and experience (career minutes, seasons played, top-flight and European minutes,
international caps), so that I can weigh potential against proven quality.

- Age at season start and at the reference date.
- Experience counts only seasons up to the row's season, so there is no future leakage.
- A missing date of birth stays empty, and the missing ones are counted.

### 2.5 Position groups and position-relative features — Must — Done

As a recruitment analyst, I want each player assigned a position group and role, with percentiles within that group, so
that a defender's numbers are judged against defenders.

- Groups come from `players.position` and `sub_position`, cross-checked against the season's most-played `game_lineups.position`.
- Percentiles are within position group × season, among reliable players only.
- The mismatch count is reported.

### 2.6 Available contribution features and data-gap report — Should — Done

As an analyst, I want the best proxies the dataset can support for involvement and defensive impact, and a clear list of
what it can't support, so that tactical fit isn't built on invented numbers.

- Start rate, share of team minutes, team goals for and against per 90 while on the pitch (from substitution and goal minutes), and team strength (league position).
- `docs/feature_gaps.md` lists xG, xA, passing, defending and pressing as unavailable, with the proposed stand-in or source.

---

## Sprint 3 — Second data source (Done)

Product owner decision: the second source goes in Sprint 3, not Sprint 2.

**Product owner's decisions on Story 3.1 (2026-12-25):**

| # | Question | Decision |
|---|---|---|
| D1 | Second source | Use the FBref-derived Kaggle tables (`emrey3lmaz` v1 for 2019/20 to 2023/24, `hubertsidorowicz` from 2024/25, `vivovinco` 2021/22 for validation). The provenance risk is accepted on the terms in `docs/second_source.md`: non-commercial use, no redistribution, and the sources credited. |
| D2 | 2025/26 xG and xA | Use `chuongtrinh`'s Understat columns, but only on the rows that agree with FBref (`joined_provider_check`). |
| D3 | Pressing | Accept defensive activity as a stand-in for pressing, labelled as a stand-in and validated against the 2021/22 pressures. |
| D4 | Story 3.4 | A season-level xG estimate from shots, instead of a shot-level model. |
| D5 | Story P3 | Add it to the backlog as a medium-priority data-quality story (**Should** on this backlog's scale). |

It follows from D1 that Story 3.3 matches on birth **year**, because the FBref tables have no full birth date.

### 3.1 Spike: choose a second data source — Must — Done

As a recruitment analyst, I want the options for xG, passing, defending and pressing data compared, so that the product
owner can pick a source we are allowed to use and that we can reach reliably.

- What was known before the spike (2026-12-23):
  - FBref removed all Opta advanced data (xG, progressive passes) on 2026-01-20.
  - statz.ai answers automated requests with HTTP 403, and its robots.txt disallows `/api/`. (Story 3.1 found that
    statz.ai's robots.txt answers 200 and disallows `/api/`, so the API was never requested. Its terms page answers 403.)
  - Understat is down.
- Each candidate is checked for: the stats it has, the leagues and seasons it covers, whether it has shot-level data (for an own xG model), terms of use, and how it can be accessed.
- Candidates: FBref basic stats, statz.ai, StatsBomb open data (to train an xG model), and others.
- The output is a comparison table and a recommendation. The product owner decides.
- Scope set by the product owner (2026-12-24): only free and open data and Kaggle datasets (no API keys, nothing paid); the big-5 leagues, 2019/20 to 2025/26, Brentford 2025/26 included.
- **Status: Done (2026-12-25).** The comparison and recommendation are in `docs/second_source.md`, and the evidence is in `docs/second_source_evidence.md`. The product owner decided D1 to D5 above.
- Revised on 2026-12-24 after a cross-check: six Kaggle datasets that had been downloaded but not written up were assessed (`emrey3lmaz` and `chuongtrinh` change the recommendation), robots.txt is now read the RFC 9309 way (FotMob's `/api/` is disallowed), and the hand-computed checks now run in the notebook.

### 3.2 Ingest the second source — Must — Done

As a developer, I want the chosen source saved as cleaned Parquet with the Sprint 1 pattern (quality report, dictionary,
no dropped rows, flags), so that it can be trusted like the Transfermarkt data.

- The tables from D1 and D2, read at pinned versions from the kagglehub cache. Raw files are not committed.
- One cleaned Parquet per source table, with the same row count as the raw file (no row dropped), plus one combined
  table with one row per player, club, league and season, and the version each row came from.
- Decimal commas (`emrey3lmaz`) and thousands separators are parsed correctly. Impossible values are emptied and flagged.
- 2025/26: full-season basic stats (`hubertsidorowicz` v36), the advanced stats of the first half of the season
  (v25, flagged `partial_season`), and the Understat xG and xA from `chuongtrinh` only on rows that pass
  `joined_provider_check` (flagged `joined_source`). The provider of each xG value is recorded.
- A quality report and a dictionary for the new tables. Totals reconcile with the raw files.
- **Status: Done (2026-12-25).** `notebooks/08_second_source_ingestion.ipynb`: 6 tables cleaned, 0 rows dropped, raw and clean totals equal; `fbref_season` has 25,257 rows (2017/18 to 2025/26). Docs: `docs/second_source_quality_report.md`, `second_source_dictionary.md`, `second_source_cleaning_log.csv`. Tests: `test_08` (22).

### 3.3 Match its players to Transfermarkt — Must — Done

As an analyst, I want each player in the new source matched to a Transfermarkt `player_id`, so that its stats join the
feature table.

- Matching uses normalised name (accents removed), birth year, club, league and season (birth year instead of birth date: D1).
- Every match has a confidence score, and there is a manual-review list for weak matches.
- The match rate is reported per league.
- **Status: Done (2026-12-25).** `notebooks/09_player_matching.ipynb`: 99.00% of rows and 99.71% of minutes accepted; per league 98.21% (ES1) to 99.56% (L1). 561 rows on `docs/player_match_review.csv`. Report: `docs/player_matching_report.md`. Tests: `test_09` (13).

### 3.4 Season-level xG estimate — Should — Done

As an analyst, I want expected goals estimated in Python for the player-seasons that have no provider xG, so that finishing
luck can be separated from chance quality in every season.

- Changed by the product owner (D4): no current source has shot locations, so the model works on season totals.
- Trained in Python on player-seasons with provider xG, from basic stats only (shots, shots on target, penalties
  attempted, position, league), so it can be applied where only basic stats exist.
- Validated on held-out seasons against a simple baseline. The error and a calibration plot are reported.
- Used for the 2025/26 rows that the Understat join leaves out. Every xG value records whether it is provider xG or an
  estimate.
- Never taken from an LLM.
- **Status: Done (2026-12-25).** `notebooks/10_xg_estimate.ipynb`: XGBoost (Poisson), chosen on 2023/24; MAE 9% below the baseline on 2024/25 and 8% on the first half of 2025/26, R² 0.88 and 0.84. Fills 441 rows; 2025/26 estimates rescaled to Understat (×1.149). Report: `docs/xg_estimate_report.md`, plot `docs/figures/xg_calibration.png`. Tests: `test_10` (13).

### 3.5 Defending and pressing features — Should — Done

As a recruitment analyst, I want defending and pressing features per 90, shrunk like Story 2.3, so that "presses well" in a
request can be scored.

- Per-90 defending features, shrunk with the Story 2.3 empirical-Bayes method and ranked within position group and season.
- A pressing stand-in (D3) labelled "defensive activity, a stand-in for pressing", with its 2021/22 validation (Spearman ρ
  against real pressures, per position group) next to it in the feature dictionary.
- Brentford's 2025/26 squad has the new stats where the source covers them.
- **Status: Done (2026-12-25).** `notebooks/11_second_source_features.ipynb`: 91 `fb_*` columns on 18,589 player-seasons; > 99% of big-5 regulars covered in every league-season. Stand-in ρ with pressures: Defender 0.56, Midfield 0.49, Attack 0.62. Brentford 2025/26: 25 of 25 players with league minutes. Docs: `docs/feature_dictionary.md` (sections 3.3 to 3.5), `shrinkage_priors_second_source.csv`, `pressing_validation.csv`. Tests: `test_11` (15).

---

## Sprint 4 — Club squad needs analysis (Done)

**Sprint goal:** given a Premier League club, the system returns its top 3 to 5 recruitment needs, each with a type, a score
calculated in Python and the evidence behind it.

Stories 4.1 and 4.2 are refined and built (product owner, 2026-12-26), and Story 4.3 is built and approved
(product owner, 2026-12-30). Story 4.4 is built, with its weights confirmed (product owner, 2026-12-30). Stories 4.5 and 4.6 are
built (2026-12-30) and corrected after a review (2026-12-31). The product owner marked the sprint done on 2026-12-31.

### 4.1 Squad snapshot — Must — Done

As a recruitment analyst, I want each club's current squad with role, age, contract end, market value and last season's
minutes, including signings, exits and loan returns, so that needs are judged on the players the club actually has.

Known issues: 729 players are listed at the 20 clubs, but the latest transfer of 127 of them names another club ID; 77 of
the 125 players whose latest move since 25 May 2026 was to one of the clubs are not listed there; some players have no
contract date, market value or 2025/26 minutes.

- **AC1. Any club, any date.** Given a Premier League club (name or ID) and a snapshot date, the system returns the squad on that
  date. An unknown or ambiguous club, a club outside the league that season, and a date after the data ends each give a clear error.
- **AC2. Every player has a decision.** Each candidate is `included`, `excluded` or `review`, with a reason. Every player listed at
  the club, moved to or from it that season, or fielded by it that season is a candidate: none disappears silently.
- **AC3. Transfers are applied** up to and including the snapshot date (6 July 2026 by default), and never after it. Signings,
  exits and loan returns are labelled. Moves between a club's own youth sides are not departures.
- **AC4. Conflicts are recorded, not guessed.** Each disagreement between sources is a row with both values, how it was handled
  and whether it is resolved. Players the data can't settle are `review`, never silently included.
- **AC5. Traceable.** Each decision names its sources, and each applied transfer points to its row in `transfers.csv`.
- **AC6. Missing data is flagged, never filled**: contract date, market value, minutes, role and birth date.
- **AC7. No future leakage.** For a past date, nothing dated later changes the result, and the undated profile fields (listed
  club, contract date, market value, position) are not used.
- **AC8. The known issues reconcile.** Each of the 127 and the 77 has a decision, and the counts add up.
- **AC9. Reproducible.** The same club and date give the same table, no player is in two squads, and the raw data is unchanged.
- **AC10. Documented and tested.** Every column is in the dictionary, the report states the date of its data, a Brentford demo is
  checked by hand, and the tests pass.
- **Status: Done (2026-12-26), marked done by the product owner (2026-12-31).** `notebooks/12_squad_snapshot.ipynb`: 788 squad players at 20
  clubs, 62 players to review, 651 conflicts recorded. All of the 127 and the 77 have a decision. Docs:
  `docs/squad_snapshot_report.md`, `squad_snapshot_dictionary.csv`, `squad_snapshot_conflicts.csv`. Tests: `test_12` (69).

### 4.2 Depth, dependency and succession — Must — Done

As a sporting director, I want to see how many proven players cover each role, how much we rely on one player, and who is
ageing or near the end of a contract, so that I can act before a gap opens.

Product owner's decisions (2026-12-26): 9 depth roles (GK, CB, FB-L, FB-R, CM, AM, W-L, W-R, CF); proven = 900+ league minutes
in any tracked league, with a league tier; unused Premier League substitutes have 0 known minutes; the data-grounded default
thresholds are used and reviewed at the sprint review. Story 4.1's snapshot is the source of truth. No needs ranking or score
(Story 4.4).

- **AC1. Every club, every role.** 9 rows per club; a role with nobody is a row with `no_player`, never dropped. Club and date errors
  are the same as in Story 4.1.
- **AC2. Proven needs known minutes.** The threshold is in the settings cell. Unknown minutes, and minimum-only minutes below the
  threshold, are never proven and never 0. Unused substitutes are labelled.
- **AC3. Each squad player is counted once**, in one primary role or as `unassigned`. Excluded and review players are never in depth.
- **AC4. Dependency is traceable.** Role minutes, including leavers and players in review, reconcile exactly with the club's
  appearances. Shares are between 0 and 1, or empty.
- **AC5. Succession.** Age risk, contract runway where known (unknowns counted, never filled) and successor status. A past date says
  contracts are not available.
- **AC6. Evidence and confidence.** Every finding has an explanation with names and numbers that equal the columns, a severity, a
  certainty and data-quality flags.
- **AC7. No future leakage, reproducible.** Data cut at the date, and invented future rows, leave a past result unchanged. The same
  input gives the same output in any row order. One club equals its part of the whole.
- **AC8. Documented and tested.** Every column is in the dictionary, the report states the date of its data, Brentford and Liverpool
  demos are checked by hand, and the tests pass.
- **Status: Done (2026-12-26, revised 2026-12-28 after an independent review), marked done by the product owner (2026-12-31).** Goalkeeper ages set to 34/36 by the
  product owner (2026-12-28). `notebooks/13_squad_depth.ipynb`: 180 role rows, 788 squad
  players, 183 findings (20 high, 129 medium, 34 low); 221 key players, 56 at risk (42 with a proven successor, 5 unverifiable only,
  9 gaps).
  Role minutes reconcile with the appearances (difference 0 at every club); three past dates give the same result on data cut at
  the date. Docs: `docs/squad_depth_report.md`, `squad_depth_dictionary.csv`, `squad_depth_findings.csv`. Tests: `test_13` (109).

### 4.3 Quality against peers — Must — Done

As an analyst, I want each role's output compared with the same role at other Premier League clubs, especially those just above in
the table, so that a weak position is measured and not guessed.

It uses Story 4.2's 9 roles and Story 4.1's squads. No needs ranking or target profile (Story 4.4).

- **AC1. Every club, every role.** 9 rows per club, each ranked or with a reason (`thin_role`, `not_measured`). Club and date errors are
  the same as in Story 4.1, plus a clear error for a season that isn't over or starts before the FBref tables (2017/18).
- **AC2. Traceable.** Every index can be recomputed from its metric rows: the weighted mean of the metrics that are available,
  rescaled so that 0 is the league average. The weights are in one cell and add up to 100 per role. Role minutes equal Story 4.2's, and
  the role totals add up to the source totals.
- **AC3. Peers.** The 5 clubs just above in the official final table (points deductions included), named in every row. A club with
  fewer than 5 above is also compared with the nearest clubs below, and is flagged.
- **AC4. Fair and noise-aware.** Values are pulled toward the league mean by their noise, and each ranked role has a chance of really
  being in the bottom quarter. An index that is mostly noise is low confidence. Defensive volume is shown but not scored, with the
  evidence.
- **AC5. Two views.** Last season's Premier League output, leavers included, and the same numbers for the players now in the squad, from
  any big-5 league. The squad view is `not_measured` when players with stats fill less than half of the starting minutes.
- **AC6. Missing data is flagged, never guessed.** Each metric has its coverage, and too little coverage leaves it out. Players without
  stats are named. npxG that is Story 3.4's model estimate is shown as a share and flagged. Every row has a confidence.
- **AC7. No future leakage, reproducible.** Data cut at the date, and invented future rows, leave a past result unchanged. The same
  input gives the same output in any row order. One club equals its part of the whole.
- **AC8. Findings.** Each weakness is a finding by a stated rule, with a severity, a certainty and an explanation whose numbers equal
  the columns. A low-confidence role never gives more than a low severity. Findings are not ranked across roles (Story 4.4).
- **AC9. Documented and tested.** Every column is in the dictionary, the report states the date of its data and the limitations,
  Brentford and Liverpool demos are shown, one Brentford value is checked by hand (left-back minutes and expected assists), and the
  tests pass.
- **Status: Done, approved by the product owner (2026-12-30)** subject to the documented limitations. `notebooks/14_squad_quality.ipynb`:
  180 role rows (174 ranked, 6 thin), 68 findings (15 high, 31 medium, 22 low). Docs: `docs/squad_quality_report.md`,
  `squad_quality_dictionary.csv`, `squad_quality_findings.csv`. Tests: `test_14` (83).

### 4.4 Ranked needs — Must — Done

As a sporting director, I want needs ranked by score, each with a type (starter upgrade, depth or succession), reasons and a target
profile (role, age band, key stats), so that I know what to buy first and what kind of player to look for.

It reads the tables of Stories 4.2 and 4.3 and measures nothing again. No backtest (Story 4.5), no shortlist (Story 4.6).

- **AC1. Every club, 3 to 5 needs.** Each has a rank, score, type, reasons, target profile and confidence. An unknown or ambiguous club name
  gives a clear error.
- **AC2. Traceable.** Every score can be recomputed in Python from its components, and they from the 4.2 and 4.3 tables. All weights and
  thresholds are in one settings cell, each with its reason.
- **AC3. Same input, same ranking**, in any row order, with a documented tie-break.
- **AC4. Consistent.** One need per role. No depth need where the target is met, no succession need without a player at risk, no
  quality-led upgrade for a role now in the top quarter.
- **AC5. Evidence.** The reasons use the values of the tables. No transfer target is named and nothing is said about availability.
- **AC6. Target profile.** Role, age band, minimum minutes and key stats, with thresholds computed from Premier League players in the role.
- **AC7. Confidence and missing data.** Confidence is never better than that of the evidence that leads. Missing data and assumptions are
  listed per need and never filled in.
- **AC8. Weak needs are labelled.** A club with fewer than 3 strong needs still gets 3, the weak ones as low priority.
- **AC9. Earlier stories are reused and unchanged.**
- **AC10. Documented and tested.** Every column is in the dictionary, the report states the date of its data, and the Brentford demo is checked
  against the squad.
- **Status: Done (2026-12-30). Weights confirmed by the product owner (2026-12-30).** `notebooks/15_squad_needs.ipynb`: 71 needs at 20
  clubs (16 high, 43 medium, 12 low priority). Docs: `docs/squad_needs_report.md`, `squad_needs_dictionary.csv`, `squad_needs.csv`. Tests: `test_15`
  (122).

### 4.5 Backtest — Should — Done

As an analyst, I want the needs flagged at the end of past seasons compared with the roles clubs then signed, so that I know whether the
ranking is better than a simple baseline.

It uses the Story 4.4 ranking with its confirmed weights and tunes nothing.

- **AC1. Seasons and clubs.** Summers 2018 to 2025, the 17 clubs a year that stay in the league. What is left out is listed with a reason.
- **AC2. No look-ahead.** Needs use data up to the needs date only, and popularity uses earlier summers only. Later data is used for outcomes only.
  One documented exception since 2026-12-31: a player whose loan was made permanent stays in the squad on the needs date.
- **AC3. Transparent matching.** Every arrival has one outcome and a role with its source, and the counts add up.
- **AC4. A verdict by a rule fixed first.** Settings, rules and tests are committed before needs are first compared with signings.
- **AC5. Everything is reported:** all baselines, metrics and sensitivity checks, whatever the result.
- **AC6. The ranking is the confirmed one**, unchanged.
- **AC7. Reproducible**, in any row order, with a fixed seed.
- **AC8. Brentford demo** with its signings.
- **AC9. Documented and tested.** The report states the date of its data and the limitations.
- **Status: Done (2026-12-30), corrected after a review (2026-12-31), marked done by the product owner (2026-12-31).** Corrected result: **worse**
  than the popularity baseline (45.1% against 54.2%; difference -9.1 points, 95% interval -15.4 to -2.5). Original result: not shown to be
  better (48.5% against 54.4%; -5.9, -11.5 to 0.0). The correction was made after the original result was known. Docs: `docs/squad_backtest_report.md`,
  `squad_backtest_dictionary.csv`, `squad_backtest_results.csv`. Tests: `test_16` (133), `test_18` (13, with Story 4.6).

### 4.6 Thin shortlist — Should — Done

As a recruitment analyst, I want a need turned into a basic top 10 (need → filter → score → shortlist), so that the whole flow can be
demonstrated early.

A first version of L2, with structured filters. No natural language (L1), tactical fit (L4), projection (L5) or budget check (L6).

- **AC1. A club and a need give a ranked top 10.** With fewer matches the list is shorter and says so. No filter is loosened silently.
- **AC2. Funnel.** The count after every filter is shown and agrees with Story 4.4's profile counts.
- **AC3. Every listed player meets every filter:** role and side, age, minutes, market value, not in the club's squad.
- **AC4. Traceable score** from the feature table and the approved role weights, computed in Python.
- **AC5. Missing data is flagged or counted**, never filled.
- **AC6. Clear errors** for an unknown club, need or filter value.
- **AC7. Brentford demo**, checked by hand.
- **AC8. Same input, same list**, in any row order.
- **AC9. Documented and tested.** The report states the date of its data and the limitations.
- **AC10. Earlier tables are reused and unchanged.**
- **Status: Done (2026-12-30), corrected after a review (2026-12-31: wing-backs are full-backs, as in Story 4.2), marked done by the product
  owner (2026-12-31).** 71 needs of 20 clubs, each with 10 players. Docs:
  `docs/shortlist_report.md`, `shortlist_dictionary.csv`. Tests: `test_17` (142).

---

## Sprint 5 — Next-season performance projection (In sprint)

Until each of Stories 5.3 to 5.7 is refined, the sprint-level acceptance criteria in `CLAUDE.md` apply to it.

**Goal:** for any big-5 league player with enough minutes, the system projects next season's minutes, goals, assists, xG and xA, and the chance that
he is still in a big-5 league. It shows how large its errors were on past seasons and explains each projection.

**Scope:** big-5 players with 450 or more league minutes. Features from 2017/18 to 2025/26, projections for 2026/27. The output is projected *if he
plays in the big 5*. Goalkeepers get minutes and the chance of staying only. Players in other leagues get no projection, and are counted.

**Decided by the product owner (2027-01-01):**

- **Players who leave the big 5 (option C):** project both the output if he plays in the big 5 and the chance that he is still there. This adds a
  sixth projection to the sprint.
- **A separate table** for the projection dataset, reusing the Sprint 2 and 3 functions. Nothing from Sprints 1 to 4 changes.

### 5.1 Projection dataset — Must — Done

As an analyst, I want one row per player per season with only what was known at the end of that season, next to the player's results the season
after, so that models learn from the past without seeing the future.

- **AC1.** One row per player and season. Rows in scope plus rows left out add up to every player-season with big-5 league minutes in either source.
- **AC2. No look-ahead:** features rebuilt from data cut at the cut-off date are identical, for at least a past summer, the late 2020 one and 2024.
  Invented later rows change nothing.
- **AC3.** Each result equals the next season's totals recomputed from the cleaned tables by a separate check.
- **AC4.** Players who left have empty results, never 0. Bench players have 0. 2025/26 rows have no result at all.
- **AC5.** Splits are in chronological order and every row has one.
- **AC6.** Missing data is flagged and counted per column and season.
- **AC7.** 2025/26 xG and xA are on Opta's scale, and the report shows the factors with their intervals.
- **AC8.** The report gives the share of players who stayed by season, age group, position and place in the table.
- **AC9.** Brentford 2024/25 is shown with its 2025/26 results and checked by hand.
- **AC10.** Every column is documented. Tables of Sprints 1 to 4 are unchanged (hashes compared). All tests pass, old ones included.
- **Status: Done (2027-01-01), approved by the product owner.** Design:
  `docs/superpowers/specs/2027-01-01-projection-dataset-design.md`. Docs: `docs/projection_dataset_report.md`,
  `projection_dataset_dictionary.csv`, `docs/sprints/sprint-5.md`. Tests: `test_19` (73).

### 5.2 Baselines — Must — Done

As an analyst, I want simple projections (last season, position average, weighted average of two seasons), so that a model has to prove it is worth
using.

**Decided by the product owner (2027-01-02):**

- **One extra baseline for staying:** the share who stayed by the club's league place. The three in the story barely test a model there.
- **The two-season average is a fixed 70/30** for every metric: 70% this season, 30% the season before.

**Acceptance criteria:**

- **AC1.** Every row of the 5.1 table has, for each metric and baseline, a projection or a stated reason. The counts add up.
- **AC2.** Each projection equals its rule, recomputed by a separate check.
- **AC3.** Averages come from the `train` seasons only: changing any validation, test or project result changes no projection.
- **AC4.** Goalkeepers have minutes and staying only. A missing value is never 0.
- **AC5.** MAE and RMSE are reported for every metric and baseline on the validation season, on the same players, whatever the result. No
  test-season error is computed.
- **AC6.** Brentford is shown: 2022/23 with its 2023/24 results, and 2025/26 projected to 2026/27. One player is checked by hand.
- **AC7.** Every column is documented, tables of earlier stories are unchanged (hashes compared), and all tests pass, old ones included.
- **Known limitation, accepted by the product owner (2027-01-02):** simple baselines can underestimate breakout performances and overlook league-specific differences.
- **Status: Done (2027-01-02), approved by the product owner.** Design (approved 2027-01-02):
  `docs/superpowers/specs/2027-01-02-projection-baselines-design.md`. Docs: `docs/projection_baselines_report.md`,
  `projection_baselines_dictionary.csv`, `docs/sprints/sprint-5.md`. Tests: `test_20` (64).

### 5.3 XGBoost models — Must — Ready

As a sporting director, I want next season's minutes, goals, assists, xG and xA, and the chance of still being in a big-5 league, projected by
trained models, so that I buy future output and not past luck.

### 5.4 Evaluation — Must — Ready

As an analyst, I want MAE and RMSE on seasons the models never saw, compared with the baselines, so that I know how far to trust a projection.

### 5.5 Explanations — Must — Ready

As a sporting director, I want the main factors behind each projection (SHAP), so that I can question it.

### 5.6 Prediction pipeline — Must — Ready

As a recruitment analyst, I want a player's projection by name, or the reason there is none, so that I can use it when judging a target.

### 5.7 Projections beside the shortlist — Should — Ready

As a recruitment analyst, I want the projections shown next to each shortlisted player, so that I can compare last season with what is expected.
The shortlist's scores and order don't change.

---

## Ready (accepted, not yet in a sprint)

| # | Story | Priority | Why |
|---|---|---|---|
| P3 | As an analyst, I want the La Liga 2020/21 games with missing Transfermarkt appearances flagged (or repaired from a second source), so that those players' per-90 rates aren't understated. | Should (data quality; product owner, 2026-12-25) | Found in Story 3.1: Transfermarkt La Liga 2020/21 appearances add up to 862 goals against 953 from the scorelines (a gap of 91; other big-5 league-seasons have 19 to 51, about their own goals), and 100 of the 380 games have fewer than 1,800 player-minutes (no other league-season has more than 11). Both FBref tables have 923 goals and about 4.8% more minutes, so about 61 goals and 34,482 minutes are missing. See `docs/second_source.md`. |

---

## Proposed (waiting for the product owner)

| # | Story | Suggested priority | Why |
|---|---|---|---|
| P1 | As a recruitment analyst, I want players in the 17 leagues added in 2024/25 (Austria, Switzerland, Brazil, Argentina, MLS, Saudi Arabia, Poland, Czechia and others) in the feature table, so that the shortlist can include them. Rebuild their appearances from `game_lineups` and `game_events` (minutes from substitutions, goals, assists and cards from events). | Should | Found in Sprint 2: these leagues have games and lineups but **no appearance rows**, so their players are missing. See `docs/feature_gaps.md`. |
| P4 | As an analyst, I want P3 widened to every player-season where Transfermarkt has no appearances but FBref has league minutes, so that those players get a feature row. | Should (merge into P3) | Found in Story 3.5: 134 matched FBref player-seasons (60,489 minutes, 0.25% of the matched minutes; 21 with ≥ 900 minutes) have no row in `player_season_features`, e.g. Benzema, Modrić, de Jong, Jordi Alba and ter Stegen in 2020/21, Costil 2019/20 and 2020/21. 113 of them are in 2021/22, mostly short spells. League totals don't show it. |
| P5 | As an analyst, I want the 561 rows on `docs/player_match_review.csv` reviewed by a person (the `decision` column), so that the 308 medium matches are confirmed and the 253 weak or unmatched rows are fixed where possible. | Could | Story 3.3: medium matches are accepted now and flagged `fb_match_review`. Weak and unmatched rows have no FBref stats (0.29% of the minutes). |
| P6 | As an analyst, I want red cards counted from `game_events` where `appearances.red_cards` misses them, so that card rates and suspensions aren't understated. | Should | Found in Story 4.2: `appearances.red_cards` is 0 for every 2025/26 Premier League row, while `game_events` records 44 red or second-yellow cards; 2024/25 has 26 against 52. The Sprint 2 card features are affected. |
| P7 | As an analyst, I want two Story 4.1 details fixed: the "Demo: Brentford" cell of `12_squad_snapshot.ipynb` shows Manchester United, and "Leeds" on 2025-07-06 gives "unknown club" instead of "not in the Premier League in 2024/25". | Could | Found in Story 4.2's investigation. Neither changes a squad. |
| P8 | As an analyst, I want goalkeeper stats (saves, post-shot xG) before 2024/25 from another source, so that goalkeepers can be compared over several seasons. | Could | Found in Story 4.3: the approved tables have them only from 2024/25, and one season of saves is mostly noise (about 6 to 9% signal). Without this the 4.5 backtest has no goalkeeper quality before 2024/25. `akshankrithick` (Kaggle) seems to cover 2017/18 to 2023/24; it is not an approved source, so it needs the product owner's decision. |
| P2 | As a sporting director, I want per-90 rates adjusted for league strength, so that 15 goals in the Eredivisie aren't valued like 15 in the Premier League. | Could | Percentiles within the league (`*_pct_league`) are the only adjustment now. |
| P9 | As an analyst, I want the 2018/19 appearances that carry the opponent's club corrected from the lineups, so that a player's club, share of minutes and on-pitch goal difference are right. | Could | Found in Story 5.1: 109 big-5 appearances of 2018/19 have the opponent as the player's club. This affects 7 rows of the projection dataset (`n_clubs`, `minutes_share`, `onpitch_gd_p90`). The lineups have the right club. |

### Later stories, from the project brief (to be refined and prioritised)

| # | Story | Brief requirement |
|---|---|---|
| L1 | As a sporting director, I want a natural-language request ("a striker under £40m, under 25, who presses well") turned into validated filters (Pydantic), so that I can ask in plain English. | request interpretation |
| L2 | As a recruitment analyst, I want a first end-to-end shortlist (request → filter → score → top 10) on the current features, so that the whole flow can be demonstrated early. | thin vertical slice (first version, with structured filters: Story 4.6) |
| L3 | As a sporting director, I want to see the positions where my club needs reinforcement, so that searches start from real gaps. | squad need |
| L4 | As a recruitment analyst, I want a tactical-fit score comparing a player's profile with the club's style, so that targets suit how we play. | tactical fit |
| L5 | As a sporting director, I want next-season performance projected by a model (XGBoost with SHAP explanations), so that I buy future output, not past luck. | performance projection |
| L6 | As a sporting director, I want each target's market value, age and contract checked against our budget, so that the shortlist is affordable. | financial feasibility |
| L7 | As a recruitment analyst, I want every shortlist entry explained by the LLM using only the calculated numbers, so that the reasons can be checked. | explanations |
| L8 | As a recruitment analyst, I want a Streamlit app for requests and shortlists, so that non-developers can use the system. | interface |
