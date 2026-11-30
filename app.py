"""Main dashboard: the message for the sponsor. Built together on the main branch.

Run from the project root:  streamlit run app.py
"""
from pathlib import Path

import streamlit as st

from src import charts
from src.app_utils import (YEAR, caption_for, get_population, population_banner, shared_filters,
                           show_figure, stop_if_too_few)
from src.logic.dashboard import esn_vs_others, satisfaction_by_context, satisfaction_summary

# st.set_page_config must be the first Streamlit call of the script.
st.set_page_config(page_title="Developers at work in France", page_icon="📊", layout="wide")

# The message of the dashboard (group decision, to confirm with the five axes): one sentence, a claim.
MESSAGE = ("Developers who often discover context too late are clearly less satisfied: "
           "getting the right information to developers is a lever an ESN controls")

scope, employment = shared_filters()
pop = get_population(YEAR, scope, employment)

with st.sidebar:
    st.subheader("About")
    st.write("Stack Overflow Developer Survey 2026, for the HR director of a French IT services company (ESN).")

st.title(MESSAGE)
st.caption(f"Stack Overflow Developer Survey {YEAR} · respondents in work who answered the satisfaction question "
           "· self-selected online survey, not all developers")
population_banner(pop)
stop_if_too_few(len(pop), "this population")

finding, explore, data = st.tabs(["The finding", "Explore", "Data"])

# ---------------------------------------------------------------------------
# The finding: indicators, then the key figure of the message
# ---------------------------------------------------------------------------
summary = satisfaction_summary(pop)
context = satisfaction_by_context(pop)
esn = esn_vs_others(pop)

with finding:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Respondents", f"{summary['n']:,}")
    c2.metric("Median satisfaction", f"{summary['median']:.0f} / 10")
    c3.metric("Score of 5 or less", f"{summary['low_share']:.0%}")
    if {"ESN", "Other industries"} <= set(esn.index):
        gap = esn.loc["ESN", "mean"] - esn.loc["Other industries", "mean"]
        c4.metric("ESN vs other industries", f"{esn.loc['ESN', 'mean']:.1f} / 10", f"{gap:+.1f} points",
                  help=f"Mean satisfaction of the {esn.loc['ESN', 'n']} ESN respondents, "
                       "compared with the other industries")

    fig = charts.bars_by_group(
        context, "The more often context comes too late, the lower the satisfaction",
        caption_for(context.attrs["n_answered"], note="question: how often do you discover important context "
                    "after starting the work? · hatched: fewer than 30 respondents"),
        highlight=["Often", "Very often"])
    show_figure(fig)

# ---------------------------------------------------------------------------
# Explore: the ESN comparison
# ---------------------------------------------------------------------------
with explore:
    fig = charts.bars_by_group(
        esn, "Satisfaction of ESN respondents compared with the other industries",
        caption_for(esn.attrs["n_answered"], note="respondents who gave their industry"),
        highlight=["ESN"])
    show_figure(fig)

# ---------------------------------------------------------------------------
# Data: the tables behind the figures, with their counts
# ---------------------------------------------------------------------------
with data:
    st.write("Satisfaction by frequency of late context")
    st.dataframe(context.round(2))
    st.write("ESN compared with the other industries")
    st.dataframe(esn.round(2))

# ---------------------------------------------------------------------------
# The five axes: a link appears once the page of an axis is merged into main
# ---------------------------------------------------------------------------
st.divider()
st.subheader("Go deeper: five axes")
AXES = [
    ("pages/1_Axis_1_Profiles.py", "1 · Who are the developers"),
    ("pages/2_Axis_2_Work_conditions.py", "2 · Work conditions"),
    ("pages/3_Axis_3_Satisfaction.py", "3 · Satisfaction"),
    ("pages/4_Axis_4_Ease_and_difficulty.py", "4 · What helps, what hinders"),
    ("pages/5_Axis_5_Information.py", "5 · Information and learning"),
]
for col, (page, label, icon) in zip(st.columns(5), AXES):
    if (Path(__file__).parent / page).exists():
        col.page_link(page, label=label, icon=icon)
    else:
        col.markdown(f"{icon} {label}  \n*coming soon*")

with st.expander("Method and limits"):
    st.markdown(
        "- **Source**: Stack Overflow Developer Survey 2026 (ODbL), official archive on GitHub.\n"
        "- **Population**: respondents of the chosen scope, employed or freelance, who answered the satisfaction "
        "question (0 to 10). The count is shown above every figure.\n"
        "- **Self-selection**: respondents chose to answer an online survey; shares describe them, "
        "not all developers.\n"
        "- **Associations, not causes**: these data are observational.\n"
        "- **2025 comparisons** rely on the harmonisation written in `docs/HARMONISATION.md`.")