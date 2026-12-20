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

Build the project in the following phases. Complete and test each phase before proceeding to the next. Do not skip phases or build everything in one large script.

---
## Phases

### Phase 1 — Data acquisition and exploration

**Objective:** Inspect and understand the dataset.

**Tasks:**

- List all CSV files and inspect their columns.
- Check missing values, duplicates, data types, and date ranges.
- Identify tables for players, clubs, appearances, games, transfers, and valuations.
- Understand the relationships between tables.
- Create a data dictionary.
- Save cleaned data in a structured format.

**Deliverables:** Data exploration notebook, data dictionary, data quality report, and ingestion scripts.

**Completion condition:** The dataset loads reliably and its structure is documented.
