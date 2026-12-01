"""Axis 4: What makes the job easier, or harder. Owner: ALice"""
import streamlit as st
from src import charts
from src.app_utils import caption_for, get_population, population_banner, shared_filters, show_figure
from src.logic import axis4_ease_difficulty as logic

st.set_page_config(page_title="Axis 4: What helps, what hinders", page_icon="⚖️", layout="wide")
scope, employment = shared_filters()
pop = get_population(2026, scope, employment)

st.title("Axis 4: What makes the job easier, or harder")
population_banner(pop)

st.session_state.setdefault("axis4_kind", "Harder")
kind = st.radio("Factor", ["Harder", "Easier"], horizontal=True, key="axis4_kind")

table = logic.difficulty_factors(pop) if kind == "Harder" else logic.ease_factors(pop)
show_figure(charts.barh_shares(table, f"What made the job {kind.lower()} in the past 6 months",
                               caption_for(table.attrs["n_answered"], note="one answer per respondent"),
                               highlight=list(table.index[:2])))

st.subheader("Was AI a reason?")
ai = logic.ai_role(pop, "difficulty" if kind == "Harder" else "ease")
if len(ai):
    # Factors chosen by fewer than MIN_N respondents are drawn hatched by src/charts.py
    show_figure(charts.barh_shares(ai, "Share who say AI was a reason, for the factor they chose",
                                   caption_for(int(ai["n"].sum()), note="n = respondents who chose the factor"),
                                   value="share AI a reason"))
else:
    st.warning("No respondent answered this question in the selection: widen the population.")

st.markdown("**So what?** What makes developers' jobs harder is mostly how work is organised (not enough time or staff, unclear priorities, inefficient processes) more than the technology itself, and about a third of those who name these problems link them to AI, so clear priorities and enough capacity should come before, or alongside, any AI rollout.")
