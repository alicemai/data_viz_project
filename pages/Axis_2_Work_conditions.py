"""Axis 2 Work conditions"""
import streamlit as st

from src import charts
from src.app_utils import caption_for, get_population, population_banner, shared_filters, show_figure
from src.logic import axis2_conditions as logic

st.set_page_config(page_title="Axis 2 · Work conditions", page_icon="🏢", layout="wide")
scope, employment = shared_filters()
pop = get_population(2026, scope, employment)

st.title("Axis 2 · Work conditions")
population_banner(pop)

esn = logic.esn_share(pop)
c1, c2 = st.columns(2)
c1.metric("Respondents working in an ESN", f"{esn['n_esn']}", help=f"out of {esn['n_answered']} who gave their industry")
c2.metric("Share of ESN respondents", f"{esn['share']:.0%}")

st.session_state.setdefault("axis2_view", "Work setting")
view = st.radio("View", ["Work setting", "Organisation size", "Industry"], horizontal=True, key="axis2_view")
table = {"Work setting": logic.setting_distribution, "Organisation size": logic.org_size_distribution,
         "Industry": logic.industry_distribution}[view](pop)
show_figure(charts.barh_shares(table, f"Respondents by {view.lower()}", caption_for(table.attrs["n_answered"])))

st.subheader("Do ESN respondents work in the same settings as the others?")
cross = logic.setting_esn_vs_others(pop)
show_figure(charts.stacked_shares(cross, "Work setting: ESN compared with other industries",
                                  caption_for(cross.attrs["n_answered"], note="respondents who gave industry and setting")))

st.markdown("**So what?** In France, ESN respondents work fully remote less often than the others "
            "(14% vs 22%), and the gap holds at comparable experience. Juniors are the least flexible: "
            "42% of those with 0-4 years work fully in-person. Offering more remote work, starting with "
            "juniors, is a retention lever an ESN could test (an association in a self-selected survey, "
            "not a demonstrated cause).")