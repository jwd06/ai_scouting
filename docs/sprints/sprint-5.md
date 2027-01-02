# Sprint 5 — Next-season performance projection

**Status:** In progress. Story 5.1 is done, approved by the product owner on 2027-01-01. Story 5.2 is done, approved by the
product owner on 2027-01-02. Stories 5.3 to 5.7 have not started.

**Sprint goal:** for any big-5 league player with enough minutes, the system projects next season's minutes, goals, assists, xG and xA, and the chance
that he is still in a big-5 league. It shows how large its errors were on past seasons and explains each projection.

| # | Story | Priority | Status |
|---|---|---|---|
| 5.1 | Projection dataset | Must | Done (2027-01-01) |
| 5.2 | Baselines | Must | Done (2027-01-02) |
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

## Story 5.2: baselines

**Status:** done, approved by the product owner on 2027-01-02 with a known limitation: simple baselines can underestimate breakout performances and overlook league-specific differences.

**Data:** the Story 5.1 table (Transfermarkt version 679 and the FBref-derived tables of Sprint 3). The last season is 2025/26. Transfers after the
season are not used.

**Decided by the product owner (2027-01-02):** the chance of staying gets one extra baseline, the club's league place. The two-season average is a
fixed 70/30 for every stat. They approved the design the same day.

**Built**

- `notebooks/projection_baselines.ipynb` (module). `baseline_projections()` applies the rules, `baseline_errors()` measures them, and
  `load_projection_baselines()` reads the saved file.
- `notebooks/20_projection_baselines.ipynb` (run) and `notebooks/test_20_projection_baselines.ipynb` (64 tests).
- `data/clean/679/projection_baselines.parquet` (gitignored): 335,939 rows, one per player, season, stat and rule.
- `docs/projection_baselines_report.md` and `projection_baselines_dictionary.csv`.

**Method in brief**

| Rule | Minutes, goals, assists, xG and xA | Chance of staying in the big 5 |
|---|---|---|
| `last_season` | the same total as this season | 100% for everyone |
| `position_average` | what players in that position averaged the season after | the share of that position who stayed |
| `two_seasons` | 70% of this season plus 30% of the season before | 100% if they played in the big 5 in both seasons, otherwise 70% |
| `league_place` | not used | the share who stayed from clubs that finished in the same place, counted from the bottom |

- **Averages** are learned from the train seasons only (2017/18 to 2021/22, with results up to 2022/23) and used unchanged for every later season.
- **No season before:** `two_seasons` uses this season alone for the output stats, and the row says so. For staying, an absent season does count, as 0.
- **Goalkeepers** get minutes and the chance of staying only.
- **No projection without a reason:** an empty projection says why, and is never 0.
- **Errors** are measured on the validation season only: projected from 2022/23, compared with 2023/24. All rules of a stat are checked on the
  same players.
- **The test seasons are locked.** The error functions refuse them until Story 5.4 opens them. No error was measured on them.

**Results**

Errors on the validation season. MAE is the average miss. In RMSE, one large miss counts for more than several small ones. Lower is better.

| Stat | Players | Measure | `last_season` | `position_average` | `two_seasons` | `league_place` | Lowest |
|---|---|---|---|---|---|---|---|
| Minutes | 1,583 | MAE | 707.794 | 745.480 | 689.433 | | `two_seasons` |
| | | RMSE | 901.646 | 886.313 | 882.087 | | `two_seasons` |
| Goals | 1,469 | MAE | 2.023 | 2.106 | 1.932 | | `two_seasons` |
| | | RMSE | 3.185 | 3.322 | 2.970 | | `two_seasons` |
| Assists | 1,469 | MAE | 1.677 | 1.643 | 1.630 | | `two_seasons` |
| | | RMSE | 2.464 | 2.284 | 2.323 | | `position_average` |
| xG | 1,467 | MAE | 1.499 | 1.780 | 1.439 | | `two_seasons` |
| | | RMSE | 2.459 | 2.855 | 2.311 | | `two_seasons` |
| xA | 1,467 | MAE | 1.140 | 1.316 | 1.084 | | `two_seasons` |
| | | RMSE | 1.643 | 1.848 | 1.550 | | `two_seasons` |
| Staying | 2,006 | RMSE | 0.459 | 0.409 | 0.434 | 0.355 | `league_place` |
| | | MAE | 0.211 | 0.314 | 0.237 | 0.226 | `last_season` |

