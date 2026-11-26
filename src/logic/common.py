"""Shared calculations, used by every axis. No Streamlit inside.

Every function returns a DataFrame that carries its count (n): the views never compute
a share without the number of respondents behind it.
"""
import pandas as pd

from src.population import MIN_N


def share_table(df, col, order=None, multi=False):
    """Share of each answer among the respondents who answered `col`, with the count.

    multi=True for "select all that apply" questions (answers separated by ";"):
    the share is then the share of respondents who chose the answer, and shares do not add up to 100%.
    """
    answered = df[col].dropna()
    if multi:
        counts = answered.str.split(";").explode().str.strip().value_counts()
    else:
        counts = answered.value_counts()
    if order is not None:
        counts = counts.reindex([o for o in order if o in counts.index])
    table = pd.DataFrame({"n": counts.astype(int), "share": counts / len(answered)})
    table.index.name = col
    table.attrs["n_answered"] = len(answered)
    return table


def mean_by(df, group, value="JobSat", low_col="low_sat"):
    """Count, mean, median and share of low values of `value`, for each group of `group`."""
    data = df.dropna(subset=[group, value])
    table = data.groupby(group, observed=True).agg(
        n=(value, "size"), mean=(value, "mean"), median=(value, "median"),
        low_share=(low_col, "mean"),
    )
    table["enough_n"] = table["n"] >= MIN_N
    table.attrs["n_answered"] = len(data)
    return table


def crosstab_shares(df, rows, cols):
    """Share of each column answer within each row group (rows add up to 100%), plus row counts."""
    data = df.dropna(subset=[rows, cols])
    table = pd.crosstab(data[rows], data[cols], normalize="index")
    table["n"] = data.groupby(rows, observed=True).size()
    table.attrs["n_answered"] = len(data)
    return table


def keep_enough(table, n_col="n"):
    """Keep only the groups with at least MIN_N respondents."""
    return table[table[n_col] >= MIN_N]
