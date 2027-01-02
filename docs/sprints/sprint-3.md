# Sprint 3 — Second data source

**Status:** Done (2026-12-25). All five stories are built and tested. The product owner decided D1 to D5 on
2026-12-25, and Stories 3.2 to 3.5 were built on them. The product owner approved the sprint at the review (see
"Product owner's sprint review" at the end).

**Sprint goal:** add the stats the Transfermarkt dataset lacks (xG, xA, passing, defending, pressing), join them to
`player_season_features`, and trust them as much as the existing data, so that a request like "presses well" can be scored.

## Scope decisions (product owner, 2026-12-24)

| Question | Decision |
|---|---|
| Which kinds of sources count as candidates? | Free and open data, and Kaggle datasets. API tiers that need a key, and paid APIs, are out of scope. |
| Which leagues must the source cover? | The Premier League and the other big-5 leagues (GB1, ES1, L1, IT1, FR1), 2019/20 to 2025/26, with Brentford 2025/26. |

## Stories

| # | Story | Priority | Status |
|---|---|---|---|
| 3.1 | Spike: choose a second data source | Must | Done (decisions D1 to D5, 2026-12-25) |
| 3.2 | Ingest the second source | Must | Done |
| 3.3 | Match its players to Transfermarkt | Must | Done |
| 3.4 | Season-level xG estimate (changed by D4) | Should | Done |
| 3.5 | Defending and pressing features | Should | Done |

The full stories and acceptance criteria are in `docs/backlog.md`.

## Story 3.1: spike

**Revision (2026-12-24).** A cross-check of the first version found five problems, and all five are fixed here:

1. Six Kaggle datasets had been downloaded but never written up. Two of them change the recommendation:
   - `emrey3lmaz` has xA, tackles by third and recoveries in every season from 2017/18 to 2024/25.
   - `chuongtrinh` has full-season 2025/26 xG and xA from Understat and SofaScore.
2. `robots_allows` used Python's `urllib.robotparser`, which applies the first matching rule and has no wildcards. It
   read FotMob's `Allow: /` followed by `Disallow: /api/*` as allowing `/api/`. So every earlier run of the notebook
   (at least two) requested `https://www.fotmob.com/api/leagues?id=47` once, and so did the cross-check's re-probe. It now follows RFC 9309,
   and FotMob's API is no longer requested.
3. Some numbers had been computed by hand: the La Liga 2020/21 gap, and which 2025/26 version is the last with xG. They
   now run in the notebook.
4. The notebook's saved outputs came from a different run than the evidence files: WhoScored answered 200 in one and 403
   in the other. The notebook has been run once more from top to bottom, so the outputs, the CSV and the docs agree.
5. The docs had small inconsistencies (fixed; see the list in the sprint review below).

**Built**

- `notebooks/source_probe.ipynb` holds only settings and functions (it stands in for a module). It runs `ingestion.ipynb`
  and reuses `md_table`, `DOCS_DIR` and `load_clean`.
  - Settings: `USER_AGENT` (generic, no personal details), `ROBOTS_AGENT`, `REQUEST_TIMEOUT`, `REQUEST_PAUSE`,
    `SECOND_SOURCE_DIR`, `BIG5`, `COMP_NAMES`, `STATSBOMB_BIG5`, `TARGET_SEASONS`, `PROXY_MIN_MINUTES` (900),
    `FILLED_SHARE`, `MIN_GAME_PLAYER_MINUTES` (1,800), `JOIN_MINUTES_TOLERANCE` (10%), `JOIN_MINUTES_FLOOR` (45),
    `NEEDED_STATS`, `KNOWN_SITES`.
  - Functions:

    | Area | Functions |
    |---|---|
    | Stat coverage | `normalise_column`, `stat_coverage`, `filled_stat_groups` |
    | Reachability | `now_utc`, `robots_groups`, `robots_pattern_matches`, `robots_allows`, `page_note`, `evidence_row`, `http_get`, `probe_site` |
    | StatsBomb | `season_start_year`, `statsbomb_coverage`, `season_completeness`, `fetch_json`, `statsbomb_big5_seasons` |
    | Kaggle | `sources_named`, `kaggle_metadata`, `kaggle_path`, `read_table`, `comp_to_tm`, `to_number`, `table_profile`, `version_history` |
    | Trust checks | `league_totals`, `tm_league_totals`, `tm_game_gaps`, `joined_provider_check`, `compare_totals`, `position_group`, `pressing_proxy_correlations` |
    | Saving | `md_ready`, `write_evidence` |

