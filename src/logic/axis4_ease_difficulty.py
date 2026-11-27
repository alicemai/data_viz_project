"""Axis 4 · What makes the job easier, or harder. Owner: ...

Logic only (no Streamlit): each function takes the population and returns a table with its count.
"""
import pandas as pd

from src.logic.common import mean_by, share_table

# Order of the answers in the matrix questions JobEaseAI_1..10 and JobDifficultyAI_1..10 (survey schema)
EASE_FACTORS = [
    "Clear priorities or requirements", "Access to the right tools or platforms",
    "Reliable systems, infrastructure, or environments", "Helpful documentation or knowledge sharing",
    "Supportive teammates, managers, or mentors", "Enough time, staffing, or resources",
    "Leadership activity or organizational changes", "Better processes, workflows, or coordination",
    "Nothing has made my job easier in the past 6 months", "I’m not sure",
]
DIFFICULTY_FACTORS = [
    "Unclear priorities or requirements", "Lack of access to the right tools or platforms",
    "Unreliable systems, infrastructure, or environments", "Poor documentation or knowledge sharing",
    "Lack of support from teammates, managers, or mentors", "Not enough time, staffing, or resources",
    "Inefficient processes, workflows, or coordination", "Leadership activity or organizational changes",
    "Nothing has made my job harder in the past 6 months", "I’m not sure",
]


def ease_factors(df):
    """What made the job easier in the past 6 months (one answer per respondent)."""
    return share_table(df, "JobEase")


def difficulty_factors(df):
    """What made the job harder in the past 6 months (one answer per respondent)."""
    return share_table(df, "JobDifficulty")


def satisfaction_by_difficulty(df):
    return mean_by(df, "JobDifficulty").sort_values("mean")


def difficulty_low_vs_high(df):
    """Share of each difficulty among low-satisfaction (≤ 5) and other respondents."""
    data = df.dropna(subset=["JobDifficulty", "low_sat"])
    table = pd.crosstab(data["JobDifficulty"], data["low_sat"].map({True: "Score ≤ 5", False: "Score ≥ 6"}),
                        normalize="columns")
    table.attrs["n"] = data["low_sat"].map({True: "Score ≤ 5", False: "Score ≥ 6"}).value_counts().to_dict()
    table["gap"] = table["Score ≤ 5"] - table["Score ≥ 6"]
    return table.sort_values("gap", ascending=False)


def ai_role(df, kind="difficulty"):
    """For the factor each respondent chose, was AI a reason? (matrix JobEaseAI / JobDifficultyAI)."""
    factors, col, prefix = ((DIFFICULTY_FACTORS, "JobDifficulty", "JobDifficultyAI_") if kind == "difficulty"
                            else (EASE_FACTORS, "JobEase", "JobEaseAI_"))
    rows = []
    for i, factor in enumerate(factors, start=1):
        answers = df.loc[df[col] == factor, f"{prefix}{i}"].dropna()
        if len(answers):
            rows.append({"factor": factor, "n": len(answers),
                         "share AI a reason": answers.str.startswith("Yes").mean()})
    return pd.DataFrame(rows).set_index("factor").sort_values("n", ascending=False)
