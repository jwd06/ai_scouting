# Project: AI-Powered Premier League Scouting and Transfer recommendation system

Act as a senior Python developer, data scientist, and football recruitment analyst.

Build an AI-powered scouting system that helps Premier League clubs identify and evaluate potential transfer targets using data analysis, machine learning, financial constraints, and tactical suitability.

The system should accept a natural-language request such as:

"Find Brentford a striker under £40 million, aged under 25, who presses well and could improve the team next season."

It should return a ranked shortlist of 10 suitable players, with evidence-based explanations.

## Technology stack

• Python

• pandas and NumPy

• scikit-learn

• XGBoost

• SHAP

• KaggleHub

• Streamlit

• matplotlib and seaborn

• LLM API

• Pydantic for structured validation

---
## Dataset 
Use the kaggle dataset:

https://www.kaggle.com/datasets/davidcariboo/player-scores

I have already downloaded it you can find it in 

```text
/Users/jawadhossain/.cache/kagglehub/datasets/davidcariboo/player-scores/versions/679
```

also look at this python code
```python 
import kagglehub

# Download latest version
path = kagglehub.dataset_download("davidcariboo/player-scores")

print("Path to dataset files:", path)
```

---
## Core requirements
The system must evaluate players across four dimensions:

1. Squad need: identify positions and roles where the club needs reinforcement.

2. Tactical fit: evaluate whether the player's playing style suits the club.

3. Performance projection: estimate likely performance in the next season.

4. Financial feasibility: assess transfer value, wages where available, age, and budget constraints.

Create a transparent ranking system. Every score must be calculated in Python, not invented by the LLM.

The LLM should interpret user requests and explain calculated results. It must not fabricate player statistics, transfer fees, wages, or model predictions.

---
## Development process — Agile

Build the project iteratively using an Agile (Scrum-style) model. Do not build everything in one large script.

### Product backlog

- Keep the backlog in `docs/backlog.md`, written as user stories: *"As a [recruitment analyst / sporting director], I want [capability] so that [benefit]."*
- Every story has acceptance criteria and a priority (Must / Should / Could).
- The user is the product owner: they decide priorities. Propose changes to the backlog, but do not reorder or drop stories without asking.

### Sprints

- Work in short sprints. Each sprint has one clear sprint goal and a small set of stories pulled from the top of the backlog.
- Each sprint must deliver a working, tested increment: something that runs and can be demonstrated, not half-finished code.
- Prefer thin vertical slices: get a simple end-to-end version working early (request → filter → score → shortlist), then improve each part in later sprints, rather than perfecting one layer before starting the next.
- Record each sprint in `docs/sprints/sprint-N.md`: goal, stories, what was done, test results, and what carried over.

### Definition of Done

A story is done only when:

1. The code is in modules (not one script) and runs without errors.
2. Tests (pytest) cover it and pass.
3. Its acceptance criteria are met and shown with real output from the dataset.
4. Any scores it produces are calculated in Python and traceable to data.
5. Documentation (README, data dictionary or docstrings) is updated.

### Sprint review and retrospective

- At the end of each sprint, stop and present a sprint review to the user: what was built, a demo or sample output, test results, and known limitations.
- Add a short retrospective: what went well, what to improve, and any new stories or risks discovered.
- Wait for the user's feedback and approval before starting the next sprint. Fold their feedback into the backlog.

---
## Sprints

### Sprint 1 — Data acquisition and exploration

**Sprint goal:** The dataset loads reliably and its structure is documented.

**User stories:**

- As an analyst, I want every CSV file listed with its columns and data types, so that I know what data is available.
- As an analyst, I want a data quality report (missing values, duplicates, data types, date ranges), so that I know how far I can trust each table.
- As a developer, I want the tables for players, clubs, appearances, games, transfers and valuations identified, with the relationships between them, so that I can join them correctly.
- As an analyst, I want a data dictionary, so that every field's meaning is documented.
- As a developer, I want ingestion scripts that save cleaned data in a structured format, so that later sprints load data quickly and consistently.

**Deliverables:** Data exploration notebook, data dictionary, data quality report, ingestion scripts, and tests for loading and cleaning.

**Acceptance criteria:** All tables load from the local dataset path without errors, cleaned data is saved, relationships between tables are documented, and the loading tests pass.

**Status:** Done. See `docs/sprints/sprint-1.md`.

### Sprint 2 — Data cleaning and feature engineering

**Sprint goal:** A tested `player_season_features` table, one row per player per season, where every feature is computed from the clean data and safe to compare across players.