- `notebooks/07_second_source_spike.ipynb` probes every candidate (about 1.5 minutes once the Kaggle files are cached;
  network needed). Its sections:
  1. reachability;
  2. 13 Kaggle datasets, with the sites each description names;
  3. 21 FBref-derived season tables: profiles, coverage matrix, the `hubertsidorowicz` 2025/26 versions, Brentford,
     totals against Transfermarkt, and Transfermarkt's own game-by-game gaps;
  4. the joined Understat and SofaScore columns in `chuongtrinh`;
  5. pressing stand-ins;
  6. StatsBomb;
  7. Wyscout;
  8. EA SPORTS FC 26 (two uploads);
  9. the other Kaggle datasets.

  It writes:
  - `docs/second_source_evidence.csv`: 363 rows, one per probe: candidate, check, result, detail, URL, time.
  - `docs/second_source_evidence.md`: the probe tables.
- `docs/second_source.md` (written by hand from the evidence): the comparison table, the coverage matrix, the trust checks,
  the pressing analysis, the recommendation and the decisions needed.
- `notebooks/test_07_second_source_spike.ipynb`: pytest through ipytest, offline. The reachability tests use a fake session.
- `.gitignore`: `data/second_source/`, the StatsBomb cache. StatsBomb's licence forbids redistribution, and the Kaggle files stay
  in the kagglehub cache.
- `features.ipynb` and `docs/feature_gaps.md`: the section on second sources now points to the spike's results.
- `requirements.txt`: `requests` is pinned (2.34.2). It was only there as a kagglehub dependency. `scipy` is pinned
  (1.17.1): pandas needs it for the Spearman correlations in 07, and it was only installed because scikit-learn, shap and
  xgboost depend on it. 07 imports it in its first cell, so a missing scipy fails there and not halfway through.
- `07_second_source_spike.ipynb` hides tqdm's `IProgress not found` warning, which printed the local install path.

**Politeness and permission.** Every site gets one `robots.txt` request and at most one page. The page is requested only
when `robots.txt` allows it, read the RFC 9309 way: the longest matching rule wins, and `*` and `$` are wildcards. So
statz.ai's `/api/` and FotMob's `/api/` are not requested. (Before the fix, FotMob's was requested once per run; see
the revision note.) Requests use a timeout, a one-second pause and no login. Kaggle datasets are downloaded anonymously at
pinned versions.

**Results**

