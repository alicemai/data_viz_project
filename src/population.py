"""Who enters the analysis: population, derived columns and 2025 harmonisation.

No Streamlit in this module. Every rule written here is documented in docs/ARCHITECTURE.md
and docs/HARMONISATION.md.
"""
import pandas as pd

# ---------------------------------------------------------------------------
# Columns loaded from each edition
# ---------------------------------------------------------------------------
COLUMNS_2026 = [
    "ResponseId", "Country", "CodeMain", "Employment", "EmploymentAddl", "Age", "Gender", "Education",
    "Role", "WorkExp", "YearsCode", "ICorPM", "WorkSetting", "OrgSize", "Industry", "TechBudget",
    "JobSat", "JobSatComplacent", "JobEase", "JobDifficulty", "ToolCount",
    "KnowledgeA", "ContextFreq", "ContextProblems", "LearnCode", "LearnCodeHow", "CommunitySkills",
    "ConvertedCompYearly",
] + [f"JobEaseAI_{i}" for i in range(1, 11)] + [f"JobDifficultyAI_{i}" for i in range(1, 11)]

COLUMNS_2025 = ["ResponseId", "Country", "Employment", "RemoteWork", "OrgSize", "Industry",
                "ICorPM", "JobSat", "WorkExp", "DevType", "Age", "ConvertedCompYearly"]

# ---------------------------------------------------------------------------
# Population rules
# ---------------------------------------------------------------------------
EMPLOYMENT_CHOICES = {
    "Employed or freelance": ["Employed", "Independent contractor, freelancer, or self-employed"],
    "Employed only": ["Employed"],
    "Freelance only": ["Independent contractor, freelancer, or self-employed"],
}

EUROPE = ["Austria", "Belgium", "Bulgaria", "Croatia", "Cyprus", "Czech Republic", "Denmark", "Estonia",
          "Finland", "France", "Germany", "Greece", "Hungary", "Iceland", "Ireland", "Italy", "Latvia",
          "Lithuania", "Luxembourg", "Malta", "Netherlands", "Norway", "Poland", "Portugal", "Romania",
          "Slovakia", "Slovenia", "Spain", "Sweden", "Switzerland",
          "United Kingdom of Great Britain and Northern Ireland"]

SCOPES = {
    "France": "living in France",
    "Europe": "living in Europe (EU, UK, Switzerland, Norway, Iceland)",
    "World": "from all countries",
}

MIN_N = 30  # below this count, a share is not presented as a result

# ---------------------------------------------------------------------------
# Short labels and orders, shared by all axes
# ---------------------------------------------------------------------------
ESN = "IT services, consulting, systems integration, or managed services"

SETTING_SHORT = {
    "In-person": "In-person",
    "Hybrid (some remote, leans heavy to in-person)": "Hybrid, mostly in-person",
    "Hybrid (some in-person, leans heavy to flexibility)": "Hybrid, mostly flexible",
    "Your choice (very flexible, you can come in when you want or just as needed)": "Your choice",
    "Remote": "Remote",
}
SETTING_ORDER = list(SETTING_SHORT.values())

ORG_SIZE_SHORT = {
    "Just me - I am a freelancer, sole proprietor, etc.": "Just me",
    "Less than 20 employees": "< 20",
    "20 to 99 employees": "20-99",
    "100 to 499 employees": "100-499",
    "500 to 999 employees": "500-999",
    "1,000 to 4,999 employees": "1,000-4,999",
    "5,000 to 9,999 employees": "5,000-9,999",
    "10,000 or more employees": "10,000+",
}
ORG_SIZE_ORDER = list(ORG_SIZE_SHORT.values())

EXPERIENCE_BINS = [-1, 4, 9, 19, 200]
EXPERIENCE_LABELS = ["0-4 years", "5-9 years", "10-19 years", "20+ years"]

LOW_SATISFACTION = 5  # a score of 5 or less out of 10 counts as "low satisfaction"


def add_derived_columns(df):
    """Short labels, ordered categories and indicators used by every axis."""
    out = df.copy()
    out["setting"] = pd.Categorical(out["WorkSetting"].map(SETTING_SHORT), categories=SETTING_ORDER, ordered=True)
    out["org_size"] = pd.Categorical(out["OrgSize"].map(ORG_SIZE_SHORT), categories=ORG_SIZE_ORDER, ordered=True)
    out["experience"] = pd.cut(out["WorkExp"], bins=EXPERIENCE_BINS, labels=EXPERIENCE_LABELS)
    if "Industry" in out:
        out["is_esn"] = out["Industry"].eq(ESN).where(out["Industry"].notna())
    out["low_sat"] = (out["JobSat"] <= LOW_SATISFACTION).where(out["JobSat"].notna())
    return out


def build_population(df, scope="France", employment="Employed or freelance"):
    """Respondents of the chosen scope, in work, who answered the satisfaction question."""
    if scope == "France":
        in_scope = df["Country"] == "France"
    elif scope == "Europe":
        in_scope = df["Country"].isin(EUROPE)
    else:
        in_scope = df["Country"].notna() | df["Country"].isna()
    keep = in_scope & df["Employment"].isin(EMPLOYMENT_CHOICES[employment]) & df["JobSat"].notna()
    return add_derived_columns(df[keep])


def exclusion_chain(df, scope="France", employment="Employed or freelance"):
    """Count the respondents removed by each condition, step by step."""
    step1 = df if scope == "World" else df[df["Country"].isin(EUROPE if scope == "Europe" else ["France"])]
    step2 = step1[step1["Employment"].isin(EMPLOYMENT_CHOICES[employment])]
    step3 = step2[step2["JobSat"].notna()]
    chain = pd.DataFrame({
        "step": ["All respondents", f"Living in: {scope}", f"In work: {employment.lower()}", "Satisfaction answered"],
        "respondents": [len(df), len(step1), len(step2), len(step3)],
    })
    chain["excluded"] = (-chain["respondents"].diff()).fillna(0).astype(int)
    return chain


def describe_population(year, scope="France", employment="Employed or freelance", n=None):
    """One sentence for the caption of every figure: who, which year, how many respondents."""
    text = f"Stack Overflow Developer Survey {year} · respondents {SCOPES[scope]}, {employment.lower()}"
    if n is not None:
        text += f" · n = {n:,}"
    return text + " · self-selected online survey, not all developers"


# ---------------------------------------------------------------------------
# 2025 → 2026 harmonisation (see docs/HARMONISATION.md)
# ---------------------------------------------------------------------------
ICORPM_2026_TO_COMMON = {
    "Individual contributor": "Individual contributor",
    "Individual contributor in a senior or staff-level role": "Individual contributor",
    "People manager": "People manager",
    "Both people manager and individual contributor": "People manager",
}

COMPARABLE_2025 = ["JobSat", "WorkSetting", "OrgSize", "Employment", "WorkExp", "Age", "ICorPM"]


def harmonise_2025(df25):
    """Rename and recode the 2025 columns so that they can be compared with 2026."""
    out = df25.rename(columns={"RemoteWork": "WorkSetting", "DevType": "Role"}).copy()
    # Industry answer lists changed between the two years: not comparable, removed on purpose.
    out = out.drop(columns=["Industry"], errors="ignore")
    return out


def harmonise_icorpm(series):
    """Group the four 2026 answers into the two 2025 answers."""
    return series.map(ICORPM_2026_TO_COMMON).fillna(series)
