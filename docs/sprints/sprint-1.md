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
| 5 | Ingestion scripts that save cleaned data | Done |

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

## Story 5: Ingestion and cleaning

**Decisions by the product owner:**

- Never drop a row. Impossible values are set to empty and flagged instead.
- Save the cleaned tables as Parquet.
- Clean all 12 tables.

**Built**

- `notebooks/ingestion.ipynb` holds only settings and functions (it stands in for a module). It runs `relationships.ipynb` and reuses `TABLE_KEYS`, `SANITY_RULES`, `RELATIONSHIPS`, `parse_dates`, `duplicate_summary`, `orphan_mask`, `check_join` and `md_table`. The cleaning rules aren't written twice.
  - Settings:
    - `CLEAN_DIR`
    - `TEXT_FIXES`
    - `PLACEHOLDER_NUMBERS`
    - `BIRTH_DATE_COLUMN`
    - `DERIVED_COLUMNS`
    - the reference date: the latest `games.date`, 2026-07-06.
  - Cleaning steps, run in this order by `clean_table`. Each one logs `rows_affected`:
    1. `check_keys`: drops exact duplicate rows and raises if a key is duplicated or missing.
    2. `drop_empty_columns`
    3. `convert_dates`: text → `datetime64`.
    4. `convert_float_ids`: float → `Int64`.
    5. `fix_text`
    6. `null_invalid`: applies the Story 2 *error* rules and adds `<column>_invalid` flags.
    7. `null_birth_dates`
    8. `add_derived`
    9. `add_fk_flags`: adds `<fk>_found` for all 29 links.
  - Saving and loading:
    - `run_ingestion`: reads, cleans and writes one table at a time, then writes `manifest.json`.
    - `load_clean`, `load_all_clean` and `load_manifest`.
  - Reports: `table_summary` and `write_cleaning_report`.
- `notebooks/05_ingestion.ipynb` runs the pipeline and writes:
  - `data/clean/679/<table>.parquet` and `manifest.json` (gitignored, like the raw data)
  - `docs/cleaning_report.md`
  - `docs/cleaning_log.csv`: one row per step and column
  - `docs/clean_schema.csv`: one row per clean column, with its dtype before and after, its origin and its meaning

  It also shows a CSV vs Parquet timing, a Premier League join on the clean data, and the 13 nulled heights next to their raw values.
- `notebooks/test_05_ingestion.ipynb` holds the pytest tests, run inside the notebook with ipytest.
- `README.md` (new): setup, code layout, how to run Sprint 1, how to load the clean data.
- `.gitignore`: `data/clean/`.

**Results** (version 679, all 12 tables cleaned in about 9 s):

| Change | Count |
|---|---|
| Rows dropped | 0. Raw and clean row counts match for every table. |
| Impossible values set to empty and flagged | `game_events.minute = -1`: 17,575. `players.height_in_cm` (17–19 cm, so probably a typo): 13. `appearances.minutes_played` over 120: 3. `player_valuations.market_value_in_eur = 0`: 1. Implausible birth dates: 0. |
| Text fixes | 25,698 lineup shirt numbers `'-'` → empty, then the column → `Int64`. 3,631 `midfield` → `Midfield`. 586 `players.position = 'Missing'` → empty. |
| Type changes | 8 date columns → `datetime64`. 3 float IDs → `Int64`. 9 integer columns that have a rule → `Int64`. |
| Columns dropped | `clubs.total_market_value`, `national_teams.coach_name`: both 100% empty. |
| Columns added | 29 `_found` flags, 14 `_invalid` flags. `transfers.season` (`'23/24'` → 2023, all 175,165 parsed). `transfers.fee_is_zero` (96,085). `transfers.is_future` (520 after the reference date). `clubs.net_transfer_record_eur` (all 796 parsed). |
| Size and speed | 915 MB of CSV → 231 MB of Parquet. `appearances` loads in 0.04 s instead of 0.47 s, or 0.01 s for 4 columns, with the dates already parsed. |

Demo on the clean data: GB1 appearances → games → clubs gives 149,751 rows with 0 unmatched. In season 2025/26 there are 11,492 appearances, from 2025-08-15 to 2026-05-24.

**Tests:** `49 passed in 4.96s`. That's 33 unit tests on hand-made DataFrames, plus 16 on the real data:

- the orchestrator runs on 2 real tables into a temporary folder;
- the manifest lists all 12 tables;
- no row is dropped (checked against the raw CSVs);
- keys are unique and complete;
- dates are `datetime64` and the float IDs are `Int64`;
- the empty columns are gone;
- 0 sanity errors are left;
- every `_invalid` flag matches the raw rule breaks row by row;
- the known counts are flagged;
- every `_found` flag matches the Story 3 orphan count;
- the text fixes, the transfer season and the money parsing are right;
- the Premier League join works on the clean data;
- the saved docs match the Parquet columns.

The Story 2 tests (`21 passed`), Story 3 tests (`25 passed`) and Story 4 tests (`29 passed`) still pass.

**How to run** (from the repo root):

```bash
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/05_ingestion.ipynb
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/test_05_ingestion.ipynb
```

**Known limitations**

- `game_events.minute_invalid` really means "minute unknown" (mostly penalty-shootout kicks), not a data error. It uses the same flag pattern as the other rules.
- Orphan rows are flagged, not removed. Each analysis has to decide whether to filter on `<fk>_found`.
- The reference date (latest match, 2026-07-06) makes the results reproducible. It is earlier than the scrape date, so `is_future` counts 520 transfers where Story 2's "today" count found 444.
- `docs/data_dictionary.md` describes the raw columns. The added columns are described in `docs/clean_schema.csv`.
- Free and undisclosed fees still can't be told apart. `fee_is_zero` only marks them.

## Sprint 1 review

**Goal met:** the dataset loads reliably, and its structure is documented.

All 12 tables load from the local dataset path. The cleaned data is saved as Parquet, the relationships between tables are documented, and 124 tests pass (21 + 25 + 29 + 49).

**Retrospective**

- *Went well:*
  - The shared "module" notebooks worked: Story 5 reuses the Story 2 sanity rules and the Story 3 links instead of copying them.
  - The real-data tests cross-check each story against the one before, for example the `_found` flags against the Story 3 orphan counts.
- *To improve:*
  - Story 2's checks depend on "today". New work should use the fixed reference date.
  - Notebooks as modules make imports slow to chain (`%run` runs everything above). This is still acceptable at this size.
- *New risks and stories to propose:*
  - Most Premier League "pressing" and tactical-style data (pressures, tackles, xG) is **not in this dataset**. It only has goals, assists, cards, minutes, lineups and events. Tactical fit will need a proxy, or a second data source. This is to be raised with the product owner when the backlog is written.
  - Wages are not in the dataset. Financial feasibility can only use market values and transfer fees.

## Carried over

- `docs/backlog.md` does not exist yet, although CLAUDE.md asks for one. It will be proposed to the product owner before Sprint 2.