| Finding | Evidence |
|---|---|
| FBref tables on Kaggle cover every big-5 season from 2017/18 to now | `emrey3lmaz` v1 (2017/18 to 2024/25, CC0), `hubertsidorowicz` (2024/25 v43, 2025/26 v25 and v36, 2026/27 v17), `akshankrithick` v2 (2017/18 to 2023/24) |
| `emrey3lmaz` has more than `akshankrithick` | xA, tackles by third, recoveries and fouls in every season; `akshankrithick` has none of them |
| Their totals match Transfermarkt | Within ±1.7% for goals and minutes in 88 of 90 league-season comparisons. `hubertsidorowicz` within ±0.32% in all 10 |
| 2025/26 advanced stats from FBref cover about half the season | v25: 267 columns, xG 100% filled, at most 21 matches. v26 and v36: 102 columns, no xG. v24 has 511 duplicate Ligue 1 rows |
| Full-season 2025/26 xG and xA exist only as a join | `chuongtrinh` v3: Understat and SofaScore joined by name. As uploaded, Understat goals are 2.0 to 10.1% above FBref's. Rows that agree with FBref: Understat 82.9 to 88.2%, SofaScore 86.5 to 91.5%. Understat vs SofaScore xG on those rows: Spearman 0.982 |
| Brentford 2025/26 is covered | v25: 22 players with advanced stats. v36: 26 with basic stats. `chuongtrinh`: 26 of 26 consistent for Understat, 25 for SofaScore |
| No pressure counts after 2021/22 | Only vivovinco 2021/22 (scraped May 2022, before FBref moved to Opta) has `Press` |
| A pressing stand-in tracks real pressures moderately well | 2021/22, ≥ 900 minutes, Spearman ρ within position: `Tkl` 0.75 / 0.58 / 0.59 (DF / MF / FW); `TklW+Int+Fls` 0.56 / 0.49 / 0.62; `TklAtt3rd` with attacking-third pressures 0.77 for defenders |
| Shot-level data is old | StatsBomb: 4 complete big-5 seasons, all 2015/16 (1,517 matches). Wyscout: 2017/18 |
| FBref, SofaScore and WhoScored block automated requests | HTTP 403 (WhoScored once answered 200, in a run that was discarded) |
| statz.ai and FotMob disallow their APIs; Understat is down | robots.txt disallows `/api/` (statz.ai) and `/api/*` (FotMob); Understat answers 200 with a "We will come back soon" page |
| The other uploads are not usable | `kenmutisya`: every row links to fotmob.com, whose terms forbid scraping. `vivovinco` 2022/23: scraped mid-season (23 matches). EA FC 26 (`rovnez`, `justdhia`): ratings, and no work rate. `sananmuzaffarov`: injuries, not performance stats |
| **Our own data has a gap** | Transfermarkt La Liga 2020/21: goal gap 91 against 19 to 51 elsewhere (own goals); 100 of 380 games under 1,800 player-minutes against at most 11 elsewhere; about 61 goals and 34,482 minutes missing against FBref |

**Recommendation** (details in `docs/second_source.md`):
- the FBref tables on Kaggle as the second source: `emrey3lmaz` for history, `hubertsidorowicz` from 2024/25;
- `chuongtrinh`'s Understat xG and xA for 2025/26, on the rows that agree with FBref only, if the product owner accepts
  its provenance;
- vivovinco 2021/22 to validate a labelled pressing stand-in;
- Story 3.4 changed to a season-level xG estimate from shots, because no current source has shot locations.

**Tests:** `37 passed in 0.64s`. That's 31 unit tests on hand-made inputs, plus 6 on the outputs:
- the unit tests cover:
  - column normalisation and stat groups, including the `soccerdata` and provider spellings;
  - empty columns not counting;
  - robots.txt rules: the longest match beating file order (the FotMob case), ties going to `Allow`, wildcards and
    the `$` anchor, agent groups, comments, case and empty rules;
  - maintenance pages, and pages skipped when disallowed (also for a FotMob-style file);
  - missing robots.txt, blocks and connection errors;
  - StatsBomb coverage and season completeness;
  - league names, including `ENG-Premier League` and `LaLiga`;
  - the sites a description names;
  - version histories, totals and their comparison, and Transfermarkt's game gaps;
  - the joined-provider check, including the 45-minute floor;
  - position groups, the correlations (minutes filter, no goalkeepers) and Markdown formatting;
- the output tests check:
  - the evidence CSV's shape, and 3 reachability rows per site;
  - a licence for all 13 Kaggle datasets;
  - reconciliation within 2% except the known La Liga 2020/21 gap;
  - that FotMob's API was not requested;
  - that La Liga 2020/21 is the only big Transfermarkt gap: at least 50 short games, and at least 5 times any other
    league-season;
  - that `docs/second_source.md` names every candidate.

