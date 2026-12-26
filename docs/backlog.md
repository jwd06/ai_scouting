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
| P2 | As a sporting director, I want per-90 rates adjusted for league strength, so that 15 goals in the Eredivisie aren't valued like 15 in the Premier League. | Could | Percentiles within the league (`*_pct_league`) are the only adjustment now. |

### Later stories, from the project brief (to be refined and prioritised)

| # | Story | Brief requirement |
|---|---|---|
| L1 | As a sporting director, I want a natural-language request ("a striker under £40m, under 25, who presses well") turned into validated filters (Pydantic), so that I can ask in plain English. | request interpretation |
| L2 | As a recruitment analyst, I want a first end-to-end shortlist (request → filter → score → top 10) on the current features, so that the whole flow can be demonstrated early. | thin vertical slice |
| L3 | As a sporting director, I want to see the positions where my club needs reinforcement, so that searches start from real gaps. | squad need |
| L4 | As a recruitment analyst, I want a tactical-fit score comparing a player's profile with the club's style, so that targets suit how we play. | tactical fit |
| L5 | As a sporting director, I want next-season performance projected by a model (XGBoost with SHAP explanations), so that I buy future output, not past luck. | performance projection |
| L6 | As a sporting director, I want each target's market value, age and contract checked against our budget, so that the shortlist is affordable. | financial feasibility |
| L7 | As a recruitment analyst, I want every shortlist entry explained by the LLM using only the calculated numbers, so that the reasons can be checked. | explanations |
| L8 | As a recruitment analyst, I want a Streamlit app for requests and shortlists, so that non-developers can use the system. | interface |
