"""Axis 1 - Who are the developers?"""

import streamlit as st

from src import charts
from src.app_utils import caption_for, get_population, population_banner, shared_filters, show_figure
from src.logic import axis1_profiles as logic

st.set_page_config(page_title="Axis 1 - Who are the developers", page_icon="👤", layout="wide")

scope, employment = shared_filters()
pop = get_population(2026, scope, employment)

st.title("Axis 1 - Who are the developers?")
population_banner(pop)

# Most common roles
roles = logic.top_roles(pop)

show_figure(
    charts.barh_shares(
        roles,
        "Full-stack developers are the largest group",
        caption_for(roles.attrs["n_answered"]),
        highlight=[roles.index[0]]
    )
)

# Profile selected by the user
PROFILES = {
    "Experience": "experience",
    "Age": "Age",
    "Education": "Education",
    "Gender": "Gender",
}

st.session_state.setdefault("axis1_profile", "Experience")

profile = st.selectbox(
    "Profile to describe",
    list(PROFILES),
    key="axis1_profile",
)

col = PROFILES[profile]

table = {
    "experience": logic.experience_distribution,
    "Age": logic.age_distribution,
    "Education": logic.education_distribution,
    "Gender": logic.gender_distribution,
}[col](pop)

sat = logic.satisfaction_by_profile(pop, col)

# Profile overview
left, right = st.columns(2)

with left:
    show_figure(
        charts.barh_shares(
            table,
            f"Respondents by {profile.lower()}",
            caption_for(table.attrs["n_answered"]),
        )
    )

with right:
    fig = charts.bars_by_group(
        sat,
        f"Satisfaction by {profile.lower()}",
        caption_for(
            sat.attrs["n_answered"],
            note="hatched: fewer than 30 respondents",
        ),
    )

    # Rotate labels to make education categories easier to read
    if profile == "Education":
        for label in fig.axes[0].get_xticklabels():
            label.set_rotation(35)
            label.set_ha("right")

        fig.set_size_inches(9, 5.5)

    show_figure(fig)

    # Warning for small groups
    if (sat["n"] < 30).any():
        st.warning(
            "⚠️ Some groups have fewer than 30 respondents. "
            "Hatched bars should be interpreted with caution."
        )

# Main takeaway
st.markdown(
    "**So what?** The survey population is not evenly distributed across profiles. "
    "Full-stack developers are the largest group, and some categories are much more represented than others. "
    "Satisfaction levels also vary across experience, education, age and gender groups. "
    "Overall, the results suggest that both personal and professional characteristics are linked to developer satisfaction and should be considered when interpreting survey results."
)