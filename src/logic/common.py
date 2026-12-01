"""Shared functions used by all axes."""

import pandas as pd

from src.population import MIN_N


def share_table(df, col, order=None, multi=False):
    """Count and share for each answer."""

    # Keep only respondents who answered the question
    answered = df[col].dropna()

    # For multiple-choice questions, split all selected answers
    if multi:
        counts = answered.str.split(";").explode().str.strip().value_counts()
    else:
        counts = answered.value_counts()

    # Apply a specific display order if needed
    if order is not None:
        counts = counts.reindex([x for x in order if x in counts.index])

    # Build the final table
    table = pd.DataFrame({"n": counts.astype(int), "share": counts / len(answered)})

    # Store useful information for the charts
    table.index.name = col
    table.attrs["n_answered"] = len(answered)

    return table


def mean_by(df, group, value="JobSat", low_col="low_sat"):
    """Summary statistics by group."""

    # Remove rows with missing values
    data = df.dropna(subset=[group, value])

    # Calculate statistics for each group
    table = data.groupby(group, observed=True).agg(
        n=(value, "size"),
        mean=(value, "mean"),
        median=(value, "median"),
        low_share=(low_col, "mean")
    )

    # Check whether the group is large enough
    table["enough_n"] = table["n"] >= MIN_N

    # Store the number of valid responses
    table.attrs["n_answered"] = len(data)

    return table


def crosstab_shares(df, rows, cols):
    """Shares by group."""

    # Keep only complete responses
    data = df.dropna(subset=[rows, cols])

    # Calculate shares for each row group
    table = pd.crosstab(data[rows], data[cols], normalize="index")

    # Add the number of respondents
    table["n"] = data.groupby(rows, observed=True).size()

    # Store the total number of valid responses
    table.attrs["n_answered"] = len(data)

    return table


def keep_enough(table, n_col="n"):
    """Keep groups with enough respondents."""

    # Remove groups smaller than MIN_N
    return table[table[n_col] >= MIN_N]