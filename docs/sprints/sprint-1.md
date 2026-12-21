# Sprint 1 — Data acquisition and exploration

**Sprint goal:** The dataset loads reliably and its structure is documented.

**Data:** davidcariboo/player-scores, version 679. It's a local copy in `data/679/` (12 CSVs, gitignored).

## Stories

| # | Story | Status |
|---|---|---|
| 1 | List every CSV with its columns and data types | Done |
| 2 | Data quality report (missing values, duplicates, data types, date ranges) | Done |
| 3 | Identify the core tables and the relationships between them | Done (awaiting review) |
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

- Foreign-key integrity between tables is not checked here. It is covered by Story 3.
- Rule breaks are summed across rules, so a row that breaks two rules counts twice. The rate is an upper bound.
- "Today" is the date the notebook runs, so the future-date count can change between runs.

## Story 3: Table relationships

**Built**

- `notebooks/relationships.ipynb` holds only functions and settings (it stands in for a module). It reuses `TABLE_KEYS`, `DATA_DIR` and `md_table` from `quality_checks.ipynb`.
  - Settings: `CORE_TABLES`, `SUPPORTING_TABLES`, `GRAIN` (what one row of each table is) and `RELATIONSHIPS` (29 foreign keys).
  - Functions:
    - `load_relationship_columns`: reads only key and foreign-key columns, so it's fast.
    - `orphan_mask`
    - `check_foreign_key`: orphans, empty FKs, parent coverage.
    - `cardinality`
    - `integrity_rating`
    - `check_join`: a many-to-one join that refuses to duplicate rows.
    - `build_relationship_report`
    - `mermaid_er`
    - `write_relationship_report`
- `notebooks/03_table_relationships.ipynb` checks every link on the real data. It explains the orphans with counts, runs the join recipes later sprints need, and writes:
  - `docs/table_relationships.md`: core and supporting tables with their grain, a Mermaid diagram, the integrity table, the evidence for each kind of orphan, the join recipes and the rules for joining.
  - `docs/table_relationships.csv`: one row per link.
- `notebooks/test_03_table_relationships.ipynb` holds the pytest tests, run inside the notebook with ipytest.

**Integrity rule** (computed in Python): **Clean** means no orphans. **Minor** means orphans below 1% of checked rows. **Partial** means 1% or more. An orphan is a filled-in foreign key with no parent row. Empty FKs are counted separately.

**Results** (version 679): 7 Clean, 3 Minor, 19 Partial out of 29 links.

| Finding | Evidence |
|---|---|
| Every match-level table (`appearances`, `club_games`, `game_lineups`, `game_events`) links to `games` with 0 orphans. `player_valuations` and `transfers` link to `players` with 0 orphans. | integrity table |
| `clubs` only holds clubs from tracked competitions. | 0 of 63,382 domestic league games involve an untracked club; 72% of domestic cup games do |
| The Premier League joins cleanly. | GB1, seasons 2012–2025: 5,320 games, 149,751 appearances, 0 orphans on every link |
| `transfers` covers whole careers. | 43% of transfers have neither club in `clubs`, so use the `*_club_name` columns |
| Missing players are mostly at untracked clubs. | 87.5% of the 315,555 lineup rows with an unknown player are listed for an untracked club |
| `competitions.country_id = -1` means an international competition. | 12 competitions, by design |
| A few IDs have no reference row. | `COL1` (20 clubs, 200 games); `POCP`, `CGB`, `KLUB`, `UKRS` (14,200 appearances); player `380365` (2 appearances) |
| `club_games` has exactly 2 rows per game. | every game |

Join recipes (each one run through `check_join`, with no rows duplicated):

- appearances → games: 0 unmatched.
- appearances → clubs: 11,062 rows (0.58%) unmatched.
- GB1 appearances → games → clubs: 0 unmatched.
- players → latest valuation: 8,621 players (17.2%) have never been valued.
- paid transfers → players: 0 unmatched.

**Tests:** `25 passed in 6.26s`. That's 15 unit tests on hand-made DataFrames, plus 10 on the real data:

- every link names real tables and columns, and joins on the parent's key;
- core and supporting tables cover all 12;
- the known Clean and Partial links;
- 2 `club_games` rows per game;
- Premier League links are clean;
- the recipe joins don't duplicate rows;
- a raw `player_valuations` join is refused;
- the outputs are saved.

The Story 2 tests still pass (`21 passed`).

**How to run** (from the repo root):

```bash
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/03_table_relationships.ipynb
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/test_03_table_relationships.ipynb
```

**Known limitations**

- Orphans are documented, not removed. How to treat them is Story 5.
- The cause of club orphans is shown statistically (by competition type), not row by row.
- The 5 competition IDs with no `competitions` row have no name or type in the dataset.
- Name columns repeated across tables (for example `appearances.player_name` vs `players.name`) are not checked for consistency.

## Carried over

- Stories 4–5.
- `docs/backlog.md` does not exist yet, although CLAUDE.md asks for one. To be proposed to the product owner.
