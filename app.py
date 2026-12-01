"""Main dashboard: the message for the sponsor. Built together on the main branch.

Run from the project root:  streamlit run app.py
"""
from pathlib import Path

import streamlit as st

from src import charts
from src.app_utils import caption_for, get_population, population_banner, shared_filters, show_figure
from src.logic.dashboard import esn_vs_others, satisfaction_by_context, satisfaction_summary

st.set_page_config(page_title="Developers at work in France", page_icon="📊", layout="wide")

scope, employment = shared_filters()
pop = get_population(2026, scope, employment)

st.title("Developers at work: what an ESN can act on")
st.caption("For the HR director of an IT services company (ESN) of 3,000 people · Stack Overflow Developer Survey 2026")

# ---------------------------------------------------------------------------
# The message (group): the synthesis of notebooks/00_common_core.ipynb, written once the axes are explored
# ---------------------------------------------------------------------------
st.subheader("The message")
st.markdown("> **One French developer in five rates their job satisfaction 5/10 or lower. This dissatisfaction is "
            "driven less by who developers are than by how their work is organised: those who often receive context "
            "too late are twice as likely to be dissatisfied, and the share rises to 29% in IT services companies "
            "(vs 18% elsewhere). These are levers an ESN directly controls.**")

population_banner(pop)

summary = satisfaction_summary(pop)
esn = esn_vs_others(pop)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Respondents", f"{summary['n']:,}")
c2.metric("Median satisfaction", f"{summary['median']:.0f} / 10")
c3.metric("Score of 5 or less", f"{summary['low_share']:.0%}")
if {"ESN", "Other industries"} <= set(esn.index):
    gap = esn.loc["ESN", "mean"] - esn.loc["Other industries", "mean"]
    c4.metric("ESN vs other industries", f"{esn.loc['ESN', 'mean']:.1f}", f"{gap:+.1f} points",
              help=f"Mean satisfaction, n = {esn.loc['ESN', 'n']} ESN respondents")

left, right = st.columns(2)
with left:
    table = satisfaction_by_context(pop)
    fig = charts.bars_by_group(
        table, "Satisfaction falls when context is discovered late",
        caption_for(table.attrs["n_answered"], note="question: how often do you discover important context after starting?"),
        highlight=["Often", "Very often"])
    show_figure(fig)
with right:
    fig = charts.bars_by_group(
        esn, "ESN respondents are less satisfied than the others",
        caption_for(esn.attrs["n_answered"], note="respondents who gave their industry"),
        highlight=["ESN"])
    show_figure(fig)

st.divider()
st.subheader("Go deeper: five axes")
AXES = [
    ("pages/Axis_1_Profiles.py", "1 Who are the developers"),
    ("pages/Axis_2_Work_conditions.py", "2 Work conditions"),
    ("pages/Axis_3_Satisfaction.py", "3 Satisfaction"),
    ("pages/Axis_4_Ease_and_difficulty.py", "4 What helps, what hinders"),
    ("pages/Axis_5_Information.py", "5 Information and learning"),
]
for col, (page, label) in zip(st.columns(5), AXES):
    if (Path(__file__).parent / page).exists():
        col.page_link(page, label=label)
    else:  # the axis has not been merged into main yet
        col.markdown(f"{label}  \n*coming soon*")

with st.expander("Method and limits"):
    st.markdown(
        "- **Source**: Stack Overflow Developer Survey 2026 (ODbL), official archive on GitHub.\n"
        "- **Population**: respondents of the chosen scope, employed or freelance, who answered the satisfaction "
        "question (0 to 10). The count is shown above every figure.\n"
        "- **Self-selection**: respondents chose to answer an online survey; shares describe them, "
        "not all developers.\n"
        "- **Associations, not causes**: these data are observational.\n"
        "- **2025 comparisons** rely on the harmonisation coded in `harmonise_2025` (`src/population.py`).")