The Sprint 1 and 2 tests still pass: 21 + 25 + 29 + 49 + 53 = 177 (`test_06` re-run after the `features.ipynb` text
change: `53 passed`). That makes **214 tests** in total. `test_07` is in CI, because it runs offline.

**How to run** (from the repo root):

```bash
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/07_second_source_spike.ipynb       # network
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/test_07_second_source_spike.ipynb  # offline
```

**Known limitations**

- Reachability is a snapshot: a site that answers 403 today may answer tomorrow, and the reverse. WhoScored already did
  once. `checked_at` dates every row.
- Terms of use were read by hand. SofaScore's terms page renders in the browser only, and WhoScored's and statz.ai's terms
  pages answer 403, so their terms could not be read. They are rejected on reachability instead.
- `kenmutisya`'s licence is "Other (specified in description)", and its description was not recorded. It is rejected on
  where its rows come from (FotMob), not on its licence.
- The Wyscout licence (CC BY 4.0) comes from the Kaggle mirror. The figshare API gives no licence.
- The date of Kaggle version 25 isn't in the API (only the last 10 versions are listed). "About half the season" comes
  from the data: at most 21 matches played by a player.
- The pressing correlations come from one season (2021/22) and from FBref's StatsBomb-era definitions. SofaScore's
  possession won in the attacking third can't be validated at all.
- `joined_provider_check` judges a row by goals and minutes only. A mis-joined player with the same goals and similar
  minutes would pass it.
- `robots_allows` doesn't decode percent-encoded paths before matching. None of the probed URLs needs it.

## Spike review (Story 3.1)

Written before the product owner's decision, which came on 2026-12-25 (see below). The review of the whole sprint is in
"Sprint 3 review" at the end.

**Doc inconsistencies fixed in the revision**

- `docs/backlog.md`: the Sprint 3 heading said "Ready" while the sprint is in progress.
- `docs/backlog.md` and `CLAUDE.md`: "statz.ai answers HTTP 403" now notes that its robots.txt answers 200, and that its
  terms page answers 403.
- Dates: the status dates use the local date (2026-12-24), and the probe times are marked UTC.
  `docs/second_source.md` said "checked on 2026-12-24 and 2026-12-25 UTC", but every probe was on 2026-12-25 UTC.
- `docs/second_source.md`:
  - "After 2019 only partial releases, with 360 data": La Liga 2019/20 has no 360 data.
  - "tackles attempted reach 0.6 to 0.75": the values are 0.58 to 0.75.
  - "91 goals missing" counted own goals: about 61 are missing against FBref.
- `docs/backlog.md` Story 3.3 says birth date, but the recommended tables have a birth year only. A note says so,
  pending the product owner.
- `requirements.txt` didn't pin `requests` or `scipy` (a clean install from it could not run 07's Spearman cells).
- `README.md`: the spike's run time and the probe module's description.

**Retrospective so far**

- *Went well:*
  - Comparing totals with Transfermarkt checked the new source and found a gap in ours (La Liga 2020/21).
  - Kaggle's version history recovered half a season of advanced stats that FBref has since deleted.
  - The cross-check of docs against code and cache found the missed datasets and the robots.txt bug before the product
    owner decided.
- *To improve:*
  - Every dataset that is downloaded during a spike should get an evidence row, even if it is rejected.
  - Library helpers for rules that matter (robots.txt) need a test with a real-world file, not only textbook cases.
  - A doc number that no notebook computes shouldn't be published.
  - The pressing stand-in is validated on one season only. If the product owner accepts it, Story 3.5 should report its
    uncertainty.
