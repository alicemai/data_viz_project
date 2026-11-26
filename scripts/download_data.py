"""Download the survey data into data/ and check their checksums.

Usage, from the project root:
    python scripts/download_data.py              # 2026 only
    python scripts/download_data.py --with-2025  # 2026 and 2025
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.data import fetch  # noqa: E402

years = [2026, 2025] if "--with-2025" in sys.argv else [2026]
for year in years:
    fetch(f"so_{year}_results.csv")
    fetch(f"so_{year}_schema.csv")
