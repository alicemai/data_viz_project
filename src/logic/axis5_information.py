"""Axis 5 · Information, context and learning. Owner: ...

Logic only (no Streamlit): each function takes the population and returns a table with its count
(column `n` and/or `attrs["n_answered"]`).

Main question of the axis: how much time is lost looking for information, how often does context come
too late, and does it go with lower satisfaction?
"""
import numpy as np
import pandas as pd

from src.logic.common import crosstab_shares, mean_by, share_table
from src.logic.dashboard import CONTEXT_ORDER, satisfaction_by_context  # noqa: F401 (shared with the dashboard)
from src.population import MIN_N, ORG_SIZE_ORDER, harmonise_icorpm

# ---------------------------------------------------------------------------
# Axis rules: written once, imported by the notebook and the page
# ---------------------------------------------------------------------------
HOURS_BINS = [-1, 2, 5, 10, 20, 200]
HOURS_LABELS = ["0-2 h", "3-5 h", "6-10 h", "11-20 h", "20+ h"]

# "Late context" = important context discovered "often" or "very often" after starting the work.
# "Not applicable" and "Not sure" are left out of both groups (they are not a frequency).
CONTEXT_LATE = ["Often", "Very often"]
LATE = "Often or very often"
NOT_LATE = "Never to sometimes"
CONTEXT_GROUPS = [NOT_LATE, LATE]

# Segments used to test the gap (Simpson's paradox). Two or three bands only, so that the French
# groups can reach MIN_N respondents.
EXPERIENCE_SPLIT = 10  # years of professional experience
HOURS_SPLIT = 5        # hours per week looking for information
INDUSTRY_GROUPS = {True: "ESN", False: "Other industries"}
INDUSTRY_CHOICES = ["All industries", "ESN", "Other industries"]
ORG_SIZE_3 = {**{s: "Fewer than 100" for s in ORG_SIZE_ORDER[:3]},
              **{s: "100-999" for s in ORG_SIZE_ORDER[3:5]},
              **{s: "1,000 or more" for s in ORG_SIZE_ORDER[5:]}}
SEGMENTS = {
    "industry": "Industry",
    "experience_2": "Professional experience",
    "org_size_3": "Organisation size",
    "role": "Role",
    "hours_2": "Hours looking for information",
}


# ---------------------------------------------------------------------------
# Derived columns and selection
# ---------------------------------------------------------------------------
def add_axis_columns(df):
    """Context group, hours band and the segment columns of the axis (a copy, the population is not modified)."""
    out = df.copy()
    freq = out["ContextFreq"]
    out["context_late"] = pd.Categorical(
        np.where(freq.isin(CONTEXT_LATE), LATE, np.where(freq.isin(CONTEXT_ORDER), NOT_LATE, None)),
        categories=CONTEXT_GROUPS, ordered=True)
    out["hours_band"] = pd.cut(out["KnowledgeA"], bins=HOURS_BINS, labels=HOURS_LABELS)
    out["industry"] = out["is_esn"].map(INDUSTRY_GROUPS) if "is_esn" in out else None
    out["experience_2"] = pd.Series(np.where(out["WorkExp"] < EXPERIENCE_SPLIT,
                                             f"Less than {EXPERIENCE_SPLIT} years", f"{EXPERIENCE_SPLIT} years or more"),
                                    index=out.index).where(out["WorkExp"].notna())
    out["org_size_3"] = out["org_size"].astype("object").map(ORG_SIZE_3)
    out["role"] = harmonise_icorpm(out["ICorPM"])
    out["hours_2"] = pd.Series(np.where(out["KnowledgeA"] <= HOURS_SPLIT,
                                        f"{HOURS_SPLIT} h or less", f"More than {HOURS_SPLIT} h"),
                               index=out.index).where(out["KnowledgeA"].notna())
    return out


def select_industry(df, choice="All industries"):
    """Keep all respondents, only ESN respondents, or only the other industries (a subset, never modified)."""
    if choice == "All industries":
        return df
    return df[df["is_esn"].map(INDUSTRY_GROUPS) == choice]


# ---------------------------------------------------------------------------
# Time looking for information (KnowledgeA)
# ---------------------------------------------------------------------------
def hours_looking_for_information(df):
    """Hours per week spent looking for information (KnowledgeA): summary of those who answered."""
    s = df["KnowledgeA"].dropna()
    return {"n": len(s), "median": s.median(), "share_10h_plus": (s >= 10).mean()}


def hours_bands(df):
    """Share of respondents in each band of hours per week looking for information."""
    data = df.assign(hours_band=pd.cut(df["KnowledgeA"], bins=HOURS_BINS, labels=HOURS_LABELS))
    return share_table(data, "hours_band", order=HOURS_LABELS)


def satisfaction_by_hours(df):
    """Satisfaction by band of hours per week looking for information."""
    data = df.assign(hours_band=pd.cut(df["KnowledgeA"], bins=HOURS_BINS, labels=HOURS_LABELS))
    return mean_by(data, "hours_band")


def hours_by_context(df):
    """Median hours per week looking for information, for each frequency of late context."""
    data = df.assign(ContextFreq=pd.Categorical(df["ContextFreq"], categories=CONTEXT_ORDER, ordered=True))
    data = data.dropna(subset=["ContextFreq", "KnowledgeA"])
    table = data.groupby("ContextFreq", observed=True)["KnowledgeA"].agg(n="size", median="median", mean="mean")
    table["enough_n"] = table["n"] >= MIN_N
    table.attrs["n_answered"] = len(data)
    return table


