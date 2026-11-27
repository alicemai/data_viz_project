"""Indicators of the main dashboard. Common core, built together. No Streamlit inside.

The axes reuse these functions instead of copying them.
"""
import pandas as pd

from src.logic.common import mean_by

CONTEXT_ORDER = ["Never", "Rarely", "Sometimes", "Often", "Very often"]


def satisfaction_summary(df):
    """Count, mean, median and share of scores of 5 or less."""
    s = df["JobSat"].dropna()
    return {"n": len(s), "mean": s.mean(), "median": s.median(), "low_share": (s <= 5).mean()}


def esn_vs_others(df):
    """Satisfaction of ESN respondents compared with the other industries."""
    data = df.dropna(subset=["is_esn"]).assign(group=lambda d: d["is_esn"].map({True: "ESN", False: "Other industries"}))
    return mean_by(data, "group")


def satisfaction_by_context(df):
    """Satisfaction by how often important context is discovered after starting the work."""
    data = df.assign(ContextFreq=pd.Categorical(df["ContextFreq"], categories=CONTEXT_ORDER, ordered=True))
    return mean_by(data, "ContextFreq")
