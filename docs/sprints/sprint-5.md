# Sprint 5 — Next-season performance projection

**Status:** In progress. Story 5.1 is done, approved by the product owner on 2027-01-01. Stories 5.2 to 5.7 have not started.

**Sprint goal:** for any big-5 league player with enough minutes, the system projects next season's minutes, goals, assists, xG and xA, and the chance
that he is still in a big-5 league. It shows how large its errors were on past seasons and explains each projection.

| # | Story | Priority | Status |
|---|---|---|---|
| 5.1 | Projection dataset | Must | Done (2027-01-01) |
| 5.2 | Baselines | Must | Not started |
| 5.3 | XGBoost models | Must | Not started |
| 5.4 | Evaluation | Must | Not started |
| 5.5 | Explanations | Must | Not started |
| 5.6 | Prediction pipeline | Must | Not started |
| 5.7 | Projections beside the shortlist | Should | Not started |

**Decided by the product owner (2027-01-01):** project both the output if the player plays in the big 5 and the chance that he is still there
(option C, a sixth projection). Build the dataset as a separate table that reuses the Sprint 2 and 3 functions.

## Story 5.1: projection dataset

**Data:** Transfermarkt version 679 and the FBref-derived tables of Sprint 3. The last season is 2025/26.

**Built**

- `notebooks/projection_data.ipynb` (module). `build_projection_data()` makes the table and an audit. `load_projection_data()` reads the saved file.
- `notebooks/19_projection_data.ipynb` (run) and `notebooks/test_19_projection_data.ipynb` (73 tests).
- `data/clean/679/projection_dataset.parquet` (gitignored): 17,681 rows and 84 columns (72 features and labels, 12 results).
- `docs/projection_dataset_report.md` and `projection_dataset_dictionary.csv`.

**Method in brief**

- **One row** per player and season with 450 or more big-5 league minutes, 2017/18 to 2025/26.
- **Cut-off:** 30 June, or the last big-5 league game if later (2 August 2020). Features use nothing after it. The date decides, not the season label.
- **Results** come from the next season's full data, by a separate path. Features and results never share a step.
- **What happened next:** `played`, `bench`, `other_league`, `not_seen` or `unknown`. An unknown result is empty, never 0.
- **Shrunk rates** take the position average from seasons up to the row's own only.
- **2025/26 xG and xA** come from Understat and are divided by a measured factor, to put it on Opta's scale. Estimated xG is not divided
  and runs slightly low (see Results).
- **Model inputs:** `model_input_columns()`. It leaves out keys, labels, results and the `scale` columns (raw values, factors, estimated share, minutes with an xA).
- **Splits in time order:** train 2017/18 to 2021/22, validation 2022/23, test 2023/24 and 2024/25, project 2025/26.

**Results**

| split | rows |
|---|---|
| train | 9,797 |
| validation | 2,006 |
| test | 3,906 |
| project | 1,972 |

- Of 15,709 rows with a known result, 12,739 (81.1%) were still in the big 5 the season after.
- `played` and `bench` are in the big 5. `not_seen` is 2,269 rows. For 1,459 of them the club had left the big 5. Second divisions are not in the data.
- Scale factors (95% interval): xG 1.085 (1.065 to 1.105), npxG 1.105 (1.085 to 1.125), xA 1.119 (1.100 to 1.140), on 1,296 players.
- 181 rows of players who played have no next-season xG or xA: 15 have no accepted FBref match, 166 have 2025/26 minutes without full provider values.
- **Estimated xG runs slightly low:** on the 2,401 FBref rows of 2025/26 with both, the Story 3.4 estimates add up to 0.96 of the rescaled provider values.
- **Experience drifts with the calendar:** the highest `career_seasons` goes from 6 (2017/18) to 14 (2025/26), and the mean `career_minutes` from
  8,859 to 11,931. Per split, the mean goes from 10,271 (`train`) to 11,931 (`project`).
- **Missing xG in the second test season is not random:** in 2024/25, the 168 players without `next_xg` played 1,168 minutes the season after on
  average, against 1,714 for the other 1,341.
- **`prev_minutes` is 0 in 3,927 rows.** 3,131 of them have no league minutes in another league of the data either.
- **Brentford:** 16 players of 2024/25, shown with their 2025/26 results in the report.

**Checks**

- **Hand check:** minutes, goals, assists, age and next season's minutes, goals and assists of all 16 Brentford rows, recomputed from the raw CSV files
  with plain pandas, are equal.
- **No look-ahead:** for 2019, 2021 and 2024, the features are identical when built from data cut at the cut-off, from data with invented later
  rows, and from data with the later rows removed by separate code in the test.
- **Other tables unchanged:** the run notebook compares the hash of every other file in `data/clean/` before and after.
- **Deliberate errors.** Each was put into a scratch copy of the module, and each made tests fail:

| Error put in | Caught by |
|---|---|
| cut-offs 60 days late | 3 tests |
| the cut itself 60 days late | 7 tests, among them look-ahead 2019, 2021 and 2024 |
| position averages over all seasons | 7 tests, among them look-ahead 2019, 2021 and 2024 |
| today's profile position instead of the lineups | 2 tests |
| players who left set to 0 | 3 tests |
| the wrong Story 3.4 xG column | 2 tests |
| no cut in the season features; apps, games, valuations or FBref left uncut; scope without the cut-off | at least 1 test each |
| xG estimates used in every season; career seasons counted by date; goals or xA over the wrong minutes; the factor in every season; the earliest market value instead of the latest | at least 1 test each |

