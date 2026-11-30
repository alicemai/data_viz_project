"""Axis 2 Work conditions (branch axis-2)."""
import streamlit as st

from src import charts
from src.app_utils import (YEAR, caption_for, get_population, population_banner, shared_filters,
                           show_figure, small_n_warning, stop_if_too_few)
from src.logic import axis2_conditions as logic
from src.population import EXPERIENCE_LABELS

st.set_page_config(page_title="Axis 2 · Work conditions", page_icon="🏢", layout="wide")

scope, employment = shared_filters()
pop = get_population(YEAR, scope, employment)

# Filter of this axis, with a versioned key so that "Reset filters" brings it back to its default.
version = st.session_state.filters_version
with st.sidebar:
    st.subheader("Axis 2 filter")
    bands = st.multiselect("Professional experience", EXPERIENCE_LABELS, default=[],
                           key=f"axis2_experience_{version}", placeholder="All experience levels",
                           help="Years of professional experience (WorkExp), in four bands.")

selection = logic.filter_by_experience(pop, bands)

st.title("Axis 2 · Work conditions")
st.caption("In which settings, organisation sizes and industries do the respondents work, "
           "and how do ESN respondents differ?")
population_banner(selection)
stop_if_too_few(len(selection))

finding, explore, data = st.tabs(["The finding", "Explore", "Data"])

# ---------------------------------------------------------------------------
# The finding: work setting, ESN compared with the other industries
# ---------------------------------------------------------------------------
setting_table = logic.setting_distribution(selection)
esn = logic.esn_share(selection)
esn_setting = logic.setting_esn_vs_others(selection)

with finding:
    c1, c2, c3 = st.columns(3)
    c1.metric("Fully remote", f"{setting_table.loc['Remote', 'share']:.0%}"
              if "Remote" in setting_table.index else "–")
    c2.metric("Respondents working in an ESN", f"{esn['n_esn']}", help=f"out of {esn['n_answered']} who gave their industry")
    c3.metric("Share of ESN respondents", f"{esn['share']:.0%}" if esn["n_answered"] else "–")

    # The title claims the gap only when the selection supports it (rule of the course, activity 6).
    groups_ok = {"ESN", "Other industries"} <= set(esn_setting.index)
    if groups_ok and "Remote" in esn_setting.columns:
        esn_remote = esn_setting.loc["ESN", "Remote"]
        other_remote = esn_setting.loc["Other industries", "Remote"]
        if esn_remote < other_remote:
            title = f"ESN respondents work fully remote less often than the others ({esn_remote:.0%} vs {other_remote:.0%})"
        else:
            title = f"Fully remote work: ESN {esn_remote:.0%}, other industries {other_remote:.0%}"
        if not small_n_warning(int(esn_setting.loc["ESN", "n"]), "the ESN group"):
            show_figure(charts.stacked_shares(
                esn_setting, title,
                caption_for(esn_setting.attrs["n_answered"], note="respondents who gave industry and setting")))
    st.markdown("**So what?** Fewer ESN developers work fully remote, at comparable experience and organisation "
                "size (tested in the axis 2 notebook): remote work is a lever an ESN could test to retain them (hypothesis, not a demonstrated cause).")

# ---------------------------------------------------------------------------
# Explore: work setting overall, by experience, by organisation size
# ---------------------------------------------------------------------------
VIEWS = ["Work setting", "Work setting by experience", "Work setting by organisation size", "Industries"]
with explore:
    view = st.radio("View", VIEWS, horizontal=True, key=f"axis2_view_{version}")
    if view == "Work setting":
        show_figure(charts.barh_shares(setting_table, "Hybrid work is the norm",
                                       caption_for(setting_table.attrs["n_answered"]), highlight=["Remote"]))
    elif view == "Work setting by experience":
        table = logic.setting_by_experience(selection)
        show_figure(charts.stacked_shares(table, "Work setting by professional experience",
                                          caption_for(table.attrs["n_answered"])))
    elif view == "Work setting by organisation size":
        table = logic.setting_by_org_size(selection)
        show_figure(charts.stacked_shares(table, "Work setting by organisation size",
                                          caption_for(table.attrs["n_answered"], note="check n: small groups are fragile")))
    else:
        table = logic.industry_distribution(selection)
        show_figure(charts.barh_shares(table, "Industries of the respondents",
                                       caption_for(table.attrs["n_answered"])))

# ---------------------------------------------------------------------------
# Data: the tables behind the figures, with their counts
# ---------------------------------------------------------------------------
with data:
    st.write("Work setting")
    st.dataframe(setting_table.round(3))
    st.write("Work setting, ESN compared with the other industries")
    st.dataframe(esn_setting.round(3))
