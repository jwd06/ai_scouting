# AI-powered Premier League scouting

A scouting and transfer-recommendation system for Premier League clubs. Given a request such as *"Find Brentford a striker under £40 million, aged under 25, who presses well"*, it will return a ranked shortlist of 10 players with evidence-based explanations. Every score is calculated in Python from the data. The LLM only interprets requests and explains results.

The project is built in sprints (see `CLAUDE.md`, `docs/backlog.md` and `docs/sprints/`). **Status:** Sprints 1 (data acquisition and exploration) and 2 (data cleaning and feature engineering) are complete. Sprint 3 (second data source) has started: the Story 3.1 spike is in review, and the comparison is in `docs/second_source.md`.

## Data

The data is [davidcariboo/player-scores](https://www.kaggle.com/datasets/davidcariboo/player-scores) from Kaggle, version 679. That's 12 CSVs from Transfermarkt.

- Raw CSVs: `data/679/` (gitignored). You can download them with `kagglehub.dataset_download("davidcariboo/player-scores")`.
- Cleaned tables: `data/clean/679/*.parquet` plus `manifest.json` (gitignored). They're built by `notebooks/05_ingestion.ipynb`.
- Player-season features: `data/clean/679/player_season_features.parquet` (gitignored). It's built by `notebooks/06_player_features.ipynb` from the cleaned tables.

## Setup

```bash
python3.11 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

`requirements.txt` pins the versions the notebooks were tested with.

## Continuous integration

`.github/workflows/ci.yml` runs on every push to any branch (merges into `main` included), every pull request, merge-queue checks, and on demand from the Actions tab. It:

1. installs `requirements.txt` on Python 3.11 and checks that every notebook is valid;
2. downloads dataset version 679 with kagglehub. The download happens once, and later runs restore it from the Actions cache;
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

Each one has a run notebook (`01_` … `07_`) that writes outputs to `docs/`, and a test notebook (`test_02_` … `test_07_`) that runs pytest with ipytest.

## Run everything (from the repo root)

```bash
for nb in 01_data_exploration 02_data_quality 03_table_relationships 04_data_dictionary 05_ingestion 06_player_features \
          test_02_data_quality test_03_table_relationships test_04_data_dictionary test_05_ingestion test_06_player_features test_07_second_source_spike; do
  .venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/$nb.ipynb
done
```

`05_ingestion.ipynb` cleans all 12 tables in about 10 seconds, and `06_player_features.ipynb` builds the feature table in about 5. A test notebook stops the run if any of its tests fail.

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

The dataset has no xG, passing, defending or pressing data. 17 leagues added in 2024/25 have no appearance rows, so their players are missing. See `docs/feature_gaps.md`.

## Documentation

| File | What it holds |
|---|---|
| `docs/data_catalog.csv` | every CSV column with its dtype (Story 1) |
| `docs/data_quality_report.md` | missing values, duplicates, dates, rule breaks, trust per table (Story 2) |
| `docs/table_relationships.md` | keys, foreign keys, integrity, join recipes (Story 3) |
| `docs/data_dictionary.md` | the meaning, unit and caveats of every raw field (Story 4) |
| `docs/cleaning_report.md`, `cleaning_log.csv`, `clean_schema.csv` | what cleaning changed, and the schema of the cleaned tables (Story 5) |
| `docs/feature_dictionary.md`, `feature_dictionary.csv` | every column of the player-season feature table (Sprint 2) |
| `docs/features_report.md`, `shrinkage_priors.csv` | league coverage, where every appearance went, reconciliation, priors, position and on-pitch coverage (Sprint 2) |
| `docs/feature_gaps.md` | what the brief needs that the dataset can't give, and the stand-ins (Sprint 2) |
| `docs/second_source.md` | the second-source comparison, the recommendation and the decisions for the product owner (Story 3.1) |
| `docs/second_source_evidence.md`, `second_source_evidence.csv` | every probe behind that comparison, with its URL and time (Story 3.1) |
| `docs/backlog.md` | the product backlog |
| `docs/sprints/sprint-N.md` | the sprint records |