**Scope:** All tracked leagues, seasons 2019/20 to 2025/26.

**User stories:**

- As a recruitment analyst, I want one row per player per season with minutes, appearances, starts, goals, assists and cards, split by competition type, so that every later feature starts from the same trusted totals.
- As an analyst, I want goals, assists, goal contributions and cards per 90 minutes, so that players with different playing time can be compared fairly.
- As a sporting director, I want low-minute players flagged and their rates shrunk toward their position average, so that a striker with 2 goals in 90 minutes doesn't outrank a proven scorer.
- As an analyst, I want each player's age and experience (career minutes, seasons played, top-flight and European minutes, international caps), so that I can weigh potential against proven quality.
- As a recruitment analyst, I want each player assigned a position group and role, with percentiles within that group, so that a defender's numbers are judged against defenders.
- As an analyst, I want the best proxies the dataset can support for involvement and defensive impact, and a clear list of what it can't support, so that tactical fit isn't built on invented numbers.

**Deliverables:** Feature module (`notebooks/features.ipynb`), build notebook (`notebooks/06_player_features.ipynb`), `player_season_features.parquet`, feature dictionary, features report, shrinkage priors, data-gap report (`docs/feature_gaps.md`), and tests (`notebooks/test_06_player_features.ipynb`).

**Acceptance criteria:** Totals reconcile exactly with the appearances. Per-90 rates are empty when minutes are 0. Shrunk rates and a `reliable` flag (900 minutes by default) are produced, and a demo on real data shows the shrinkage working. Experience has no future leakage. Percentiles rank reliable players only, within position group and season. Every column is documented. The tests pass.

**Status:** Done. 6 of 6 stories finished, 53 new tests pass (177 in total). See `docs/sprints/sprint-2.md`.

### Sprint 3 — Second data source

**Sprint goal:** Add the stats the Transfermarkt dataset lacks (xG, xA, passing, defending, pressing), join them to `player_season_features`, and trust them as much as the existing data, so that a request like "presses well" can be scored.

**Why:** Transfermarkt has no event or tracking stats (see `docs/feature_gaps.md`). Tactical fit and the brief's example request depend on them.

**Known risks (as of 2026-12-23):** FBref removed its Opta advanced data (xG, progressive passes) on 2026-01-20. statz.ai answers automated requests with HTTP 403, and its robots.txt disallows `/api/` (Story 3.1: its robots.txt answers 200 and disallows `/api/`, and its terms page answers 403). Understat is down. The spike may find no source with pressing data. If it doesn't find one, the product owner decides whether to change the scope.

**User stories:**

- **3.1 Spike (Must):** As a recruitment analyst, I want the options for xG, passing, defending and pressing data compared, so that the product owner can pick a source we are allowed to use and that we can reach reliably.
- **3.2 Ingest (Must):** As a developer, I want the chosen source saved as cleaned Parquet, following the Sprint 1 pattern (quality report, dictionary, no dropped rows, flags), so that it can be trusted like the Transfermarkt data.
- **3.3 Player matching (Must):** As an analyst, I want each player in the new source matched to a Transfermarkt `player_id`, so that its stats join the feature table.
- **3.4 Own xG/xA model (Should):** As an analyst, I want expected goals and assists computed by our own model, if shot-level data is available, so that finishing luck is separated from chance quality.
- **3.5 Defending and pressing features (Should):** As a recruitment analyst, I want defending and pressing features per 90, shrunk the same way as in Sprint 2, so that "presses well" in a request can be scored.

**Plan:**

1. **Spike first (3.1).** Compare FBref basic stats, statz.ai, StatsBomb open data and other candidates on these points:
   - the stats each one has;
   - the leagues and seasons it covers;
   - whether it has shot-level data;
   - its terms of use;
   - how it can be accessed.

   Deliver a comparison table and a recommendation, then **stop for the product owner's decision** before writing any ingestion code.
2. **Ingest (3.2).** Build an ingestion notebook for the chosen source:
   - Cache the raw files locally.
   - Clean the data and save it as Parquet under `data/clean/`.
   - Produce a quality report and a dictionary, as in Sprint 1.
3. **Match (3.3).** Match players by name (normalised, accents removed), birth date, club and season:
   - Give every match a confidence score.
   - Write weak matches to a manual-review list.
   - Report the match rate per league.
4. **Model (3.4, only if there is shot-level data).** Train an xG model in Python (scikit-learn or XGBoost):
   - Calibrate it, and report the Brier score and a calibration plot.
   - Derive xA from the xG of the shots a player assisted.
