"""Axis 3 · Satisfaction. Owner: Emile (branch axis-3)"""
import streamlit as st

from src import charts
from src.app_utils import caption_for, get_population, population_banner, shared_filters, show_figure
from src.logic import axis3_satisfaction as logic

st.set_page_config(page_title="Axis 3 · Satisfaction", page_icon="🙂", layout="wide")
scope, employment = shared_filters()
pop = get_population(2026, scope, employment)

st.title("Axis 3 · Satisfaction")
population_banner(pop)

summary = logic.satisfaction_summary(pop)
c1, c2, c3 = st.columns(3)
c1.metric("Mean", f"{summary['mean']:.1f} / 10")
c2.metric("Median", f"{summary['median']:.0f} / 10")
c3.metric("Score of 5 or less", f"{summary['low_share']:.0%}")

dist = logic.satisfaction_distribution(pop)
show_figure(charts.barh_shares(dist.iloc[::-1], "Most respondents give 7 or 8 out of 10",
                               caption_for(dist.attrs["n_answered"]), highlight=["0", "1", "2", "3", "4", "5"]))

GROUPS = {"Work setting": "setting", "Organisation size": "org_size", "Experience": "experience",
          "IC or manager": "ICorPM"}
st.session_state.setdefault("axis3_group", "Work setting")
group = st.selectbox("Compare satisfaction by", list(GROUPS), key="axis3_group")
table = logic.satisfaction_by(pop, GROUPS[group])
show_figure(charts.bars_by_group(table, f"Satisfaction by {group.lower()}",
                                 caption_for(table.attrs["n_answered"], note="hatched: fewer than 30 respondents")))

st.subheader("2025 → 2026 (harmonised)")
if st.toggle("Compare with 2025", key="axis3_compare"):
    pop25 = get_population(2025, scope, employment)
    years = logic.compare_years(pop25, pop)
    years.index = years.index.astype(str)
    show_figure(charts.bars_by_group(years, "Satisfaction 2025 vs 2026",
                                     f"Stack Overflow Developer Survey 2025 and 2026 · same population rules · "
                                     f"n = {years.loc['2025', 'n']:,} (2025), {years.loc['2026', 'n']:,} (2026) · "
                                     "self-selected respondents: a change of respondents can move the mean"))

st.markdown("**So what?** Satisfaction is fairly high (about 7 out of 10), but one respondent in five gives 5 or less, "
            "and this share rose between 2025 and 2026 in the default view. Work setting, organisation size and "
            "experience move the mean by less than one point: the dissatisfied are spread across every profile, "
            "so the HR director should ask each consultant directly rather than target one group. "
            "*Self-selected respondents: the respondents change from one year to the next.*")
