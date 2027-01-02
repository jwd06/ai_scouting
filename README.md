# AI-powered Premier League scouting

A scouting and transfer-recommendation system for Premier League clubs. Given a request such as *"Find Brentford a striker under £40 million, aged under 25, who presses well"*, it will return a ranked shortlist of 10 players with evidence-based explanations. Every score is calculated in Python from the data. The LLM only interprets requests and explains results.

The project is built in sprints (see `CLAUDE.md`, `docs/backlog.md` and `docs/sprints/`). **Status:** Sprints 1 (data acquisition and exploration), 2 (data cleaning and feature engineering), 3 (second data source) and 4 (squad needs) are complete. Sprint 3 added FBref-derived stats (xG, shooting, passing, defending and a labelled pressing stand-in) for the big-5 leagues, matched to Transfermarkt and added to the feature table. See `docs/sprints/sprint-3.md`. Sprint 4 added Story 4.1 (the squad snapshot), Story 4.2 (depth, dependency and succession), Story 4.3 (quality against peers) and Story 4.4 (ranked needs; weights confirmed by the product owner (2026-12-30)), Story 4.5 (backtest) and Story 4.6 (thin shortlist). The last two were corrected on 2026-12-31 after an independent review. In the corrected backtest the needs ranking does **worse** than a simple baseline (the original result was "not shown to be better"). See `docs/sprints/sprint-4.md`.

## Data