5. **Features (3.5).** Add per-90 defending and pressing features to `player_season_features`:
   - Shrink them with the Story 2.3 empirical-Bayes method.
   - Rank them as percentiles within position group.
   - Add them to the feature dictionary.

**Status:** Done (2026-12-25). The product owner decided D1 to D5 (FBref-derived Kaggle tables; Understat xG for 2025/26 where it agrees with FBref; defensive activity as a labelled pressing stand-in; a season-level xG estimate; P3 as a Should). 5 of 5 stories finished, 63 new tests pass (277 in total). Approved by the product owner at the sprint review. See `docs/sprints/sprint-3.md`.

**Deliverables:** Source comparison (`docs/second_source.md`), ingestion notebook, cleaned Parquet, quality report and dictionary for the new source, player-matching notebook and match report, xG model notebook (if 3.4 goes ahead), updated `player_season_features` and feature dictionary, and tests for each step.

**Acceptance criteria:**

- The product owner has approved a source.
- Its data loads and is cleaned with no rows silently dropped.
- Players are matched to Transfermarkt with confidence scores, and the match rate is reported per league.
- The new features are documented and shrunk.
- Brentford's 2025/26 squad has the new stats where the source covers them.
- The tests pass.
- No statistic comes from an LLM.


### Sprint 4 — Club squad needs analysis

**Sprint goal:** Given a Premier League club, the system returns its top 3 to 5 recruitment needs, each with a type, a score calculated in Python and the evidence behind it.

**Why:** Squad need is the first of the four core dimensions. A shortlist only means something once we know what the club lacks.

**Scope:** The 20 Premier League clubs of 2025/26, on dataset version 679 (squads as of early July 2026). Earlier seasons are used for the backtest only.

**User stories:**

- **4.1 Squad snapshot (Must):** As a recruitment analyst, I want each club's current squad with role, age, contract end, market value and last season's minutes, including signings, exits and loan returns, so that needs are judged on the players the club actually has.
- **4.2 Depth, dependency and succession (Must):** As a sporting director, I want to see how many proven players cover each role, how much we rely on one player, and who is ageing or near the end of a contract, so that I can act before a gap opens.
- **4.3 Quality against peers (Must):** As an analyst, I want each role's output compared with the same role at other Premier League clubs, especially those just above in the table, so that a weak position is measured and not guessed.
- **4.4 Ranked needs (Must):** As a sporting director, I want needs ranked by score, each with a type (starter upgrade, depth or succession), reasons and a target profile (role, age band, key stats), so that I know what to buy first and what kind of player to look for.
- **4.5 Backtest (Should):** As an analyst, I want the needs flagged at the end of past seasons compared with the roles clubs then signed, so that I know whether the ranking is better than a simple baseline.
- **4.6 Thin shortlist (Should):** As a recruitment analyst, I want a need turned into a basic top 10 (need → filter → score → shortlist), so that the whole flow can be demonstrated early. This is a first version of backlog story L2. It takes structured filters, not natural language.

**Plan:**

1. **Snapshot (4.1).** Build one row per club and player from `players`, `transfers` and `player_season_features`. Flag missing contract dates and players with no minutes in our data.
2. **Role analysis (4.2, 4.3).** Agree on a role list, then compute depth, dependency, succession and peer comparison per club and role. Count depth by meaningful minutes, not by names on a list.
3. **Needs score (4.4).** Combine the parts with documented weights kept in one settings cell. **Stop for the product owner to confirm the weights** before the backtest.
4. **Backtest (4.5).** Use only what was known at the end of each past season. Do not tune the weights on the seasons used for the final result.
5. **Shortlist (4.6).** Filter by role, age and market value, then rank on existing features.

**Deliverables:** Squad analysis module and build notebook, squad snapshot and club needs tables (Parquet), positional needs report (`docs/squad_needs_report.md`), backtest report (if 4.5 goes ahead), shortlist demo (if 4.6 goes ahead), documentation for every new column, tests for each step, and `docs/sprints/sprint-4.md`.

**Acceptance criteria:**

- All 20 clubs return 3 to 5 ranked needs. An unknown club name gives a clear error.
- Every need has a type, reasons and a target profile, and its score can be traced to its components.
- Every squad player is included or listed with a reason for exclusion. Missing data is flagged, never filled with a guess.
- A Brentford demo is shown and checked against the squad.
- Every report states the date of its data.
- The backtest has no future leakage and is reported against a baseline, whatever the result.
- The tests pass.
- No score or statistic comes from an LLM.

