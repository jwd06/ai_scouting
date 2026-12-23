# AI-powered Premier League scouting

A scouting and transfer-recommendation system for Premier League clubs. Given a request such as *"Find Brentford a striker under £40 million, aged under 25, who presses well"*, it will return a ranked shortlist of 10 players with evidence-based explanations. Every score is calculated in Python from the data. The LLM only interprets requests and explains results.

The project is built in sprints (see `CLAUDE.md` and `docs/sprints/`). **Status:** Sprint 1 (data acquisition and exploration) is complete.

## Data

The data is [davidcariboo/player-scores](https://www.kaggle.com/datasets/davidcariboo/player-scores) from Kaggle, version 679. That's 12 CSVs from Transfermarkt.

- Raw CSVs: `data/679/` (gitignored). You can download them with `kagglehub.dataset_download("davidcariboo/player-scores")`.
- Cleaned tables: `data/clean/679/*.parquet` plus `manifest.json` (gitignored). They're built by `notebooks/05_ingestion.ipynb`.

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

Each one has a run notebook (`01_` … `05_`) that writes outputs to `docs/`, and a test notebook (`test_02_` … `test_05_`) that runs pytest with ipytest.

## Run Sprint 1 (from the repo root)

```bash
for nb in 01_data_exploration 02_data_quality 03_table_relationships 04_data_dictionary 05_ingestion \
          test_02_data_quality test_03_table_relationships test_04_data_dictionary test_05_ingestion; do
  .venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/$nb.ipynb
done
```

`05_ingestion.ipynb` cleans all 12 tables in about 10 seconds. A test notebook stops the run if any of its tests fail.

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

## Documentation

| File | What it holds |
|---|---|
| `docs/data_catalog.csv` | every CSV column with its dtype (Story 1) |
| `docs/data_quality_report.md` | missing values, duplicates, dates, rule breaks, trust per table (Story 2) |
| `docs/table_relationships.md` | keys, foreign keys, integrity, join recipes (Story 3) |
| `docs/data_dictionary.md` | the meaning, unit and caveats of every raw field (Story 4) |
| `docs/cleaning_report.md`, `cleaning_log.csv`, `clean_schema.csv` | what cleaning changed, and the schema of the cleaned tables (Story 5) |
| `docs/sprints/sprint-N.md` | the sprint records |