The data is [davidcariboo/player-scores](https://www.kaggle.com/datasets/davidcariboo/player-scores) from Kaggle, version 679. That's 12 CSVs from Transfermarkt.

- Raw CSVs: `data/679/` (gitignored). You can download them with `kagglehub.dataset_download("davidcariboo/player-scores")`.
- Cleaned tables: `data/clean/679/*.parquet` plus `manifest.json` (gitignored). They're built by `notebooks/05_ingestion.ipynb`.
- Player-season features: `data/clean/679/player_season_features.parquet` (gitignored). It's built by `notebooks/06_player_features.ipynb` from the cleaned tables, and `notebooks/11_second_source_features.ipynb` adds the Sprint 3 `fb_*` columns.

**Second source (Sprint 3).** FBref-derived Kaggle tables at pinned versions (`emrey3lmaz` v1, `hubertsidorowicz` 2024 v43, 2025 v25 and v36, `chuongtrinh` v3, `vivovinco` v3), downloaded anonymously with kagglehub into `~/.cache/kagglehub/`. Cleaned tables: `data/clean/second_source/*.parquet` (gitignored). The data comes from FBref (Opta and StatsBomb), Understat and SofaScore through those uploaders: **non-commercial use only, and don't redistribute it**. That's why none of it is committed.

## Setup

```bash
python3.11 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

`requirements.txt` pins the versions the notebooks were tested with.

## Continuous integration

`.github/workflows/ci.yml` runs on every push to any branch (merges into `main` included), every pull request, merge-queue checks, and on demand from the Actions tab. It:

1. installs `requirements.txt` on Python 3.11 and checks that every notebook is valid;
2. downloads dataset version 679 with kagglehub, and `08_second_source_ingestion` downloads the six pinned second-source datasets. Each download happens once, and later runs restore it from the Actions cache. (The Sprint 3 steps have not yet run on GitHub Actions.);
3. runs the same notebook sequence as below. Any failing cell or test fails the build;
4. uploads the executed notebooks and the regenerated `docs/` as the `executed-notebooks` artifact, so you can read a failure's traceback.

The dataset is public, so CI needs no Kaggle login. If Kaggle ever asks for one, add `KAGGLE_USERNAME` and `KAGGLE_KEY` as repository secrets and the workflow will use them. Pull requests from forks get no secrets, but they still use the cached dataset.

## Code layout

All code is in Jupyter notebooks in `notebooks/`. Notebooks that hold only functions and settings stand in for modules, and other notebooks load them with `%run`:

| Module notebook | Story | Contents |
|---|---|---|
| `quality_checks.ipynb` | 2 | loading, missing values, duplicates, dtypes, dates, sanity rules, trust rating |
| `relationships.ipynb` | 3 | table grain, the 29 foreign keys, orphan checks, `check_join` (safe many-to-one join) |
| `data_dictionary.ipynb` | 4 | the meaning and unit of every field, caveats, code lists |
| `ingestion.ipynb` | 5 | cleaning steps, Parquet output, `load_clean` |
| `features.ipynb` | Sprint 2 | player-season totals, per-90 rates, shrinkage, age and experience, positions and percentiles, on-pitch goals, `load_features` |
| `source_probe.ipynb` | 3.1 | second-source probes: robots.txt (read the RFC 9309 way) and reachability, stat coverage, StatsBomb and Kaggle profiles and version histories, totals compared with Transfermarkt, Transfermarkt's game-by-game gaps, checks of stats joined from another provider, pressing stand-in correlations |
| `second_source.ipynb` | 3.2 | reading and cleaning the six FBref-derived tables (decimal commas, sanity rules, duplicate flags), the combined `fbref_season` table, joins between dataset versions, `load_ss` |
| `player_matching.ipynb` | 3.3 | FBref rows to Transfermarkt `player_id`: name similarity, birth year, minutes, club crosswalk, confidence and bands, review list, `load_matches` |
| `xg_estimate.ipynb` | 3.4 | season-level npxG models (baseline, Poisson GLM, XGBoost), metrics, calibration, Understat scale, `load_xg_estimates` |
| `second_source_features.ipynb` | 3.5 | matched FBref stats per player-season, joined to the feature table: per 90, shrunk, percentiles, pressing-stand-in validation |
| `squad_snapshot.ipynb` | 4.1 | a club's squad on a date: transfers applied, youth sides, inclusion decisions with reasons, conflicts, `squad_snapshot`, `load_squad_snapshot` |
| `squad_depth.ipynb` | 4.2 | per club and role on a date: depth roles, minutes tiers, proven depth against a target, minutes concentration and departures, single points of failure, ageing and expiring key players with successors, findings with explanations, confidence flags, `squad_depth`, `load_depth` |
| `squad_quality.ipynb` | 4.3 | per club and role: last season's output against the other clubs and the 5 just above, noise-aware index and rank, the same for the players now in the squad, findings, `squad_quality`, `load_quality` |
| `squad_needs.ipynb` | 4.4 | per club: 3 to 5 needs ranked by a score from quality, depth and succession, each with a type, reasons, a target profile (age, minutes, key stats) and a confidence, `squad_needs`, `load_needs` |
| `squad_backtest.ipynb` | 4.5 | the needs ranking of past seasons against the signings that followed and three baselines: matching rules, precision@3, recall@3, AUC, bootstrap by club, an original and a corrected version, `run_versions`, `robustness`, `load_backtest` |
| `shortlist.ipynb` | 4.6 | one need to a ranked top 10: structured filters, a count per step, a score from the approved role weights, flags, `shortlist`, `load_shortlists` |
| `projection_data.ipynb` | 5.1 | one row per big-5 player-season: what was known at the end of the season and what happened the season after, cut-offs, splits, xG on one scale, `build_projection_data`, `load_projection_data`, `model_input_columns` |
| `projection_baselines.ipynb` | 5.2 | four simple rules that project next season, with averages learned from the train seasons only, their errors on the validation season, the Brentford demo, `baseline_projections`, `baseline_errors`, `load_projection_baselines` |

Each one has a run notebook (`01_` … `17_`, `19_` and `20_`) that writes outputs to `docs/`, and a test notebook (`test_02_` … `test_17_`, `test_19_` and `test_20_`) that runs pytest with ipytest. `test_18_cross_story` checks Stories 4.2 to 4.6 together.

## Run everything (from the repo root)

```bash
for nb in 01_data_exploration 02_data_quality 03_table_relationships 04_data_dictionary 05_ingestion 06_player_features \
          08_second_source_ingestion 09_player_matching 10_xg_estimate 11_second_source_features 12_squad_snapshot 13_squad_depth \
          14_squad_quality 15_squad_needs 16_squad_backtest 17_shortlist 19_projection_data 20_projection_baselines \
          test_02_data_quality test_03_table_relationships test_04_data_dictionary test_05_ingestion test_06_player_features \
          test_07_second_source_spike test_08_second_source_ingestion test_09_player_matching test_10_xg_estimate \
          test_11_second_source_features test_12_squad_snapshot test_13_squad_depth test_14_squad_quality \
          test_15_squad_needs test_16_squad_backtest test_17_shortlist test_18_cross_story \
          test_19_projection_data test_20_projection_baselines; do
  .venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/$nb.ipynb
done
```

`05_ingestion.ipynb` cleans all 12 tables in about 10 seconds, and `06_player_features.ipynb` builds the feature table in about 5. The Sprint 3 notebooks take about 35 seconds together (`09` about 25) once the Kaggle files are cached; `08` downloads them the first time. Keep the order: `11` must run after `06`, because `06` rewrites the feature table without the `fb_*` columns. A test notebook stops the run if any of its tests fail.

The Sprint 3 spike uses the network (robots.txt, Kaggle's public API, StatsBomb's GitHub files, pinned Kaggle datasets), so it is run by hand and not in CI. Its tests run offline:

```bash
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/07_second_source_spike.ipynb       # about 1.5 minutes once the Kaggle files are cached
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/test_07_second_source_spike.ipynb
```

## Loading the cleaned data

Later sprints read the cleaned Parquet files, never the raw CSVs:

```python
%run ./ingestion.ipynb      # from notebooks/
players = load_clean("players")
apps = load_clean("appearances", columns=["player_id", "game_id", "date", "minutes_played"])
merged, stats = check_join(apps, load_clean("games", columns=["game_id", "season"]), "game_id")
```

The cleaned tables follow these rules:

- **No row is dropped.**
- Dates are `datetime64`, and IDs with gaps are `Int64`.
- Impossible values are set to empty and flagged in `<column>_invalid`.
- Orphan foreign keys are kept and flagged in `<foreign key>_found`. Filter on that column to keep only rows with a known parent, for example `apps[apps["player_club_id_found"]]`.

## Loading the player-season features

```python
%run ./features.ipynb       # from notebooks/
features = load_features()
pl = features[(features["season"] == 2025) & (features["league_competition_id"] == "GB1") & features["reliable_league"]]
```

One row per player per season, 2019/20 to 2025/26. Every column is described in `docs/feature_dictionary.md`. In short:

- **Totals** per scope: `<stat>_all`, `_league`, `_cup`, `_europe`, `_other`. They add up exactly to the appearances.
- **Per-90 rates**: `<stat>_p90_all` and `_league`. They're empty, never 0, when the player has no minutes.
- **Shrunk rates**: `<stat>_p90_<scope>_adj`, pulled toward the position-group mean by an empirical-Bayes prior. Use these to compare players with different minutes. Use `reliable_league` (≥ 900 league minutes) to filter.
- **Age and experience**: `age_season_start`, `career_*`, counted only up to the row's season. `international_caps_now` is a snapshot from the scrape, so don't use it for past seasons.
- **Position**: `position_group`, `role`, `lineup_position`, and percentiles `*_pct` (within position and season) and `*_pct_league` (also within the league).
- **Involvement and team context**: `start_rate_*`, `minutes_share`, `onpitch_gf/ga/gd_p90`, `club_ppg`, `club_league_rank`.

- **Second source (Sprint 3), big-5 leagues only**: `fb_*` columns. `fb_minutes`, `fb_match_confidence`, `fb_reliable` (≥ 900 FBref minutes); for shooting, xG, xAG, defending, passing and `fb_pressing_standin`: totals, `_p90`, shrunk `_p90_adj` and `_p90_adj_pct`. `fb_xg_source` says whether xG is FBref Opta, Understat (2025/26) or the Story 3.4 estimate. 2025/26 advanced stats cover the first half of the season (`fb_adv_minutes`).

`fb_pressing_standin` is **defensive activity (tackles won + interceptions + fouls), a stand-in for pressing**, not a pressure count. Its Spearman ρ with real pressures in 2021/22 is 0.49 to 0.62 by position (`docs/pressing_validation.csv`). Transfermarkt itself has no xG, passing, defending or pressing data, so players outside the big 5 have none of these. 17 leagues added in 2024/25 have no appearance rows, so their players are missing. See `docs/feature_gaps.md`.

## Loading a squad snapshot

```python
%run ./squad_snapshot.ipynb       # from notebooks/
snapshot = load_squad_snapshot()  # the 20 clubs on 2026-07-06
squad = snapshot[(snapshot["club_name"] == "Brentford FC") & snapshot["in_squad"]]
past, conflicts = squad_snapshot("Brentford", "2024-07-06")   # any club and date in the data
```

Every candidate has a row with a `decision` (`included`, `excluded` or `review`) and a `reason`, so filter on `in_squad`. For a past date nothing later is used, and `contract_end` is empty, because the data only has today's contract dates.

## Depth, dependency and succession

```python
%run ./squad_depth.ipynb                          # from notebooks/
players, roles, findings, summary = load_depth()  # the 20 clubs on 2026-07-06
data = load_depth_data()
players, roles, findings, summary = squad_depth("Liverpool", "2024-07-06", data)   # any club and date
```

`roles` has 9 rows per club (GK, CB, FB-L, FB-R, CM, AM, W-L, W-R, CF). `findings` has one row per weakness found by a stated rule, with a severity, a certainty and an explanation built from the numbers. Unknown minutes are never counted as 0 or as proven, contract dates are never filled in, and a past date gives an age-only succession view marked `indicative`. Story 4.2 does not rank needs; that is Story 4.4.

## Quality against peers

```python
%run ./squad_quality.ipynb                     # from notebooks/
roles, metrics, findings = load_quality()      # the 20 clubs on 2026-07-06, output of 2025/26
data = load_quality_data()
roles, metrics, findings = squad_quality("Brentford", "2024-07-06", data)   # any club, on a date after a season from 2017/18 on
```

`roles` has 9 rows per club with the index and rank of the role's output, the gap to the 5 clubs just above, `p_bottom` (the chance that it is really in the bottom quarter), the same for the players now in the squad, flags and a confidence. `metrics` holds the numbers and weights behind each index. Output depends on the team as well as the players, so a weak role is a place to look, not a verdict on a player. A date before the Premier League season is over gives an error, because the season totals have no dates.

## Ranked needs

```python
%run ./squad_needs.ipynb                       # from notebooks/
needs, components, targets = load_needs()      # the 20 clubs on 2026-07-06
needs, components, targets = squad_needs("Brentford")      # one club; an unknown name gives an error with suggestions
```

`needs` has 3 to 5 rows per club in rank order, each with a score, type (`starter_upgrade`, `depth`, `succession`), priority, reasons, data gaps, target profile and confidence. `components` shows how all 9 roles scored, and `targets` holds the key stats with their thresholds. **The weights are confirmed by the product owner (2026-12-30)**; they are in one cell (`NEED_SETTINGS`), each with its reason. A need describes a kind of player and never names one.

## Backtest of the needs

```python
%run ./squad_backtest.ipynb                    # from notebooks/
needs, signings, scores, summary = load_backtest()        # summers 2018 to 2025, the corrected version
needs, signings, scores, summary = load_backtest("original")      # the version first published
```

`summary` has one row per check, metric and baseline, with the difference, its 95% interval and the verdict. Share of the top-3 roles that got a senior signing:

| Version | Ranking | Three most popular roles | Difference (95% interval) | Verdict |
|---|---|---|---|---|
| Original (2026-12-30) | 48.5% | 54.4% | -5.9 (-11.5 to 0.0) | not shown to be better |
| **Corrected (2026-12-31)** | 45.1% | 54.2% | -9.1 (-15.4 to -2.5) | **worse** |

The correction came **after** the original result was known: players whose loan was made permanent had been counted as new signings and were missing from their squads. Read `docs/squad_backtest_report.md` before relying on the ranking. `16_squad_backtest` takes 8 to 10 minutes.

## Shortlist

```python
%run ./shortlist.ipynb                         # from notebooks/
s = shortlist("Brentford", need_rank=1, max_value_eur=40_000_000)
s["players"]; s["funnel"]; s["filters"]
```

A player's role follows Story 4.2, so wing-backs count as full-backs. Role, age band and minimum minutes come from the need and can be changed (`role`, `age_min`, `age_max`, `min_minutes`, `either_side`). It covers players of the big-5 leagues only. The score is a weighted mean of percentiles, with no adjustment for league strength. Market value is not a transfer fee, and tactical fit, wages and availability are not in it, so a shortlist is a place to start looking.

## Projection dataset

```python
%run ./projection_data.ipynb      # from notebooks/
table = load_projection_data()    # one row per big-5 player and season, 2017/18 to 2025/26
train = table[table["split"] == "train"]
```

One row for each player with 450 or more big-5 league minutes in a season. It holds what was known when the season ended and, in the `next_` columns, what he did the season after. It is built by `notebooks/19_projection_data.ipynb` into `data/clean/679/projection_dataset.parquet` (gitignored). It makes no projection yet.

The splits are in time order, by the season of the features:

| `split` | Features from | Use |
|---|---|---|
| `train` | 2017/18 to 2021/22 | models learn from these |
| `validation` | 2022/23 | the method is chosen here |
| `test` | 2023/24 and 2024/25 | errors are measured here |
| `project` | 2025/26 | the season to project from; no results yet |

Take the inputs of a model from `model_input_columns()`, never the whole table: it leaves out the keys, the labels (names and the club), the `result` columns (the answers) and the `scale` columns (the providers' own xG and xA values, the factors, the estimated share and the minutes with an xA). An empty result means unknown, never 0. Read `docs/projection_dataset_report.md` before using it.

## Projection baselines

```python
%run ./projection_baselines.ipynb           # from notebooks/
projections = load_projection_baselines()   # one row per player, season, stat and rule
baseline_errors(projections, load_projection_data())   # how far each rule misses, validation season only
```

Simple rules that project a player's next season. The models of Story 5.3 have to beat them to be worth using. They are built by `notebooks/20_projection_baselines.ipynb` into `data/clean/679/projection_baselines.parquet` (gitignored).

| Rule (`baseline`) | Minutes, goals, assists, xG and xA | Chance of staying in the big 5 |
|---|---|---|
| `last_season` | the same total as this season | 100% for everyone |
| `position_average` | what players in that position averaged the season after | the share of that position who stayed |
| `two_seasons` | 70% of this season plus 30% of the season before; this season alone if there was no season before or its value is missing (the `basis` column says which) | 100% if they played in the big 5 in both seasons, otherwise 70% |
| `league_place` | not used | the share who stayed from clubs that finished in the same place, counted from the bottom |

The averages come from the `train` seasons only. Goalkeepers get minutes and the chance of staying only. An empty projection always has a `reason`, and is never 0.

To compare a model with the rules, append its rows to `projections` in the same columns, with a new name in `baseline`, and call `baseline_errors`. All rules are scored on the players that every rule has, so gaps in the model's rows also change the errors of the rules.

**The test seasons are locked.** The error functions measure the `validation` season and refuse `test`, unless they are called with `open_test=True`. Leave that to Story 5.4. Read `docs/projection_baselines_report.md` before using the projections.

## Documentation

| File | What it holds |
|---|---|
| `docs/data_catalog.csv` | every CSV column with its dtype (Story 1) |
| `docs/data_quality_report.md` | missing values, duplicates, dates, rule breaks, trust per table (Story 2) |
| `docs/table_relationships.md` | keys, foreign keys, integrity, join recipes (Story 3) |
| `docs/data_dictionary.md` | the meaning, unit and caveats of every raw field (Story 4) |
| `docs/cleaning_report.md`, `cleaning_log.csv`, `clean_schema.csv` | what cleaning changed, and the schema of the cleaned tables (Story 5) |
| `docs/feature_dictionary.md`, `feature_dictionary.csv` | every column of the player-season feature table (Sprints 2 and 3) |
| `docs/features_report.md`, `shrinkage_priors.csv` | league coverage, where every appearance went, reconciliation, priors, position and on-pitch coverage (Sprint 2) |
| `docs/feature_gaps.md` | what the brief needs that the dataset can't give, and the stand-ins (Sprint 2) |
| `docs/second_source.md` | the second-source comparison, the recommendation and the decisions for the product owner (Story 3.1) |
| `docs/second_source_evidence.md`, `second_source_evidence.csv` | every probe behind that comparison, with its URL and time (Story 3.1) |
| `docs/second_source_quality_report.md`, `second_source_dictionary.md`, `second_source_cleaning_log.csv` | the second source's row counts, reconciliation, flags, coverage, and the meaning of every column (Story 3.2) |
| `docs/player_matching_report.md`, `player_match_review.csv`, `club_crosswalk.csv` | match rates per league and season, checks, the manual-review list, FBref-to-Transfermarkt clubs (Story 3.3). `player_match_review.csv` stays local (gitignored, because the FBref licence allows no redistribution); `09_player_matching` rebuilds it |
| `docs/xg_estimate_report.md`, `figures/xg_calibration.png` | the xG models compared on held-out seasons, calibration, what the estimate fills (Story 3.4) |
| `docs/shrinkage_priors_second_source.csv`, `pressing_validation.csv` | the Sprint 3 priors, and the pressing stand-in's validation (Story 3.5) |
| `docs/squad_snapshot_report.md`, `squad_snapshot_dictionary.csv`, `squad_snapshot_conflicts.csv`, `youth_club_crosswalk.csv` | squads, decisions and open cases per club, the meaning of every column, every conflict, youth sides mapped to clubs (Story 4.1) |
| `docs/squad_depth_report.md`, `squad_depth_dictionary.csv`, `squad_depth_findings.csv` | depth, dependency and succession per club and role, the settings and their evidence, demos, leakage and reconciliation checks, the meaning of every column, every finding (Story 4.2) |
| `docs/squad_quality_report.md`, `squad_quality_dictionary.csv`, `squad_quality_findings.csv` | rank of every role at every club, metrics, weights and settings, demos, evidence for the method, limitations, the meaning of every column, every finding (Story 4.3) |
| `docs/squad_needs_report.md`, `squad_needs_dictionary.csv`, `squad_needs.csv` | the ranked needs of every club with reasons and confidence, the weights and why, how much they matter, the Brentford demo, limitations, the meaning of every column (Story 4.4) |
| `docs/squad_backtest_report.md`, `squad_backtest_dictionary.csv`, `squad_backtest_results.csv` | the backtest's answer, the original and the corrected result, all comparisons, robustness, sensitivity, matching rules, leakage checks, limitations, the meaning of every column, one row per club, season and version (Story 4.5) |
| `docs/shortlist_report.md`, `shortlist_dictionary.csv` | how the shortlist works, the Brentford demo, results for the 20 clubs, limitations, the meaning of every column (Story 4.6) |
| `docs/projection_dataset_report.md`, `projection_dataset_dictionary.csv` | who is in the projection dataset and who is left out, what happened next, the 2025/26 scale factors, missing data, the Brentford demo, limitations, the meaning of every column (Story 5.1) |
| `docs/projection_baselines_report.md`, `projection_baselines_dictionary.csv` | the four rules, how far each one misses on the validation season, the averages behind them, who has no projection and why, the Brentford demo, limitations, the meaning of every column (Story 5.2) |
| `docs/squad_review_proposals.csv` | proposed status, evidence and source links for the 62 Story 4.1 `review` players; not applied until `approved_decision` is filled in by the product owner |
| `docs/backlog.md` | the product backlog |
| `docs/sprints/sprint-N.md` | the sprint records |
