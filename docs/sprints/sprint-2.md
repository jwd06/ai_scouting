# Sprint 2 — Data cleaning and feature engineering

**Status:** Done. The product owner approved it on 2026-12-24.

**Sprint goal:** a tested `player_season_features` table, one row per player per season, where every feature is computed
from the clean data and safe to compare across players.

**Objective (product owner):** create reliable player-level performance data.

**Scope (product owner):** all tracked leagues, seasons 2019/20 to 2025/26. The second data source (xG, passing, pressing)
goes to Sprint 3.

## Planning: the product owner's checklist

| Checklist item | Where it went |
|---|---|
| Clean player and club identifiers | Done at table level in Sprint 1 (unique keys, `Int64` IDs, `_found` flags). What was left became acceptance criteria of 2.1: orphan rows, mid-season moves, placeholder club IDs. |
| Handle missing and duplicate records | Done at table level in Sprint 1. What was left became acceptance criteria of 2.1 and 2.4: double counting when aggregating, and missing birth dates and positions. |
| Per-90 statistics | Story 2.2 |
| Position-specific features | Story 2.5 |
| Age and experience | Story 2.4 |
| Goals, assists, xG, xA, passing, defending, pressing | Story 2.6 covers goals and assists plus the stand-ins the data supports. The rest needs a second source, so it goes to Sprint 3. |
| Prevent misleading comparisons across minutes | Story 2.3 |

## Stories

| # | Story | Priority | Status |
|---|---|---|---|
| 2.1 | Player-season base table | Must | Done |
| 2.2 | Per-90 rates | Must | Done |
| 2.3 | Sample-size protection | Must | Done |
| 2.4 | Age and experience | Must | Done |
| 2.5 | Position groups and position-relative features | Must | Done |
| 2.6 | Available contribution features and data-gap report | Should | Done |

The full stories and acceptance criteria are in `docs/backlog.md`.

## Built

- `notebooks/features.ipynb` holds only settings and functions (it stands in for a module). It runs `ingestion.ipynb` and
  reuses `load_clean`, `load_manifest`, `check_join`, `md_table`, `CLEAN_DIR` and `DOCS_DIR`.
  - Settings:
    - `FIRST_SEASON`, `LAST_SEASON`
    - `RELIABLE_MINUTES` (900)
    - `PRIOR_MIN_MINUTES`, `MAX_PRIOR_MINUTES`
    - `SPECIAL_CLUB_IDS`, `EUROPEAN_COMPETITIONS`
    - `SCOPE_STATS`, `RATE_STATS`
    - `LINEUP_POSITION_GROUPS`, `PERCENTILE_FEATURES`
  - Functions, by story:

    | Story | Functions |
    |---|---|
    | 2.1 | `competition_scope`, `load_appearances`, `split_appearances`, `lineup_flags`, `attach_lineups`, `player_season_totals`, `season_clubs`, `main_league` |
    | 2.2 | `per90`, `add_per90` |
    | 2.3 | `estimate_gamma_prior`, `shrink_per90`, `add_reliability`, `add_shrunk_rates` |
    | 2.4 | `age_years`, `add_experience` |
    | 2.5 | `lineup_position_by_season`, `add_positions`, `percentile_within`, `add_percentiles` |
    | 2.6 | `club_season_table`, `club_context`, `league_coverage`, `complete_goal_games`, `appearance_intervals`, `onpitch_goals`, `onpitch_by_season`, `add_involvement` |

  - The orchestrator: `build_player_season_features` returns `(features, audit)`.
  - Docs: `describe_feature` (by pattern, so new stats are documented automatically), `feature_dictionary`,
    `undocumented_features`, `write_feature_gaps`, `reconciliation`, `write_feature_docs`.
  - Saving and loading: `save_features`, `load_features`.
- `notebooks/06_player_features.ipynb` builds the table in about 4 s and writes:
  - `data/clean/679/player_season_features.parquet` (gitignored)
  - `docs/feature_dictionary.md` and `.csv`: all 115 columns, with meaning, unit, story, dtype and missing %
  - `docs/features_report.md`: league coverage, where every appearance went, reconciliation, priors, positions, on-pitch coverage
  - `docs/shrinkage_priors.csv`
  - `docs/feature_gaps.md`
  - `docs/figures/shrinkage.png`

  It also has a demo for each story.