- *New risks and stories:*
  - **P3 (proposed):** flag or repair the La Liga 2020/21 Transfermarkt gap.
  - **Possible later story:** `sananmuzaffarov`'s injury records (2020/21 to 2024/25) could feed player availability in
    the performance projection.
  - **Risk:** the Kaggle uploaders may stop updating or delete their datasets. Pinned versions in the kagglehub cache reduce
    the risk; a copy of the raw files outside git would remove it.
  - **Risk (licence):** the FBref-, Understat- and SofaScore-derived data is fine for non-commercial use without
    redistribution only.
  - **Risk (joined data):** `chuongtrinh`'s join is the uploader's, not ours. If its rows are used, Story 3.3 should
    match them to Transfermarkt independently and check them again.

## Product owner's decisions (2026-12-25)

| # | Decision |
|---|---|
| D1 | Use the FBref-derived Kaggle tables. Non-commercial use, no redistribution, sources credited. |
| D2 | Use `chuongtrinh`'s Understat xG and xA for 2025/26, only on rows that agree with FBref. |
| D3 | Accept defensive activity as a stand-in for pressing, labelled and validated against the 2021/22 pressures. |
| D4 | Story 3.4 becomes a season-level xG estimate from shots. |
| D5 | P3 goes on the backlog as a **Should** (medium-priority data quality). |

From D1: Story 3.3 matches on birth year, not birth date.

## Story 3.2: ingest

**Built:** `second_source.ipynb` (module), `08_second_source_ingestion.ipynb` (run, about 3 s once the Kaggle files are
cached), `test_08_second_source_ingestion.ipynb` (22 tests).

- Six tables at pinned versions: `emrey3lmaz` v1 (2017/18 to 2023/24), `hubertsidorowicz` 2024 v43 (2024/25), 2025 v36
  (2025/26 full season, basic stats), 2025 v25 (2025/26 first half, advanced stats), `chuongtrinh` v3 (Understat and
  SofaScore columns), `vivovinco` 2021/22 v3 (validation only).
- **No row dropped** in any table; raw and clean totals of minutes, goals and shots are equal. Each table is one Parquet
  under `data/clean/second_source/` (gitignored, licence) with `manifest.json`.
- `emrey3lmaz` uses decimal commas (`6,1` xG). The spike's `to_number` would have misread them; `parse_number` reads them,
  and a check against `90s` shows 0 mismatches.
- Flags: 511 duplicate-key rows in `emrey3lmaz` (one player, Emanuele Torrasi, Milan 2017/18, repeated 512 times), kept
  and excluded from the combined table; 2 sanity-rule breaks (1 TklW > Tkl, 1 birth year out of range).
- Combined table `fbref_season`: 25,257 rows (one per player, club, big-5 league and season), with the source row of
  each value. `xg_source`: FBref Opta 2017/18 to 2024/25; in 2025/26 Understat on 2,401 rows that pass
  `joined_provider_check`, none on 438. Advanced stats in 2025/26: first half (v25) on 2,425 rows, none on 414.
- Joining two versions needed a club crosswalk (`Nott'ham Forest` / `Nottingham Forest`) and a name pass (`Thiago` /
  `Igor Thiago`): v36 ↔ v25 paired 2,425 rows, 8 left unpaired.

## Story 3.3: player matching

**Built:** `player_matching.ipynb`, `09_player_matching.ipynb` (about 25 s), `test_09_player_matching.ipynb` (13 tests).

- Confidence = 0.40 name + 0.20 birth year + 0.25 league minutes at the club + 0.15 club (crosswalk learned from
  anchors in the data: 161 of 161 FBref clubs mapped). High ≥ 0.85, medium ≥ 0.70 (accepted, listed for review), weak
  (not accepted). A one-to-one assignment per league-season, then a fallback for players without a league stint.
- **25,004 of 25,257 rows accepted (99.00%), 99.71% of the minutes.**

  | League | Rows | Match rate | Minutes matched |
  |---|---|---|---|
  | ES1 | 5,303 | 98.21% | 99.40% |
  | FR1 | 5,104 | 99.04% | 99.80% |
  | GB1 | 4,911 | 99.33% | 99.71% |
  | IT1 | 5,434 | 98.97% | 99.80% |
  | L1 | 4,505 | 99.56% | 99.91% |