**Known risks:**

- The data stops in early July 2026, so most of that summer's transfer window is missing.
- Some players have no contract end date, so their succession risk is incomplete.
- There is no injury or wage data.
- Players from leagues without appearance data have no minutes, so new signings may look unproven.
- Clubs do not always buy what they need, so the backtest is a sanity check, not proof.

**Out of scope:** Full tactical fit (L4), performance projection (L5), budget and affordability (L6), natural-language requests (L1) and the Streamlit app (L8).

**Status:** Done (2026-12-31), marked done by the product owner. 6 of 6 stories finished, 671 new tests pass (948 in total): Story 4.1 (squad snapshot, 69 tests), Story 4.2 (depth, dependency and succession, 109), Story 4.3 (quality against peers, 83), Story 4.4 (ranked needs, 122; weights confirmed by the product owner on 2026-12-30), Story 4.5 (backtest, 133), Story 4.6 (thin shortlist, 142), and 13 tests across stories. Stories 4.5 and 4.6 were corrected on 2026-12-31 after an independent review. Corrected backtest verdict: the needs ranking does **worse** than the popularity baseline (original: not shown to be better). See `docs/sprints/sprint-4.md`.

### Sprint 5 — Next-season performance projection

**Sprint goal:** For any big-5 league player with enough minutes, the system projects next season's minutes, goals, assists, xG and xA, and the chance of still being in a big-5 league, shows how large its errors were on past seasons, and explains each projection.

**Why:** Performance projection is the third of the four core dimensions. The Story 4.6 shortlist ranks players on last season only, but a club buys next season's output.

**Scope:** Big-5 league players with 450 or more league minutes. Features from 2017/18 to 2025/26, projections for 2026/27. Output is projected as if the player plays in the big 5. The chance of still being in a big-5 league is projected too, for goalkeepers as well. Goalkeepers otherwise get a minutes projection only. Players in other leagues get no projection, and the report says how many there are.

**User stories:**

- **5.1 Projection dataset (Must):** As an analyst, I want one row per player per season with only what was known at the end of that season, next to the player's results the season after, so that models learn from the past without seeing the future.
- **5.2 Baselines (Must):** As an analyst, I want simple projections (last season, position average, weighted average of two seasons), so that a model has to prove it is worth using.
- **5.3 XGBoost models (Must):** As a sporting director, I want next season's minutes, goals, assists, xG and xA, and the chance of still being in a big-5 league (for goalkeepers too), projected by trained models, so that I buy future output and not past luck.
- **5.4 Evaluation (Must):** As an analyst, I want MAE and RMSE on seasons the models never saw, compared with the baselines, so that I know how far to trust a projection.
- **5.5 Explanations (Must):** As a sporting director, I want the main factors behind each projection (SHAP), so that I can question it.
- **5.6 Prediction pipeline (Must):** As a recruitment analyst, I want a player's projection by name, or the reason there is none, so that I can use it when judging a target.
- **5.7 Projections beside the shortlist (Should):** As a recruitment analyst, I want the projections shown next to each shortlisted player, so that I can compare last season with what is expected. The shortlist's scores and order don't change.

**Deliverables:** Projection dataset, trained models, prediction pipeline, 2026/27 projections, evaluation report (`docs/projection_report.md`) with SHAP plots, documentation for every new column, tests for each step, and `docs/sprints/sprint-5.md`.

**Acceptance criteria:**

- Train, validation and test seasons are in chronological order, and no feature uses data from after its season.
- Every metric has MAE and RMSE for XGBoost and the baselines, reported whatever the result.
- The method for each metric (XGBoost or baseline) is chosen on the validation season, before the test seasons are used, and every projection says which method made it.
- Every projection can be explained by its main factors.
- Every player in scope has a projection or a stated reason. Missing data is flagged, never filled with a guess.
- A Brentford demo is shown.
- The tests pass.
- No projection or statistic comes from an LLM.

**Status:** In progress. Story 5.1 done (2027-01-01), approved by the product owner: 73 new tests pass (1,021 in total). Story 5.2 done (2027-01-02), approved by the product owner with a known limitation (simple baselines can underestimate breakout performances and overlook league-specific differences): 64 new tests pass (1,090 in total: 1,021 counted at Story 5.1, plus 5 added to older notebooks on 2027-01-01, see `docs/sprints/sprint-3.md`, plus these 64). Stories 5.3 to 5.7 not started. See `docs/sprints/sprint-5.md`.
