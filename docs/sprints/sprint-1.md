# Sprint 1 — Data acquisition and exploration

**Sprint goal:** The dataset loads reliably and its structure is documented.

**Data:** davidcariboo/player-scores, version 679. It's a local copy in `data/679/` (12 CSVs, gitignored).

## Stories

| # | Story | Status |
|---|---|---|
| 1 | List every CSV with its columns and data types | Done |
| 2 | Data quality report (missing values, duplicates, data types, date ranges) | Done (awaiting review) |
| 3 | Identify the core tables and the relationships between them | To do |
| 4 | Data dictionary | To do |
| 5 | Ingestion scripts that save cleaned data | To do |

## Story 1: CSV catalog

- `notebooks/01_data_exploration.ipynb` loads all 12 CSVs and writes `docs/data_catalog.csv`, one row per column: table, column, dtype and an example value.

## Story 2: Data quality report

**Built**

- `notebooks/quality_checks.ipynb` holds only functions (it stands in for a module):
  - `load_tables`
  - `missing_summary`
  - `duplicate_summary`
  - `dtype_summary`
  - `date_summary`
  - `sanity_summary`
  - `trust_rating`
  - `build_report`
  - `write_report`

  Its settings are `TABLE_KEYS`, `SCOUTING_COLUMNS` and `SANITY_RULES`.
- `notebooks/02_data_quality.ipynb` runs every check on all 12 tables and writes:
  - `docs/data_quality_report.md`: the readable report, with a trust rating and reason per table
  - `docs/data_quality_tables.csv`: one row per table
  - `docs/data_quality_columns.csv`: one row per column, with missing %, raw dtype, suggested dtype and flags
  - `docs/figures/missing_values.png`: the 20 most-missing columns
- `notebooks/test_02_data_quality.ipynb` holds the pytest tests, run inside the notebook with ipytest.

**Trust rule** (computed in Python, so every rating can be traced to its counts):

- **Low**: any duplicate key, or a key with missing values.
- **Medium**: a scouting column is ≥ 25% missing, or rule breaks reach ≥ 0.1 per 100 rows.
- **High**: otherwise.

**Results** (as of 2026-12-20):

| Trust | Tables |
|---|---|
| High | appearances, club_games, clubs, competitions, countries, game_lineups, games, national_teams, player_valuations |
| Medium | game_events (17,575 events with `minute = -1`), players (`contract_expiration_date` 37% missing), transfers (`transfer_fee` 35% and `market_value_in_eur` 39% missing; 444 transfers dated after today) |
| Low | none: every table key is unique and complete |

Other findings:

- **Empty columns:**
  - `clubs.total_market_value` and `national_teams.coach_name` are 100% empty.
  - `players.current_national_team_id` is 93.5% empty.
- **Fees:** 54.9% of transfer fees are exactly 0, which means a free transfer or an undisclosed fee. They can't be told apart.
- **Bad values:**
  - 13 players have a height under 150 cm.
  - 1 player valuation is ≤ 0.
  - 3 appearances are over 120 minutes.
- **Data types:**
  - Every date column is stored as text.
  - 3 ID columns are float because they contain NaNs.

**Tests:** `21 passed in 4.52s`. That's 15 unit tests on hand-made DataFrames, plus 6 tests on the real data: all tables load, every table has a key, no duplicate or missing keys, the known issues are caught, and the outputs have the expected columns.

**How to run** (from the repo root):

```bash
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/02_data_quality.ipynb
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/test_02_data_quality.ipynb
```

**Known limitations**

- Foreign-key integrity between tables is not checked here. It belongs to Story 3.
- Rule breaks are summed across rules, so a row that breaks two rules counts twice. The rate is an upper bound.
- "Today" is the date the notebook runs, so the future-date count can change between runs.

## Carried over

- Stories 3–5.
- `docs/backlog.md` does not exist yet, although CLAUDE.md asks for one. To be proposed to the product owner.
