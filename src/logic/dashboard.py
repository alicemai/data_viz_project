"""Indicators used in the main dashboard."""

import pandas as pd

from src.logic.common import mean_by

CONTEXT_ORDER = ["Never", "Rarely", "Sometimes", "Often", "Very often"]


def satisfaction_summary(df):
    """Satisfaction summary."""

    # Keep valid satisfaction scores
    s = df["JobSat"].dropna()

    return {"n": len(s), "mean": s.mean(), "median": s.median(), "low_share": (s <= 5).mean()}


def esn_vs_others(df):
    """Compare ESN respondents with other industries."""

    # Create two groups
    data = df.dropna(subset=["is_esn"]).assign(
        group=lambda d: d["is_esn"].map({True: "ESN", False: "Other industries"})
    )

    return mean_by(data, "group")


def satisfaction_by_context(df):
    """Satisfaction by context frequency."""

    # Set the order of the answers
    data = df.assign(
        ContextFreq=pd.Categorical(df["ContextFreq"], categories=CONTEXT_ORDER, ordered=True)
    )

    return mean_by(data, "ContextFreq")