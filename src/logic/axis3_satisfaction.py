"""Axis 3 · Satisfaction. Owner: ...

Logic only (no Streamlit): each function takes the population and returns a table with its count.
"""
import pandas as pd

from src.logic.common import mean_by, share_table
from src.logic.dashboard import esn_vs_others, satisfaction_summary  # noqa: F401 (shared with the dashboard)


def satisfaction_distribution(df):
    """Share of each score from 0 to 10."""
    return share_table(df, "JobSat", order=list(range(11)))


def satisfaction_by(df, col):
    """Satisfaction for each group of `col` (setting, org_size, experience…)."""
    return mean_by(df, col)


def complacency_drivers(df):
    """Primary driver of complacency, among those who answered."""
    return share_table(df, "JobSatComplacent")


def compare_years(pop_2025, pop_2026, col=None):
    """Satisfaction 2025 vs 2026, overall or by a harmonised column (see docs/HARMONISATION.md)."""
    data = pd.concat([pop_2025.assign(year=2025), pop_2026.assign(year=2026)])
    if col is None:
        return mean_by(data, "year")
    return data.groupby([col, "year"], observed=True)["JobSat"].agg(n="size", mean="mean").unstack("year")
