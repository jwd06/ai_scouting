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
