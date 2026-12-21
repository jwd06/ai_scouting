from pathlib import Path

# The Kaggle dataset (davidcariboo/player-scores, version 679) is already
# downloaded into data/679, so no download step is needed.
DATA_DIR = Path(__file__).resolve().parent / "679"

print("Path to dataset files:", DATA_DIR)
