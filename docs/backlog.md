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

## Sprint 3 — Second data source (Ready)

Product owner decision: the second source goes in Sprint 3, not Sprint 2.

### 3.1 Spike: choose a second data source — Must

As a recruitment analyst, I want the options for xG, passing, defending and pressing data compared, so that the product
owner can pick a source we are allowed to use and that we can reach reliably.

- What is known so far (2026-12-23):
  - FBref removed all Opta advanced data (xG, progressive passes) on 2026-01-20.
  - statz.ai answers automated requests with HTTP 403, and its robots.txt disallows `/api/`.
  - Understat is down.
- Each candidate is checked for: the stats it has, the leagues and seasons it covers, whether it has shot-level data (for an own xG model), terms of use, and how it can be accessed.
- Candidates: FBref basic stats, statz.ai, StatsBomb open data (to train an xG model), and others.
- The output is a comparison table and a recommendation. The product owner decides.

### 3.2 Ingest the second source — Must

As a developer, I want the chosen source saved as cleaned Parquet with the Sprint 1 pattern (quality report, dictionary,
no dropped rows, flags), so that it can be trusted like the Transfermarkt data.

### 3.3 Match its players to Transfermarkt — Must

As an analyst, I want each player in the new source matched to a Transfermarkt `player_id`, so that its stats join the
feature table.

- Matching uses name, birth date, club and season.
- Every match has a confidence score, and there is a manual-review list for weak matches.
- The match rate is reported per league.

### 3.4 Own xG and xA model — Should

As an analyst, I want expected goals and assists computed by our own model, if shot-level data is available, so that
finishing luck is separated from chance quality.

- Trained in Python, calibrated, and documented.
- Never taken from an LLM.

### 3.5 Defending and pressing features — Should

As a recruitment analyst, I want defending and pressing features per 90, shrunk like Story 2.3, so that "presses well" in a
request can be scored.

---

## Proposed (waiting for the product owner)

| # | Story | Suggested priority | Why |
|---|---|---|---|
| P1 | As a recruitment analyst, I want players in the 17 leagues added in 2024/25 (Austria, Switzerland, Brazil, Argentina, MLS, Saudi Arabia, Poland, Czechia and others) in the feature table, so that the shortlist can include them. Rebuild their appearances from `game_lineups` and `game_events` (minutes from substitutions, goals, assists and cards from events). | Should | Found in Sprint 2: these leagues have games and lineups but **no appearance rows**, so their players are missing. See `docs/feature_gaps.md`. |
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
