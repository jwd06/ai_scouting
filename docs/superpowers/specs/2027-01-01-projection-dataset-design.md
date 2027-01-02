# Design: projection dataset (Sprint 5, Story 5.1)

Status: approved by the product owner on 2027-01-01. Data: Transfermarkt version 679 and the Sprint 3 FBref tables.
Counts marked "about" come from exploration. The build recomputes them.

## Intent

A club buys next season's output, not last season's. Sprint 5 projects it. Story 5.1 makes the table every later story
learns from: one row per player per season, holding what was known at the end of that season and, next to it, what the
player did the season after.

**Success:** Stories 5.2 to 5.6 can read one file and need no other join, and a test shows that later data can't change
any feature.

## Decided by the product owner

- **Players who leave the big 5 (option C):** project both the output *if he plays in the big 5* and the *chance that he
  is still there*. This adds a sixth projection to the sprint.
- **Build (approach 1):** a separate table that reuses the existing functions. Nothing from Sprints 1 to 4 changes.
- **Working method:** one worktree per story, one story at a time.
- From `CLAUDE.md`: big-5 leagues, 450 or more league minutes, features from 2017/18 to 2025/26, chronological splits,
  missing data flagged and never guessed.

## Goals, non-goals, anti-goals

- **Goals:** the table, its dictionary, a short report, tests, a Brentford demo.
- **Non-goals:** baselines, models, SHAP, projections, and fixing the leaks in `player_season_features`.
- **Anti-goals:** a feature that knows the future; an unknown result stored as 0; a change to an approved table.

## Approaches considered

| Approach | Trade-off |
|---|---|
| **1. Separate table, reusing Sprint 2 and 3 functions (chosen)** | Approved results stay fixed and tested code is reused. Shrunk rates exist in two versions, which the docs explain. |
| 2. Fix the shared feature table | One version of everything, but approved numbers change and Sprints 3 and 4 must be re-run and re-checked. |
| 3. Small table straight from the cleaned data | Easiest to check, but rewrites tested logic (mid-season moves, FBref matching). |

## The rows

- **Key:** `player_id`, `season`.
- **In scope:** 450 or more big-5 league minutes that season, added up over his big-5 clubs, from Transfermarkt. That is
  17,681 rows, 1,972 of them from 2025/26.
- **Left out, counted by season and reason:** under 450 minutes, and minutes in FBref but no Transfermarkt rows (32 of them
  with 450 or more, e.g. Benzema 2020/21; backlog P4). Players with minutes in other leagues only are counted separately.
- **Goalkeepers** are in, and marked. Later stories project only their minutes and their chance of staying.

| `split` | Season of the features | Season of the results | Rows |
|---|---|---|---|
| `train` | 2017/18 to 2021/22 | 2018/19 to 2022/23 | 9,797 |
| `validation` | 2022/23 | 2023/24 | 2,006 |
| `test` | 2023/24 and 2024/25 | 2024/25 and 2025/26 | 3,906 |
| `project` | 2025/26 | 2026/27, unknown | 1,972 |

## What was known: the features

**Cut-off (`as_of_date`):** 30 June, or the last big-5 league game if later (2 August 2020). This is the Story 4.5 rule.

| Group | Columns |
|---|---|
| Player | age on the cut-off date; position and position group from that season's lineups |
| This season, big-5 league | minutes, appearances, starts, start rate, share of the club's minutes; goals, assists, xG, npxG, xA, shots, shots on target: totals, per 90 and shrunk per 90 |
| Other games | minutes in cups, in Europe and in other leagues |
| Season before | the same big-5 minutes, goals, assists, xG and xA, plus minutes in other leagues, and whether he was in the big 5 |
| Experience | career minutes, league minutes, European minutes and seasons, up to this season |
| Club | final rank, places from the bottom, league size, points and goal difference per game, goal difference with him on the pitch, number of clubs that season |
| Market value | latest value on or before the cut-off, and its age in days |

**How leaks are kept out**

- **Games after the cut-off are not counted**, for example the August 2020 European games, or the autumn of a league that
  plays by calendar year. Experience starts in 2012/13, the first season in the data.
- **Shrunk rates** use averages from seasons up to the row's own, starting in 2017/18. The existing formulas are reused.
- **Position** comes from that season's lineups, not today's profile.
- **Not used**, because they describe today: listed club, contract date, profile position, caps, current market value.
- **Relegation** is not read from the next season's fixtures, which don't exist yet for 2026/27. Places from the bottom
  stands in: the bottom two always went down in 2017/18 to 2024/25, and third from bottom in 73% of cases.
- **Advanced stats** (key passes, progressive passes, tackles) are left out, because 2025/26 has only its first half.

## What happened next: the results

