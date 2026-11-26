"""Download and load the Stack Overflow Developer Survey files.

No Streamlit in this module: the app and the notebooks both import it.
"""
import hashlib
import urllib.request
from pathlib import Path

import pandas as pd

# Configuration: change these values, not the loading code.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

REPOSITORY = "https://media.githubusercontent.com/media/StackExchange/Survey/main/packages/archive/"

# Local name -> (path in the Stack Overflow archive, SHA-256 checksum)
FILES = {
    "so_2026_results.csv": ("2026/survey_results_public.csv",
                            "ad520b4d5d71f240141e63f0d6f81a3b1898cbdc69efe9ea985496533b15fc2c"),
    "so_2026_schema.csv": ("2026/survey_results_schema.csv",
                           "0892967cacdac5cdd1a7668de6f5edd8947bcc0ab204b7ec3e2d81084eb00b63"),
    "so_2025_results.csv": ("2025/results.csv",
                            "2d1f65308877282edfb4470520eabbc08cb499118432a3dcec6a66c086aa2baa"),
    "so_2025_schema.csv": ("2025/schema.csv",
                           "1d24951e04eab46c6f9fecef6ce8e6b32a0a14a3f0eecdcf62f70833a74b3ff8"),
}


def fetch(name):
    """Download the file from the Stack Overflow archive if it is missing, then check its checksum."""
    remote_path, expected = FILES[name]
    path = DATA_DIR / name
    if not path.exists():
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        print(f"Downloading {name} from github.com/StackExchange/Survey…")
        with urllib.request.urlopen(REPOSITORY + remote_path, timeout=300) as response:
            path.write_bytes(response.read())
    checksum = hashlib.sha256(path.read_bytes()).hexdigest()
    if checksum != expected:
        path.unlink()
        raise RuntimeError(f"{name}: unexpected file (checksum {checksum[:12]}…). "
                           "It has been deleted; run the download again.")
    print(f"{name}: checked ({path.stat().st_size / 1e6:.1f} MB) — data/{name}")
    return path


def load_survey(year, columns=None):
    """Load the answers of one edition (2025 or 2026), optionally only some columns."""
    path = fetch(f"so_{year}_results.csv")
    usecols = None if columns is None else lambda c: c in set(columns)
    df = pd.read_csv(path, usecols=usecols, low_memory=False)
    df["SurveyYear"] = year
    return df


def load_schema(year):
    """Load the questions of one edition."""
    return pd.read_csv(fetch(f"so_{year}_schema.csv"))
