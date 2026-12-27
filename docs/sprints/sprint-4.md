# Sprint 4 — Club squad needs analysis

**Status:** Story 4.1 is done and waiting for the product owner's review. Stories 4.2 to 4.6 are not started (scope set by the
product owner, 2026-12-26).

**Sprint goal:** given a Premier League club, the system returns its top 3 to 5 recruitment needs, each with a type, a score
calculated in Python and the evidence behind it.

| # | Story | Priority | Status |
|---|---|---|---|
| 4.1 | Squad snapshot | Must | Done (2026-12-26), waiting for review |
| 4.2 to 4.6 | Depth, quality, ranked needs, backtest, thin shortlist | Must / Should | Not started |

## Story 4.1: squad snapshot

**Data as of 2026-07-06** (Transfermarkt version 679).

**Built**

- `notebooks/squad_snapshot.ipynb` (module). `squad_snapshot("Brentford", "2026-07-06")` returns the club's candidates with their
  decisions, and the conflicts. `build_snapshots` does all 20 clubs in about 2 seconds.
- `notebooks/12_squad_snapshot.ipynb` (run) and `notebooks/test_12_squad_snapshot.ipynb` (69 tests).
- `data/clean/679/squad_snapshot.parquet` and `squad_snapshot_conflicts.parquet` (gitignored). `load_squad_snapshot()` reads the first.
- `docs/squad_snapshot_report.md`, `squad_snapshot_dictionary.csv` (44 columns), `squad_snapshot_conflicts.csv`,
  `youth_club_crosswalk.csv`.

**How a player is decided**

1. Every dated table is cut at the snapshot date.
2. The latest transfer says where the player is. Without a transfer, the club listing does (or the last match, for a past date).
3. The player is `included`, `excluded` or `review`, with one of 21 reasons. `review` means the sources disagree and the data
   can't settle it. Those players are not in the squad until a person confirms.

**Results**

- 1,900 candidates at 20 clubs: 788 in a squad, 1,050 excluded, 62 to review. No player is in two squads.
- 651 conflicts recorded: 589 settled by a stated rule, 62 open.
- **The 127 listed players with a transfer elsewhere:** 72 have left (31 released, 25 moved, 15 loans ended, 1 retired). The other
  55 only moved to their own club's youth side: 53 stay in the squad and 2 are in review for other reasons.
- **The 77 arrivals that are not listed:** all 77 are now in their new club's squad.
- **Brentford:** 41 in the squad, 3 to review (Mee, Maghoma, Olakigbe). Every Brentford transfer since July 2025 was checked
  against its decision, row by row in the run notebook.
- **Past dates:** in six summers (2020 to 2025), 96.4% to 99.7% of the players a club used in its next 60 days, later arrivals left
  out, were in its snapshot.
- **15 random clubs (2026-12-26, seed 20261226):** the squads and review lists were rebuilt from the raw CSVs by a separate script
  that uses none of the project's code. It follows the same rules, so it checks the code, not the rules. All 15 matched, as did the
  saved table, and every matched FBref player with 2025/26 league minutes at those clubs has a decision. The check also found Raúl
  Jiménez (sold by Wolves in 2023, back for free in 2026) labelled a loan return. He is now a signing; no squad changed.

**Acceptance criteria**

| Criterion | Evidence in `test_12` |
|---|---|
| AC1 any club, any date | `test_one_club_equals_its_part_of_the_whole`, `test_club_names`, `test_clear_errors` |
| AC2 every player has a decision | `test_every_candidate_has_one_decision_and_reason`, `test_nobody_disappears` (recounted from the source tables) |
| AC3 transfers applied to the date | `test_boundary_day_is_applied_and_the_day_before_not`, `test_squad_follows_the_latest_transfer`, `test_named_cases` |
| AC4 conflicts recorded | `test_review_means_an_unresolved_conflict`, `test_listing_disagreements_are_all_recorded` |
| AC5 traceable | `test_transfer_rows_point_to_the_raw_file` (compared with the raw CSV) |
| AC6 missing data flagged | `test_missing_fields_match_the_empty_cells`, `test_loan_end_is_not_a_contract_date`, `test_uncovered_league_minutes_are_not_zero`, `test_minutes_match_the_feature_table` |
| AC7 no future leakage | `test_the_future_cannot_change_a_past_snapshot`, `test_past_snapshot_uses_no_undated_field` |
| AC8 known issues reconcile | `test_known_issues_reconcile` |
| AC9 reproducible, raw data unchanged | `test_same_input_same_output_and_one_squad_each`; hashes of three raw CSVs compared in the run notebook |
| AC10 documented and tested | `test_docs`; 69 tests pass |

**What the data turned out to be like**

- **The club listing is often months old.** Brennan Johnson is still listed at Tottenham after his January 2026 move.
- **The contract date is sometimes the end of a loan.** 33 players back from a loan (or in review) have one, e.g. Ji-soo Kim. The
  date is left empty.
- **Filtering on `last_season = 2025` loses players** who spent the season on loan in a league without appearance data, e.g. Toby
  Collyer. The snapshot doesn't use that filter.
- **Zero minutes can be false.** 68 squad players were at a club whose league has no appearance rows (`minutes_status = partial`),
  so their minutes are a minimum. 169 have no minutes data at all.

**Assumptions**

- A dated transfer beats the undated listing (accepted by the product owner on the plan, 2026-12-26).
- A free move back to a club left without a fee at most three years before is a loan return. The data has no loan flag, so this is
  inferred. A player the club had sold is a signing.
- A role needs 5 starts this season; otherwise the profile position is used.
- A player out on loan is excluded, because the club can't field him.

**Known limitations**

- Squads include youth-side players (`youth_side`), so they are larger than a first-team squad. Listed academy players without a
  transfer are not marked as youth.
- A past snapshot has no contract dates: the data keeps only today's. A backtest can't use them.
- A sale that Transfermarkt doesn't record looks like an open loan, so it lands in `review`.
- The data doesn't record deaths. Diogo Jota, who died in July 2025, appears in Liverpool's review list; he is not in the squad.
- Transfers after 6 July 2026 are missing.

**Open for the product owner**

- The 62 `review` players, listed in `docs/squad_snapshot_report.md`.

**Retrospective**

- *Went well:* checking Brentford's transfers by hand found a labelling error (Josh Dasilva re-signed as a free agent but was
  labelled a loan return) that the tests had missed. It now has a test.
- *To improve:* the first version showed 0 league minutes for players from leagues without data. Every "0" needs the question
  "known or unknown?".

**How to run** (from the repo root, after `05_ingestion` and `06_player_features`)

```bash
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/12_squad_snapshot.ipynb
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/test_12_squad_snapshot.ipynb
```
