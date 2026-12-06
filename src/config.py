"""Project-wide settings: paths, data source and quality thresholds."""

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = Path(os.environ.get("BWM_DATA_DIR", PROJECT_ROOT / "data"))
RAW_DIR = DATA_DIR / "raw"
WAREHOUSE_PATH = Path(os.environ.get("BWM_WAREHOUSE_PATH", DATA_DIR / "warehouse.duckdb"))
CELL_ATLAS_PATH = RAW_DIR / "cell_atlas" / "cell_atlas.csv"
REPORTS_DIR = PROJECT_ROOT / "reports"

# --- source ---
ONE_BASE_URL = "https://openalyx.internationalbrainlab.org"
BWM_CACHE_TAG = "Brainwidemap"
SPIKE_SORTER = "pykilosort"
SPIKE_REVISION = "2024-05-06"

# --- quality thresholds ---
# Neuropixels 1.0 active shank length (um); depths outside are suspicious.
PROBE_DEPTH_MAX_UM = 3840.0
# Unit passes all IBL quality metrics when label == 1.
GOOD_UNIT_LABEL = 1.0

# Allowed values of categorical trial fields.
TRIAL_DOMAINS = {
    "choice": {-1.0, 0.0, 1.0},
    "feedbackType": {-1.0, 1.0},
    "probabilityLeft": {0.2, 0.5, 0.8},
    "contrast": {0.0, 0.0625, 0.125, 0.25, 1.0},
}

# Event timestamps of a trial (seconds from session start).
TRIAL_EVENTS = [
    "stimOn_times",
    "firstMovement_times",
    "response_times",
    "feedback_times",
    "stimOff_times",
]

# Pairs (earlier, later) whose order is fixed by the task logic.
# firstMovement may legitimately precede stimOn (early movement), so that
# pair is not a consistency rule.
TRIAL_EVENT_ORDER = [
    ("stimOn_times", "response_times"),
    ("firstMovement_times", "response_times"),
    ("response_times", "feedback_times"),
    ("feedback_times", "stimOff_times"),
]