# ---------------------------------------------------------------------------
# Context discovered too late (ContextFreq) and satisfaction
# ---------------------------------------------------------------------------
def context_frequency(df):
    """How often important context is discovered after starting the work."""
    return share_table(df, "ContextFreq", order=CONTEXT_ORDER)


def satisfaction_by_late_context(df):
    """Satisfaction of the two context groups: late ('often' or 'very often') against 'never to sometimes'."""
    return mean_by(add_axis_columns(df), "context_late")


def satisfaction_distribution_by_context(df):
    """Share of each satisfaction score (0-10) within each context group (rows add up to 100%), with counts."""
    data = add_axis_columns(df)
    data["score"] = data["JobSat"].astype("Int64")
    table = crosstab_shares(data, "context_late", "score")
    return table.reindex(columns=list(range(11)) + ["n"], fill_value=0)


def context_gap(df):
    """Gap in mean satisfaction between the two context groups, with both counts (one row)."""
    t = satisfaction_by_late_context(df).reindex(CONTEXT_GROUPS)
    row = {"n_not_late": t.loc[NOT_LATE, "n"], "mean_not_late": t.loc[NOT_LATE, "mean"],
           "n_late": t.loc[LATE, "n"], "mean_late": t.loc[LATE, "mean"]}
    row = {k: (0 if k.startswith("n_") else np.nan) if pd.isna(v) else v for k, v in row.items()}
    row["n_not_late"], row["n_late"] = int(row["n_not_late"]), int(row["n_late"])
    row["gap"] = row["mean_not_late"] - row["mean_late"]
    row["enough_n"] = min(row["n_not_late"], row["n_late"]) >= MIN_N
    return row


def context_gap_by_segment(df, segment):
    """The satisfaction gap between the two context groups, within each group of `segment`.

    Returns one row per group, with the count of each context group; `enough_n` is True only when both
    context groups have at least MIN_N respondents (otherwise the gap must not be presented).
    """
    data = add_axis_columns(df).dropna(subset=[segment, "context_late"])
    rows = {group: context_gap(part) for group, part in data.groupby(segment, observed=True)}
    table = pd.DataFrame.from_dict(rows, orient="index")
    table.index.name = segment
    table.attrs["n_answered"] = len(data)
    return table


def context_gap_all_segments(df):
    """The gap overall, then within every segment of SEGMENTS, in one long table (segment, group)."""
    overall = pd.DataFrame([context_gap(df)], index=pd.MultiIndex.from_tuples([("All", "All respondents")]))
    parts = [overall]
    for col, label in SEGMENTS.items():
        t = context_gap_by_segment(df, col)
        t.index = pd.MultiIndex.from_tuples([(label, g) for g in t.index])
        parts.append(t)
    table = pd.concat(parts)
    table.index.names = ["segment", "group"]
    table.attrs["n_answered"] = int(overall["n_not_late"].iloc[0] + overall["n_late"].iloc[0])
    return table


def context_gap_variants(df):
    """Robustness: the gap under other definitions of 'late' and other indicators (calculation variants)."""
    data = add_axis_columns(df).dropna(subset=["context_late"])
    very = data["ContextFreq"] == "Very often"
    late = data["context_late"] == LATE
    sat = data["JobSat"]
    rows = [
        ("Reference: mean, 'often or very often' vs the rest", sat[~late].mean() - sat[late].mean(), late.sum(), (~late).sum()),
        ("Strict: mean, 'very often' only vs 'never to sometimes'", sat[~late].mean() - sat[very].mean(), very.sum(), (~late).sum()),
        ("Median instead of mean", sat[~late].median() - sat[late].median(), late.sum(), (~late).sum()),
        ("Share of low satisfaction (late minus not late, in points)",
         100 * (data.loc[late, "low_sat"].mean() - data.loc[~late, "low_sat"].mean()), late.sum(), (~late).sum()),
    ]
    table = pd.DataFrame(rows, columns=["variant", "gap", "n_late", "n_not_late"]).set_index("variant")
    table["enough_n"] = table[["n_late", "n_not_late"]].min(axis=1) >= MIN_N
    table.attrs["n_answered"] = len(data)
    return table


def context_problems(df):
    """What makes it hard to get context (select all that apply)."""
    return share_table(df, "ContextProblems", multi=True)


def context_problems_by_group(df, top=None):
    """Share of each context problem within each context group, and the gap in points (late minus not late).

    Denominator: respondents of the group who answered both ContextFreq and ContextProblems.
    """
    data = add_axis_columns(df).dropna(subset=["context_late", "ContextProblems"])
    columns = {}
    for group in CONTEXT_GROUPS:
        part = data[data["context_late"] == group]
        columns[group] = share_table(part, "ContextProblems", multi=True)["share"]
        columns[f"n {group}"] = len(part)
    table = pd.DataFrame({g: columns[g] for g in CONTEXT_GROUPS}).fillna(0)
    table["gap"] = table[LATE] - table[NOT_LATE]
    table = table.sort_values("gap", ascending=False)
    if top is not None:
        table = table.head(top)
    table.attrs["n_answered"] = len(data)
    table.attrs["n_groups"] = {g: columns[f"n {g}"] for g in CONTEXT_GROUPS}
    return table


# ---------------------------------------------------------------------------
# Learning
# ---------------------------------------------------------------------------
def learning_sources(df):
    """How respondents learned to code in the past year (select all that apply)."""
    return share_table(df, "LearnCodeHow", multi=True)


def skills_influences(df):
    """Sources that influence which skills to learn next (select up to 3)."""
    return share_table(df, "CommunitySkills", multi=True)