| `next_status` | Meaning | `next_stayed` | Minutes and output |
|---|---|---|---|
| `played` | big-5 league minutes | yes | filled |
| `bench` | in a big-5 league matchday squad, never played | yes | 0 |
| `other_league` | seen only in another tracked league | no | empty |
| `not_seen` | no trace in our league data | no | empty |
| `unknown` | 2025/26 rows | empty | empty |

The first status that fits is used, in that order. About 12,700 of the 15,709 past rows stayed (81%).

- **Results:** `next_minutes`, `next_goals`, `next_assists`, `next_xg`, `next_xa`. Also his next league and its games per
  club, because 34 and 38 games, or Ligue 1's shortened 2019/20, don't give the same chance to play.
- **Source:** Transfermarkt for minutes, goals and assists; FBref tables for xG and xA. About 54 players have next-season
  minutes in FBref only. They take minutes and goals from there, marked in `next_source`. Their assists stay empty,
  because Transfermarkt counts about 10% more assists than FBref.
- **xG and xA results come from a provider only.** Where 2025/26 has none, or only for part of his minutes, the result is
  empty. A model estimate is never used as a result to test against.

## Putting 2025/26 on the same scale

2025/26 xG and xA come from Understat, earlier seasons from Opta. All 2025/26 values are divided by a factor so that the
whole table is on Opta's scale. The factors are computed in the build, on players with 450 or more minutes in the
first-half Opta table:

| | Measured by | Factor (95% interval) |
|---|---|---|
| xG | xG per shot | 1.085 (1.065 to 1.102) |
| npxG | npxG per shot | 1.105 (1.084 to 1.129) |
| xA | xA per key pass | 1.119 (1.099 to 1.142) |

Measuring per shot and per key pass takes out the 2% more shots these players had over the full season. The plain per-90
gaps are 1.106 for xG and 1.146 for xA. The original values and the factor are kept beside the rescaled ones.

**2025/26 features without a provider:** xG uses the Story 3.4 estimate, which is already on Opta's scale before its
Understat factor, and is flagged. Its model was trained on seasons up to 2024/25, so it doesn't leak. xA has no estimate
and stays empty for 174 players.

## Files

- `notebooks/projection_data.ipynb`: settings and functions only. `build_projection_data()`, `load_projection_data()`.
- `notebooks/19_projection_data.ipynb`: builds, checks, shows Brentford, saves. Target: under 2 minutes.
- `notebooks/test_19_projection_data.ipynb`: pytest through ipytest.
- `data/clean/679/projection_dataset.parquet` (gitignored).
- `docs/projection_dataset_report.md` and `docs/projection_dataset_dictionary.csv`. FBref player values appear for the
  Brentford demo only, because the licences allow no redistribution.
- **Updated:** `docs/backlog.md` and `CLAUDE.md` (Sprint 5 stories and the sixth projection), `docs/sprints/sprint-5.md`
  (new), `README.md`, `ci.yml`, and the name check in `test_17`, which expects 16 modules and will expect 17.

Number 18 is taken by `test_18_cross_story`. The worktree gets its own copy of `data/`, because data is not in git.

## Acceptance criteria

1. One row per player and season. Rows in scope plus rows left out add up to every player-season with big-5 league minutes
   in either source.
2. **No look-ahead:** features rebuilt from data cut at the cut-off date are identical, for at least a past summer, the late
   2020 one and 2024. Invented later rows change nothing.
3. Each result equals the next season's totals recomputed from the cleaned tables by a separate check.
4. Players who left have empty results, never 0. Bench players have 0. 2025/26 rows have no result at all.
5. Splits are in chronological order and every row has one.
6. Missing data is flagged and counted per column and season.
7. 2025/26 xG and xA are on Opta's scale, and the report shows the factors with their intervals.
8. The report gives the share of players who stayed by season, age group, position and place in the table.
9. Brentford 2024/25 is shown with its 2025/26 results and checked by hand.
10. Every column is documented. Tables of Sprints 1 to 4 are unchanged (hashes compared). All tests pass, old ones included.

## Known limitations

- **Minutes are a bit optimistic.** A player who misses a whole season injured is often in no matchday squad, so he counts
  as not staying (e.g. Kulusevski 2025/26). The report says how many were `not_seen`.
- **`bench` can be a player who left early:** one August matchday squad is enough. The report counts those with 3 or fewer.
- **La Liga 2018/19 lineups cover 87% of games**, so a few bench players there may be missed.
- The chance of staying is about the league, not the club: a transfer between big-5 clubs counts as staying.
- No injuries, wages, contract dates or summer transfers.
- One factor per stat is used for all positions. The gap differs a little between them.
- While preparing this design I saw totals of next-season results for every season, including the test ones. No link between
  a feature and a result was examined.

## Left to the builder

Column names beyond those above, the order of columns, how functions are split, report layout, and the seed and number of
draws for the intervals.