- **`two_seasons` has the lowest average miss for all five output stats.** It also has the lowest RMSE for all of them but assists.
- **For staying, read RMSE first.** 1,583 of the 2,006 players stayed, so MAE rewards a rule that says "they stay" for everyone. `last_season` is
  that rule: best on MAE, worst on RMSE.
- **League place matters most near the bottom.** In the train seasons, 28% to 52% of the players stayed from the last three places, and 85% to 98%
  from the other places.
- **`two_seasons` is not a hard bar.** Moving each of its projections 30% of the way towards the position average makes its average miss smaller for
  all five output stats: minutes -5.5%, goals -4.3%, assists -6.2%, xG -2.4%, xA -4.6%. No projection uses this pull.
- **Who has a projection:** 320,355 rows have one and 15,584 have a reason why not. The largest gap is xA in 2025/26, where 191 players have no
  value to start from. `position_average` still works for them.
- **Brentford:** 20 players of 2022/23 with their 2023/24 results, and 16 players of 2025/26 projected to 2026/27, are in the report.

**Checks**

- **Hand check:** Ivan Toney's minutes, goals and assists, projected from 2022/23 with `last_season` and `two_seasons`, were recomputed from the raw
  CSV files with plain pandas. They are equal. For example, 20 goals and 12 the season before give 17.6.
- **Separate calculation:** all projections of a random sample of 300 player-seasons, plus a few with missing values, are equal when recomputed row
  by row without the module's functions.
- **No look-ahead:** with every result outside the train seasons removed, every projection stays the same.
- **Other tables unchanged:** the run notebook compares the hash of every other file in `data/clean/` before and after.
- **Deliberate errors.** Each was put into a scratch copy of the module, and each made tests fail. This was done with the 55 tests there were then.
  Nine more came after the reviews.

| Error put in | Caught by |
|---|---|
| averages learned from all splits | 15 tests, among them `test_no_result_outside_train_is_used` |
| weights swapped (0.3 and 0.7) | 10 tests, among them `test_two_seasons_is_70_30` |
| a missing season before averaged in as 0 | 10 tests, among them `test_no_season_before_uses_this_season_alone` |
| goalkeepers kept in the goals average | 2 tests |
| leavers counted as 0 output | 7 tests |
| test lock of the error functions removed | 3 tests |
| rules scored on different players | 1 test |
| `two_season_errors` measures `last_season` | 2 tests |
| errors read every split (made-up data only) | 7 tests |
| test lock of the demo removed (made-up data only) | 1 test |
| demo ignores a second club | 6 tests |
| demo ignores the club of the season before | 5 tests |
| demo shows the xG result of any club | 4 tests |
| report names the highest MAE as the lowest | 1 test, added because no test caught it at first |

Two errors were tried on made-up data only, so that no error on a test season could be seen.

**Acceptance criteria** (in `docs/backlog.md`)

| Criterion | Evidence in `test_20` |
|---|---|
| AC1 a projection or a reason, counts add up | `test_every_player_has_every_baseline`, `test_every_row_has_a_projection_or_a_reason`, `test_projections_equal_a_separate_calculation`; the table "Who has a projection" in the report |
| AC2 each projection equals its rule | `test_projections_equal_a_separate_calculation`, `test_two_seasons_is_70_30`, `test_toney_2022_by_hand` |
| AC3 averages from train only | `test_no_result_outside_train_is_used`, `test_later_results_do_not_change_the_averages` |
| AC4 goalkeepers, missing never 0 | `test_goalkeepers_get_minutes_and_staying_only`, `test_missing_value_this_season_is_empty_with_a_reason`, `test_missing_stat_the_season_before_uses_this_season_alone`, `test_missing_this_season_2025` |
| AC5 validation errors on the same players, no test-season error | `test_errors_by_hand`, `test_all_baselines_use_the_same_players`, `test_real_validation_errors`, `test_only_validation_is_open`, `test_results_of_the_test_seasons_do_not_change_the_validation_errors` |
| AC6 Brentford, one player by hand | `test_demo_values_order_and_columns`, `test_demo_of_the_last_season_has_no_result`, `test_demo_refuses_the_test_seasons`; hand check in `20_projection_baselines` |
| AC7 documented, earlier tables unchanged, tests pass | `test_docs`, `test_saved_docs_are_what_the_module_writes`; hashes in `20_projection_baselines`; full run below |

**Full test suite:** 1,090 tests in 19 test notebooks, `test_02` to `test_20`: 1,021 + 5 + 64.