**Acceptance criteria** (in `docs/backlog.md`)

| Criterion | Evidence in `test_19` |
|---|---|
| AC1 one row, everyone counted (exception: 252 FBref player-seasons without an accepted match are counted apart, because they may overlap with players in the table) | `test_one_row_per_player_season`, `test_real_scope_adds_up`, `test_scope_and_left_out`, `test_real_unmatched_fbref_rows_are_counted` |
| AC2 no look-ahead | `test_features_ignore_everything_after_the_cutoff` (2019, 2021, 2024), `test_the_cut_removes_everything_later_from_every_table`, `test_prior_uses_no_later_season`, `test_nothing_that_describes_today_is_loaded` |
| AC3 results recomputed separately | `test_results_equal_a_plain_sum_of_the_next_season` |
| AC4 leavers empty, bench 0, 2025/26 no result | `test_leavers_are_empty_and_bench_players_are_zero`, `test_projection_rows_have_no_result`, `test_last_season_has_no_result` |
| AC5 splits in order | `test_every_season_has_one_split_in_order` |
| AC6 missing data flagged and counted | `test_missing_value_and_birth_date_stay_empty`, `test_missing_xg_results_are_known`, `test_report_says_why_results_are_missing`; the "Missing data" table of the report |
| AC7 one xG scale | `test_real_factors`, `test_real_2025_has_the_factors`, `test_only_understat_values_are_rescaled`, `test_report_numbers_for_the_next_stories` |
| AC8 share who stayed | `test_stay_shares_count_only_known_rows`, `test_age_groups_go_by_completed_years` |
| AC9 Brentford, checked by hand | hand check in `19_projection_data` |
| AC10 documented, earlier tables unchanged, tests pass | `test_every_column_is_documented`, `test_model_inputs_leave_out_keys_labels_scale_columns_and_results`, `test_real_league_games`, `test_docs`; hashes in `19_projection_data`; full run below |

**Full test suite:** 1,021 tests pass in 18 test notebooks, `test_02` to `test_19`: 948 older ones and 73 new ones (2027-01-01). One line of `test_17` changed, from 16 modules to 17, because there is a new module.

**Known limitations**

- **Minutes of stayers are a bit optimistic.** A player injured all season is often in no matchday squad, so he counts as not staying.
- **`not_seen` mixes several things:** relegated with his club, moved to a league we don't have, or injured and never named.
- **`bench` can be a player who left early.** 106 of the 233 were named in 3 or fewer squads.
- **The second test season has gaps in xG and xA:** 166 rows of 2024/25 (see Results).
- **`next_xg` and `next_xa` cover FBref minutes,** which usually differ a little from `next_minutes`; gaps above 10% are mostly for players with few minutes.
- **One scale factor per stat is used for all positions.**
- **Estimated xG runs slightly low** (0.96 of the provider values). This affects the rows with `xg_estimated_share` above 0.
- **Experience drifts with the calendar,** because counting starts in 2012/13.
- **Missing `next_xg` in 2024/25 is not random:** those players played less the season after.
- **`prev_minutes` = 0 also covers players from leagues or divisions we don't have.**
- **The source has the wrong club** on 109 appearances of 2018/19. This makes 3 features wrong in 7 rows (proposed story P9).
- **Two rows have far fewer Transfermarkt than FBref minutes** (listed in the report by player ID).
- **2017/18 rows have no `prev_xg` or `prev_xa`.**
- **No injuries, wages, contract dates or summer transfers.**
- While the design was prepared, totals of next-season results were seen for every season, the test seasons included. No link between a
  feature and a result was examined.

**Retrospective**

- *Went well:* building the look-ahead tests three ways meant a late cut could not pass unnoticed. A check on real data found that some players
  came out twice when no player of a season was FBref-only; the made-up data had not shown it.
- *To improve:* the first plan's test count was out of date by the end. Reviews found FBref rows that were in no count, and one sentence in the
  report that the build did not compute. Every sentence in a report should come from a computed number.
- **New risks and questions for the next stories:**
  - The chance of staying is a probability. MAE and RMSE alone may not say how good it is. Story 5.4 should decide what else to report.
  - Stories 5.2 and 5.3 take model inputs from `model_input_columns()`. The list of non-result columns also holds IDs, names and raw values.
  - A two-season average (Story 5.2) should use `prev_in_big5`, so that a `prev_minutes` of 0 is not averaged in as a season without playing.
  - Story 5.3 must allow for experience values that are higher in `project` than in most of `train`.
  - Story 5.3 must allow for `next_xg` and `next_xa` covering FBref minutes when it turns them into rates.
  - Story 5.4 must allow for the missing xG and xA of the second test season. The players without them played less.
- **Proposed for the backlog:** P9, correct the club on the 2018/19 appearances (Could).

**How to run** (from the repo root, after `05`, `06`, `08`, `09`, `10` and `11`)

```bash
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/19_projection_data.ipynb
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/test_19_projection_data.ipynb
```
