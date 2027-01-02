# Design: projection baselines (Sprint 5, Story 5.2)

Status: approved by the product owner on 2027-01-02. Data: the Story 5.1 table (Transfermarkt version 679, Sprint 3 FBref tables).
Figures marked "train" were measured on the train seasons only while this was prepared. The build recomputes them.

## Intent

Simple projections of next season, so that the XGBoost models of Story 5.3 have to prove they are worth using. Where a model
can't beat the best simple method for a metric, the simple method makes that projection.

**Success:** every player in the 5.1 table has each simple projection or a stated reason why not, and the report shows how far
each one misses on the validation season.

## Decided by the product owner (2027-01-02)

- **Staying gets one extra baseline:** the share who stayed by the club's league place. The three in the story barely test a model there.
- **The two-season average is a fixed 70/30** for every metric.
- From `CLAUDE.md`: last season, position average and weighted average of two seasons; minutes, goals, assists, xG, xA and staying;
  goalkeepers get minutes and staying only.

## Goals, non-goals, anti-goals

- **Goals:** the baselines, their projections for every row, validation errors, a Brentford demo, tests, documentation.
- **Non-goals:** models (5.3), errors on the test seasons (5.4), choosing the method for each metric (5.3), lookup by name (5.6).
- **Anti-goals:** looking at a test-season error; a missing value shown as 0; a change to an approved table.

## Approaches considered

Average miss per player (MAE), train:

| Approach | Minutes | Goals | Assists | Trade-off |
|---|---|---|---|---|
| **1. Fixed 70/30 (chosen)** | 683 | 1.91 | 1.62 | One rule, checkable by hand, and what the story asks for. |
| 2. Best weight per metric, learned from train | 681 | 1.91 | 1.61 | Five weights to explain, for almost no gain. |
| 3. 70/30, pulled 30% towards the position average | 657 | 1.83 | 1.54 | Tougher bar, but goes beyond the story and is harder to explain. |

The cost of 1: a model could beat it just by learning the pull in 3. The report says so, so that a narrow win in 5.3 is read with care.

## The baselines

| Baseline | Minutes, goals, assists, xG, xA | Chance of staying |
|---|---|---|
| `last_season` | this season's total | 100% for everyone |
| `position_average` | average next-season total of the position group | share of the position group who stayed |
| `two_seasons` | 0.7 × this season + 0.3 × the season before | 100% if he was in the big 5 in both seasons, else 70% |
| `league_place` | none | share who stayed from that place, counted from the bottom |

- **Totals, not rates.** "If he plays in the big 5": output is learned from, and compared with, players who stayed, bench players included (0).
- **Averages are learned from `train` rows only** and used unchanged for every later season. Output averages for goals, assists, xG and
  xA leave out goalkeepers.
- **No season before** (21% of train rows): `two_seasons` uses this season alone, and the row says so. An absent season is not averaged in
  as 0. The same goes for a `prev_` value that is missing, such as xG before 2017/18.
- **Staying is different.** Not being in the big 5 the season before is a real 0, so it does count. Typical miss (RMSE), train: last season 0.423,
  two seasons 0.400, position average 0.383, league place 0.317.
- **This season's value is missing** (xA for 191 outfield players of 2025/26, xG for 3): no `last_season` or `two_seasons` projection, with the
  reason. `position_average` still works.
- **No look-ahead.** Only features of the row and train averages are used. No `next_` column of a validation, test or project row is read to make a projection.

## Errors

- MAE and RMSE per metric and baseline, on **validation** (features 2022/23, results 2023/24) only. The function refuses `test` unless asked
  explicitly, so that 5.4 is the first to open it.
- All baselines of a metric are compared on the same players: those with a known result and a projection from every baseline. The number left out is shown.
- The two-season errors are also split by players with and without a season before.
- For staying, MAE rewards saying "he stays" for everyone (train: 0.179, against 0.201 for league place), so the report puts RMSE first there.
  What else to report is left to Story 5.4.

## Files

- `notebooks/projection_baselines.ipynb`: settings and functions only.
- `notebooks/20_projection_baselines.ipynb`: builds, checks, shows Brentford, saves.
- `notebooks/test_20_projection_baselines.ipynb`: pytest through ipytest, written before the functions.
- `data/clean/679/projection_baselines.parquet` (gitignored): one row per player, season, metric and baseline, with the projection, what it is
  based on, and the reason when it is empty.
- `docs/projection_baselines_report.md` and `docs/projection_baselines_dictionary.csv`. The report holds the learned averages, validation errors,
  coverage, demo and limitations.
- **Updated:** `docs/backlog.md`, `docs/sprints/sprint-5.md`, the Sprint 5 status in `CLAUDE.md`, `README.md`, `ci.yml`, and the module count in
  `test_17` (17 to 18).

The 5.1 table is not on this checkout, so `19_projection_data` is run first to rebuild it.

## Acceptance criteria

1. Every row of the 5.1 table has, for each metric and baseline, a projection or a stated reason. The counts add up.
2. Each projection equals the rule above, recomputed by a separate check.
3. Averages come from `train` only: changing any validation, test or project result changes no projection.
4. Goalkeepers have minutes and staying only. A missing value is never 0.
5. MAE and RMSE are reported for every metric and baseline on validation, on the same players, whatever the result. No test-season error is computed.
6. Brentford is shown: 2022/23 with its 2023/24 results, and 2025/26 projected to 2026/27. One player is checked by hand.
7. Every column is documented, tables of earlier stories are unchanged (hashes compared), and all tests pass, old ones included.

## Known limitations

- No adjustment for season length: Ligue 1 stopped after 28 games in 2019/20 and has had 34 instead of 38 since 2023/24, which affects validation.
- Age, injuries and transfers are ignored. That is the point of a baseline.
- Train averages are 2018/19 to 2022/23 results. If football changes, they go stale.
- On train rows, the position and league-place averages include the player's own result. No error is reported on train.

## Left to the builder (my calls, correct any you disagree with)

Names of columns and functions, report layout, and two rules above: staying counts an absent season as 0, and errors use the same players for
every baseline. In the demo, xG and xA stay blank for players with big-5 minutes at another club, as in 5.1, because of the licences.