- `notebooks/test_06_player_features.ipynb` holds the pytest tests, run inside the notebook with ipytest.
- `docs/backlog.md` (new, carried over from Sprint 1).
- `README.md`: the new module, how to load the features, and the new docs.
- `.github/workflows/ci.yml`: runs `06_player_features` and `test_06_player_features`.

## Results (version 679)

**The table:**
- 50,799 player-seasons and 19,325 players, from 2019/20 to 2025/26.
- 115 columns, all documented.
- 25,553 rows are reliable in league play (at least 900 league minutes).

### 2.1 Base table

- **Every appearance is accounted for.** Of 1,894,350 cleaned appearances:
  - 1,891,321 are club games.
  - 3,027 are national-team games. They count toward experience, not club totals.
  - 2 are excluded, because the player isn't in `players`.
- **Totals reconcile exactly.** For the output seasons, appearances, minutes, goals, assists, yellow cards and red cards all
  match the appearances table, with a difference of 0 for every stat.
- **Unknown clubs.** 8,033 club appearances have no tracked club, mostly cup and European games of untracked clubs. They are
  kept, because the minutes are real, but they can never become a player's season club.
- **Mid-season moves.** 4,145 player-seasons have more than one club. The season club is the one with the most minutes, for
  example Semenyo goes to Manchester City (`clubs = 281|989`).
- **Lineups.** 12 duplicate lineup rows were dropped (the starting row was kept). 7.3% of club appearances (all seasons) have
  no lineup row, so their `started` is unknown, not false.

### 2.2 Per-90 rates

- 10 rates, for goals, assists, goal contributions, yellow cards and red cards, each in all club games and in league games.
- All 4,714 rows with 0 league minutes have an empty rate. No row with minutes has an empty rate.

### 2.3 Sample-size protection

The priors per position group (league goals):

| Group | Mean goals per 90 | Prior worth |
|---|---|---|
| Attack | 0.31 | 1,224 minutes |
| Midfield | 0.11 | 1,302 minutes |
| Defender | 0.05 | 4,562 minutes |

Goalkeeper goals, and red cards for every group, show no spread beyond chance, so their prior is capped at 10,000 minutes.

| 2025/26 Premier League, by goals per 90 | Raw | Shrunk |
|---|---|---|
| Tom Edozie, 12 minutes, 1 goal | 7.50 (1st) | 0.38 |
| Erling Haaland, 2,959 minutes, 27 goals | 0.82 | 0.67 (1st) |

Before shrinkage, the raw top 3 are cameos of 100 minutes or less. After it, the top 8 are all regulars, apart from Osula
(811 minutes), who scored 7 goals.

### 2.4 Age and experience

- Age is measured on the main league's first match date, so calendar-year leagues start in their own spring, not on 1 July.
- 6 rows have no birth date.
- The youngest players are 13.9 to 14.7 years old at season start. They are real: Adana Demirspor's under-15s in 2023/24, and
  Luka Romero.
- Experience counts only seasons up to the row's season. For example, Haaland's `career_minutes` goes 1,662 → 5,202 → … →
  23,456 from 2019 to 2025.
- 6,801 rows have `career_from_first_season`: the player's history starts in 2012, the first season in the data, so his real
  career may be longer.

### 2.5 Positions

- `position_group` comes from the profile in 50,778 rows and from the lineups in 21.
- In 4,742 rows the profile group differs from where the player lined up most that season, for example Trimmel (Defender)
  playing as a right midfielder, or Gudelj (Midfield) playing centre-back.
- Percentiles rank reliable league players only, within position group and season, and also within the league.

### 2.6 Contribution and team context

- **On-pitch goals.**
  - 34,915 of 34,978 league games are complete: their goal events add up to the score.
  - 826,293 of 827,218 league appearances are used.
  - Check: for all 374,929 full-game starters, the on-pitch goals equal the final score, **100.00%** of them.
- **The computed league table matches reality.** Premier League 2024/25: Liverpool first with 84 points. Brentford in 2025/26:
  9th of 20, 1.39 points per game.
- **2025/26 Premier League defenders by on-pitch goal difference per 90:** Gvardiol 1.57, Aït-Nouri 1.38, Saliba 1.38.

## Tests

`53 passed in 2.38s`. That's 31 unit tests on hand-made DataFrames, plus 22 on the real data and the saved docs:

- one row per player-season, and 50,799 rows;
- the player-seasons match the appearances exactly;
- the totals reconcile;
- the scopes add up to `_all`;
- per-90 rates are empty exactly when minutes is 0, and recompute correctly;
- the reliable flags are right;
- shrinkage moves cameos more than regulars;
- the Premier League shrinkage demo works;
- percentiles are only given to reliable players, and are within 0–100;
- experience never goes down, and matches the cumulative minutes from the raw appearances for 300 random players (no leakage);
- ages are plausible;
- position mismatches are consistent;
- shares are within 0–1;
- the 2024/25 Premier League table is right;
- on-pitch goals equal the score for every 2024/25 full-game starter;
- on-pitch coverage is above 97%;
- Brentford's squad is there;
- the 17 uncovered leagues are found;
- the docs cover every column, and the priors are saved.

The unit tests cover:
- every exclusion rule and tie-break;
- the per-90 edge cases;
- the prior on synthetic data, where it recovers a known gamma prior (α = 4, β = 1,440) to within 25%;
- the no-leakage check, where changing a future season leaves past rows unchanged;
- the on/off intervals: starter, substituted, substitute, on and off, red card, unknown;
- goals scored in the minute of a substitution, and own goals;
- incomplete games;
- the league table tie-breaks;
- the feature-dictionary patterns.

The Sprint 1 tests still pass: 21 + 25 + 29 + 49 = 124. That makes **177 tests** in total.

**How to run** (from the repo root, after `05_ingestion.ipynb`):

```bash
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/06_player_features.ipynb
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/test_06_player_features.ipynb
```

## Known limitations

- **17 leagues have no player stats.** Austria, Switzerland, Brazil, Argentina, MLS, Saudi Arabia, Poland, Czechia, Japan,
  Korea and others were added in 2024/25 with games and lineups but no appearance rows, so their players are not in the table.
  New story P1 is proposed for this.
- **No xG, xA, shots, passing, defending or pressing.** On-pitch goals conceded is the only defensive stand-in, and it measures
  the team, not the player. See `docs/feature_gaps.md` and Sprint 3.
- **Positions are a snapshot.** `position_group` and `role` are today's profile values. `lineup_position` is per season.
- **`international_caps_now` is a snapshot from the scrape.** It must not be used as a feature for past seasons.
- **Experience starts in 2012/13.** Older players' careers are undercounted, and `career_from_first_season` flags them.
- **League strength is not adjusted.** The `*_pct_league` percentiles rank players within their league instead.
- **Approximations.**
  - The computed league table ignores points deductions and split-league play-offs.
  - On-pitch goals use event minutes, so a stoppage-time goal recorded as minute 45 or 90 can be credited to the wrong side of a substitution in that minute.
- **Seasons in progress.** The calendar-year leagues' 2025 season (the 2026 calendar year) is part-played, and the reliability
  flag handles the low minutes. Since those leagues have no appearances anyway, this doesn't affect the table yet.

## Sprint 2 review

**Goal met:** `player_season_features` exists. Every number in it is computed from the clean data, reconciles with the
appearances, is documented and tested, and is safe to compare across players: per-90 rates, shrinkage, reliability flags, and
percentiles within position.

**Retrospective**

- *Went well:*
  - Reusing `check_join` caught join problems early.
  - Building the audit alongside the features made the report almost free.
  - The full-game-starter check (100%) gives strong evidence that the on-pitch intervals are right.
- *To improve:*
  - The checklist assumed the dataset had xG and pressing data. Checking data availability before a sprint is planned would
    have moved those items earlier.
  - The real-data tests reload the appearances several times. That's fine at 2 s, but a shared fixture would scale better.
- *New risks and stories:*
  - **P1 (proposed):** rebuild appearances for the 17 leagues from lineups and events.
  - **P2 (proposed, Could):** a league-strength adjustment.
  - **Risk:** the brief's example ("presses well") can't be scored until Sprint 3 delivers a second source.
  - **Suggestion:** the brief asks for an early thin vertical slice (request → filter → score → shortlist). The features now
    support a first shortlist on goals, minutes, age and position, so the product owner may want story L2 before or alongside
    Sprint 3.

## Carried over

- None from Sprint 2's stories.
- `docs/backlog.md` (carried over from Sprint 1) now exists.