- 1,021 were counted at Story 5.1.
- 5 were added to older notebooks on 2027-01-01, when player values from the second source were limited to Brentford (`docs/sprints/sprint-3.md`).
- 64 are new in this story (`test_20`).

The last full run was on 2027-01-02, after the fixes of the final review: 1,090 passed, 0 failed. Later that day one sentence of the Story 5.1 report was
corrected, with a check in `test_19`. Then `test_17`, `test_19` and `test_20` were run again, and all passed.
One line of `test_17` changed, from 17 modules to 18, because there is a new module.

**Known limitations**

- **Accepted by the product owner (2027-01-02):** simple baselines can underestimate breakout performances and overlook league-specific differences.
  The points on few minutes the season before and on `league_place` below are examples.
- **One validation season.** Small gaps between rules may not repeat.
- **Age, injuries and transfers are ignored.** That is the point of a baseline.
- **The length of a season is ignored.** Ligue 1 went from 38 to 34 games in 2023/24, which affects 406 of the 2,006 validation players.
- **`league_place` ignores the league.** Every player at a third-last club gets a 51.6% chance of staying. In the train seasons, the share who stayed from
  there was 78.6% in the Bundesliga, 74.2% in Ligue 1, 38.5% in La Liga, 36.3% in Serie A and 30.5% in the Premier League. In the Bundesliga and Ligue 1
  that club normally gets a play-off; in the other leagues it goes straight down.
- **The validation season is unusual for `league_place`.** Ligue 1 went from 20 to 18 clubs after 2022/23. None of the 22 players at its third-last club
  stayed (the rule says 51.6%), and 27.3% of the 22 at the fourth-last club did (the rule says 84.6%).
- **A season before with few minutes still counts 30%.** Igor Thiago scored 22 goals in 2025/26, after 169 minutes and no goals the season before.
  So `two_seasons` gives 15.4.
- **Some 2025/26 xG is our own estimate:** 188 of the 1,830 `last_season` xG projections from 2025/26 use one in part or in full.
- **The averages can go out of date.** They rest on the results of 2018/19 to 2022/23.
- **Errors for minutes, goals, assists, xG and xA leave out players who left the big 5,** because those have no result.
- **Some Brentford xG is blank in the demo,** because of the licences, because the player's club in that season can't be checked, or because
  the value is missing.
- **Errors on the train seasons were seen** while the design was prepared, to compare the fixed 70/30 with two other ways. The rules did not change
  after the validation errors were measured.
- The limits of the Story 5.1 table apply here too.

**Retrospective**

- *Went well:* the lock on the test seasons was written together with the functions that measure errors, so no test-season error was seen. The
  deliberate errors showed that a wrong sentence in the report could pass every test, so a test now writes the docs again and compares them.
- *To improve:* the review found a false sentence in the report. It said that the data doesn't show who left after 2025/26, but the transfer file
  has moves up to early July 2026. It also found "the largest gap" typed in and not computed, which the Story 5.1 retrospective had warned about.
  Both are fixed and have tests.
- *To improve:* the plan expected 38 new tests and there are 58, so its count was out of date again. (The final review added 6 more: 64.)
- *To improve:* the final review found that `league_place` mixes leagues with different relegation rules. The design had missed it.
- *Note:* the Story 5.1 table is not in git and was missing on this checkout. Running `19_projection_data` built it again, and it matched the
  Story 5.1 report.
- *Corrected at the review:* `docs/projection_dataset_report.md` (Story 5.1) said "later transfers are not in the data", which was not right for the same
  reason. At the product owner's request it now says that transfers after the season are not used. No number changed.
- **Questions for Story 5.3:**
  - How much better than `two_seasons` must a model be? If it wins by no more than the pull towards the average does, it may have learned only that.
  - Which measure decides, MAE or RMSE? For assists and for staying they pick different rules. This should be settled before any model is compared.
  - For staying, `league_place` is the rule to beat on RMSE. Does a model add anything to where the club finished?
  - Caution: on this validation season, a model that correctly learns the difference between leagues may look no better than `league_place`, because
    Ligue 1 shrank that year. So look at the errors for staying by league as well.
- **Questions for Story 5.4:**
  - Do the gaps between the rules hold on the two test seasons? The validation season is only one.
  - What should be reported for the chance of staying, besides MAE and RMSE? MAE alone rewards saying that everyone stays.

**How to run** (from the repo root, after `19`)

```bash
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/20_projection_baselines.ipynb
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/test_20_projection_baselines.ipynb
```