- Checks that don't use the score: goals agree on 99.84% of accepted league-stint pairs (medium band 98.73%); 99.54%
  to 100% of the Transfermarkt stints with ≥ 900 minutes found an FBref row.
- Manual-review list: `docs/player_match_review.csv`, 561 rows (308 medium, 209 weak, 44 none). The 44 are players
  Transfermarkt lists under very different names, or not at all (Chicharito, Mathias "Zanka" Jørgensen).
- Brentford 2025/26: 26 of 26 FBref rows accepted.

## Story 3.4: season-level xG estimate (D4)

**Built:** `xg_estimate.ipynb`, `10_xg_estimate.ipynb` (about 3 s), `test_10_xg_estimate.ipynb` (13 tests). Report:
`docs/xg_estimate_report.md`, calibration plot `docs/figures/xg_calibration.png`.

- Target: npxG (penalties are added back at the training average, 0.792 per attempt). Inputs: shots, shots on target,
  minutes, position and league, which exist in every season. Trained 2017/18 to 2022/23, chosen on 2023/24, tested on
  2024/25 and on the first half of 2025/26 (v25, Opta xG), which were never used for choosing.

  | Model | MAE 2024/25 | R² 2024/25 | MAE 2025/26 H1 | R² 2025/26 H1 |
  |---|---|---|---|---|
  | Baseline (npxG per shot by position) | 0.494 | 0.847 | 0.323 | 0.815 |
  | Poisson GLM | 0.456 | 0.876 | 0.302 | 0.838 |
  | **XGBoost, Poisson (chosen, 348 trees)** | **0.449** | **0.880** | **0.298** | **0.840** |

- Calibrated by decile on both test sets: the top decile is 7.71 predicted vs 7.84 actual (2024/25); totals are within 2%
  to 4%.
- Refitted on 2017/18 to 2024/25, applied to the 2025/26 rows and the 3 earlier rows without xG. Understat's npxG per shot
  is higher than Opta's, so the 2025/26 values are rescaled by a factor computed on the 2,401 rows that have both
  (**×1.149**); against Understat the rescaled estimate has Spearman 0.96 and MAE 0.54.
- **441 rows use the estimate** (438 in 2025/26, 3 in 2017/18); each records `xg_source = 'estimate'`.
- No xA estimate: the rows that would need it have no key passes.

## Story 3.5: defending and pressing features

**Built:** `second_source_features.ipynb`, `11_second_source_features.ipynb` (about 4 s),
`test_11_second_source_features.ipynb` (15 tests). The Sprint 3 column descriptions are in `features.ipynb`
(`FB_RATE_STATS`, `FB_FEATURE_DEFINITIONS`), so the feature dictionary covers every column.

- 91 `fb_*` columns added to `player_season_features` (50,799 rows, unchanged; the Sprint 2 columns are identical, which
  the notebook asserts). 18,589 player-seasons have FBref stats.
- For 20 stats: total, per 90, shrunk per 90 (Story 2.3 prior per position group, `docs/shrinkage_priors_second_source.csv`)
  and a percentile within position group and season among players with ≥ 900 of the stat's minutes (no percentile for
  fouls). Each stat group uses its own minutes: `fb_minutes` (basic, xG), `fb_adv_minutes` (advanced; first half of
  2025/26 only), `fb_xag_minutes`.
- Coverage: in every big-5 league-season, 99.1% to 100% of the players with ≥ 900 Transfermarkt league minutes have FBref
  stats, and all of those have xG.
- **Pressing stand-in (D3):** `fb_pressing_standin` = tackles won + interceptions + fouls committed, labelled "defensive
  activity, a stand-in for pressing" in the dictionary. Validation on 2021/22 (Spearman ρ with pressures per 90, ≥ 900
  min): Defender 0.56, Midfield 0.49, Attack 0.62. Tackles attempted are closer (0.75 / 0.58 / 0.59) but exist only where
  the advanced stats do. The table is `docs/pressing_validation.csv`; the dictionary has a `validation` column.
