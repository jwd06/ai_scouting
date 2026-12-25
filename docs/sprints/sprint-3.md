# Sprint 3 — Second data source

**Status:** in progress. Story 3.1 (the spike) is in review and waiting for the product owner's decisions. Stories 3.2–3.5
wait for those decisions.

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
| 3.1 | Spike: choose a second data source | Must | In review |
| 3.2 | Ingest the second source | Must | Waiting for the 3.1 decision |
| 3.3 | Match its players to Transfermarkt | Must | Waiting for the 3.1 decision |
| 3.4 | Own xG and xA model | Should | Waiting for the 3.1 decision (a change of scope is proposed) |
| 3.5 | Defending and pressing features | Should | Waiting for the 3.1 decision |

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

## Sprint 3 review (Story 3.1)

To be completed after the product owner's decision. The decisions needed are listed at the end of `docs/second_source.md`.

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
