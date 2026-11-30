"""Axis 1 · Who are the developers?

Logic only (no Streamlit): each function takes the population and returns a table with its count.
"""
from src.logic.common import mean_by, share_table
from src.population import EXPERIENCE_LABELS

AGE_ORDER = ["18-24 years old", "25-34 years old", "35-44 years old", "45-54 years old",
             "55-64 years old", "65 years or older"]


def top_roles(df, k=10):
    """The k most frequent roles."""
    return share_table(df, "Role").head(k)


def experience_distribution(df):
    """Share of respondents in each experience band."""
    return share_table(df, "experience", order=EXPERIENCE_LABELS)


def age_distribution(df):
    return share_table(df, "Age", order=AGE_ORDER)


def education_distribution(df):
    return share_table(df, "Education")


def gender_distribution(df):
    return share_table(df, "Gender")


def satisfaction_by_profile(df, profile_col):
    """Satisfaction for each value of a profile column (experience, Age, Role…)."""
    return mean_by(df, profile_col)