- Shrinkage demo (Brentford's 2025/26 attackers): Romelle Donovan, 41 minutes, 4.39 actions per 90 raw, 2.49 shrunk
  and no percentile; Kevin Schade, 2,745 minutes, 3.15 raw, 3.05 shrunk, 89th percentile (among big-5 attackers).

**Brentford 2025/26** (acceptance criterion): all 25 players with league minutes have FBref stats, xG (Understat) and the
pressing stand-in, and 22 have first-half advanced stats. For example Igor Thiago: 3,282 minutes, xG 24.7, 22 goals;
Kevin Schade: 89th percentile for the stand-in among 2025/26 attackers (percentiles rank within position group and season across the big 5). The 3 players without minutes have no row
to fill.

## Sprint 3 review

**Acceptance criteria**

| Criterion | Evidence |
|---|---|
| The product owner has approved a source | D1, 2026-12-25 |
| Data loads and is cleaned with no rows silently dropped | `test_08`: row counts and totals equal raw; duplicates and rule breaks flagged, not dropped |
| Players matched with confidence scores; match rate per league | `docs/player_matching_report.md`; 98.21% to 99.56% per league |
| New features documented and shrunk | `docs/feature_dictionary.md` §3.3 to 3.5; `undocumented_features` is empty; `test_11` checks shrinkage and percentiles |
| Brentford 2025/26 has the new stats where the source covers them | 25 of 25 with league minutes (`test_11`) |
| Tests pass | 277 pass: Sprints 1 and 2 and the spike 214, plus `test_08` 22, `test_09` 13, `test_10` 13, `test_11` 15 |
| No statistic from an LLM | Every number comes from the notebooks; no LLM is called anywhere in Sprint 3 |

**Run order** (also in the README and CI): `05`, `06`, `08`, `09`, `10`, `11`. `11` must run after `06`, because `06`
rewrites the feature table without the `fb_*` columns.

**Choices made during the build, for the product owner to confirm or change**

1. The pressing stand-in is TklW + Int + Fls (the combination present in every season), not tackles attempted (better ρ,
   but only first-half data in 2025/26). Both are in the table.
2. Medium matches (308 rows) are accepted and flagged `fb_match_review`, not held back.
3. The 2025/26 xG estimates are rescaled to Understat's level (×1.149), so a 2025/26 column doesn't mix two scales.
4. 2025/26 advanced stats come from the first half of the season only, with their own minutes.

**Known limitations**

- FBref stats cover the big 5 only; other leagues keep the Sprint 2 stand-ins.
- The stand-in is not a pressure count: ρ 0.49 to 0.62, validated on one season.
- 2025/26 advanced stats (tackles, passing, recoveries) cover the first half only.
- The xG estimate is a season-level model: good for ranking and filling gaps (R² 0.84 to 0.88), not for fine differences.
- 2025/26 xG mixes Understat (2,401 rows) and the rescaled estimate (438): `fb_xg_source` says which.
- 134 matched FBref player-seasons (60,489 minutes) have no feature row, because Transfermarkt has no appearances for
  them (see P4).
- The CI changes (Sprint 3 notebooks, the dataset cache) have not run on GitHub Actions yet.

**Retrospective**

- *Went well:*
  - Checks that don't depend on the matching score (goals agree on 99.84%, reverse coverage) made the 99% match rate
    believable.
  - Testing on the first half of 2025/26 (a season the model never saw) showed the xG estimate holds up on new data.
  - The Sprint 3 join only adds columns: the notebook asserts the Sprint 2 columns are identical, and the 53 Sprint 2
    tests still pass on the enriched table.
- *To improve:*
  - Two layout issues (decimal commas; club names that change between versions of one dataset) were found only by
    reconciling totals. Every new source needs that reconciliation from its first day.
  - The report dates were first written in UTC, against the Sprint 3.1 convention; now local.
- *New stories and risks:*
  - **P4 (proposed, Should, merge into P3):** Transfermarkt misses whole player-seasons, not only La Liga 2020/21 games.
  - **P5 (proposed, Could):** a person reviews `docs/player_match_review.csv`.
  - **Risk:** the Understat and Opta scales differ by about 15% per shot; any comparison across 2024/25 and 2025/26 xG
    needs to keep that in mind.
  - **Unused:** `chuongtrinh`'s SofaScore columns are cleaned but not used (not approved).

## Product owner's sprint review (2026-12-25)

**Decision:** approved, on three conditions: the build choices align with the goal in `CLAUDE.md`, every test passes, and
later sprints can use the results. All three were checked on 2026-12-25 before the sprint was marked done.

| Condition | Check | Result |
|---|---|---|
| The build choices align with the goal | Each choice against the sprint goal (stats Transfermarkt lacks, joined, trusted, so that "presses well" can be scored) | 1. The stand-in exists in every season, so "presses well" can be scored for 2019/20 to 2025/26, and it is labelled as a stand-in (D3). 2. Medium matches are kept but flagged `fb_match_review`; goals agree on 99.84% of the matched pairs. 3. The ×1.149 rescale keeps 2025/26 xG on one scale; `fb_xg_source` says which rows are estimates. 4. First-half advanced stats are divided by the minutes of that half, so per-90 rates stay fair; `fb_adv_coverage` flags them. |
| Every test passes | All 10 test notebooks run again from scratch | 277 pass (21, 25, 29, 49, 53, 37, 22, 13, 13, 15), 0 errors, 0 warnings |
| Later sprints can use the results | The brief's example request run on `player_season_features` | 186 attackers under 25 with ≥ 900 FBref minutes in 2025/26; all 186 have a pressing percentile and shrunk xG, 168 have shrunk xAG; the join to the latest Transfermarkt market value works (m:1). |

**Choices 1 to 4 above** are accepted as built.

**Not part of the approval, still open:**

- P4 and P5 stay **Proposed** in the backlog for the product owner to prioritise.
- A possible P6 (give the xG estimate the team's xG per shot, or rescale it per league, because it underrates teams that
  create good chances: Brentford's Understat non-penalty xG is 24% above the estimate) is suggested, not yet added.
- `docs/player_match_review.csv` (FBref names, birth years, minutes and goals) is kept local and gitignored (product
  owner, 2026-12-25), because the source licences allow no redistribution. `09_player_matching` rebuilds it.
- The CI changes have not run on GitHub Actions yet.
- Plan step 4 (Brier score, xA from assisted shots) did not apply: no source has shot-level data, and D4 replaced it with
  a season-level estimate. xA in the table is FBref's xAG where it exists.

## Correction (2027-01-01): second-source values for Brentford only

The licences of the second source allow no redistribution, so the repo may show single players' values for Brentford only. Three
reports, four run notebooks and this record also showed players of other clubs. Fixed on the product owner's request:

- **xG report** (Story 3.4): the finishing table shows Brentford's players.
- **Matching report** (3.3) and **quality report** (3.2): counts per league replace the lists of players. The full review list stays local.
- **Pressing demo** (3.5): Brentford's attackers.
- **Cleaning example** in `08_second_source_ingestion`: Ivan Toney at Brentford.
- **Two tests** no longer hold real values of players at other clubs.
- **New tests:** one each in `test_08`, `test_09` and `test_10`, and two in `test_18`. One of these reads every table in the committed docs and saved
  notebook outputs, and fails if second-source values appear for a player of another club. It doesn't read prose or code.

All 1,026 tests pass (1,021 before). No data, model or score changed. The old versions are still in the git history.
