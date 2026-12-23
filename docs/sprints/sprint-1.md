# Sprint 1 — Data acquisition and exploration

**Sprint goal:** The dataset loads reliably and its structure is documented.

**Data:** davidcariboo/player-scores, version 679. It's a local copy in `data/679/` (12 CSVs, gitignored).

## Stories

| # | Story | Status |
|---|---|---|
| 1 | List every CSV with its columns and data types | Done |
| 2 | Data quality report (missing values, duplicates, data types, date ranges) | Done |
| 3 | Identify the core tables and the relationships between them | Done |
| 4 | Data dictionary | Done |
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

**Tests:** `25 passed in 6.22s`. That's 15 unit tests on hand-made DataFrames, plus 10 on the real data:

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

## Story 4: Data dictionary

**Built**

- `notebooks/data_dictionary.ipynb` holds only settings and functions (it stands in for a module). It runs `relationships.ipynb` and reuses its settings (`TABLE_KEYS`, `SCOUTING_COLUMNS`, `GRAIN`, `RELATIONSHIPS`) and its helpers (`missing_summary`, `dtype_summary`, `parse_dates`, `md_table`).
  - Settings written by hand:
    - `TABLE_DESCRIPTIONS`
    - `FIELDS`: a meaning and a unit for all 163 columns
    - `CAVEATS`: 45 notes on traps in the data
    - `CODE_LISTS`: the meaning of every value in 12 coded columns
  - Functions:
    - `value_summary`: distinct count, plus a range or the most common values.
    - `column_role`: key or FK, computed from `TABLE_KEYS` and `RELATIONSHIPS`.
    - `check_coverage`: finds columns with no description, and descriptions for columns that don't exist.
    - `check_code_lists`: finds values missing from a code list.
    - `build_dictionary`
    - `build_table_info`
    - `build_code_tables`: row counts for each code.
    - `write_dictionary`
- `notebooks/04_data_dictionary.ipynb` loads all 12 tables, checks coverage, and writes:
  - `docs/data_dictionary.md`: a table index, then one section per table (purpose, grain, key, columns), then the code lists.
  - `docs/data_dictionary.csv`: one row per column, with these fields: `table, column, meaning, unit, role, scouting_column, dtype, suggested_dtype, missing_pct, distinct, values, notes`.
- `notebooks/test_04_data_dictionary.ipynb` holds the pytest tests, run inside the notebook with ipytest.
- `relationships.ipynb`: `table_relationships.md` now points to the dictionary.

**What is computed and what is written by hand:** the meaning, unit, caveats and code meanings are written by hand, because the dataset ships no field definitions. Everything else is computed from the data: role, type, missing %, distinct count, values, the flags from Story 2, and the row count for each code.

**Results** (version 679):

- 163 of 163 columns documented: 0 undocumented, 0 stale, 0 coded values without a meaning.
- 48 scouting columns marked, 40 key or FK columns, 52 columns with notes.

| Trap documented | Column |
|---|---|
| 0 = free transfer or undisclosed fee | `transfers.transfer_fee` |
| -1 = minute unknown (mostly shootout kicks) | `game_events.minute` |
| -1 = international competition | `competitions.country_id` |
| Club IDs 515 / 123 / 75 = Without Club / Retired / Unknown | `transfers.from_club_id`, `to_club_id` |
| Text money such as `+€5.90m` | `clubs.net_transfer_record` |
| `23/24` text vs. `2023` integer seasons | `transfers.transfer_season`, `games.season` |
| League positions only for league games | `games.*_club_position`, `club_games.*_position` |
| Two naming schemes for confederations (`europa` vs. `UEFA`) | `competitions`, `countries`, `national_teams` |
| Lineup positions mix detailed and broad labels (`midfield` in lower case) | `game_lineups.position` |
| Empty caps mean unknown, not 0 | `players.international_caps`, `international_goals` |

**Tests:** `29 passed in 1.06s`. That's 18 unit tests on hand-made DataFrames, plus 11 on the real data:

- every CSV column is documented and no entry is stale;
- every meaning and unit is filled;
- every table is described;
- caveats and code lists name real columns;
- every coded value is documented;
- the known traps have caveats;
- the saved CSV has 163 unique rows;
- roles match `TABLE_KEYS` and `RELATIONSHIPS`;
- scouting columns are flagged;
- caveats reach the output;
- the Markdown has every table and code list.

The Story 2 tests (`21 passed`) and the Story 3 tests (`25 passed`) still pass.

**How to run** (from the repo root):

```bash
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/04_data_dictionary.ipynb
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/test_04_data_dictionary.ipynb
```

**Known limitations**

- The meanings are written by hand, from the data and Transfermarkt's pages, and are not an official source. A few of them are best readings of Transfermarkt's own labels: `countries.total_clubs` and `total_players`, and `national_teams.foreigners_number`.
- `values`, `missing_pct` and the code counts describe version 679. Re-run notebook 04 after a dataset update. The tests fail if a new column or code appears.
- The caveats are checked by hand, not by tests. For example, "`aggregate` always equals the score" is true for version 679 only.

## Carried over

- Story 5.
- `docs/backlog.md` does not exist yet, although CLAUDE.md asks for one. To be proposed to the product owner.
