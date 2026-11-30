"""Streamlit layer of the common core: cache, shared filters, population captions.

This is the only module of src/ that imports Streamlit. app.py and the pages call it;
the analysis (src/population.py, src/logic/) never does.
"""
import matplotlib.pyplot as plt
import streamlit as st

from src.data import load_survey
from src.population import (COLUMNS_2025, COLUMNS_2026, EMPLOYMENT_CHOICES, MIN_N, SCOPES,
                            build_population, describe_population, harmonise_2025)

YEAR = 2026

# Default values of the shared filters: a reader who touches nothing sees this population.
DEFAULTS = {"scope": "France", "employment": "Employed or freelance"}


# ---------------------------------------------------------------------------
# Cache: the raw files are read once per server, not at every rerun
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading the 2026 survey…")
def load_2026():
    """The 2026 answers (selected columns), read once and shared by every rerun and every page."""
    return load_survey(2026, COLUMNS_2026)


@st.cache_data(show_spinner="Loading the 2025 survey…")
def load_2025():
    """The 2025 answers, harmonised with 2026 (see docs/HARMONISATION.md)."""
    return harmonise_2025(load_survey(2025, COLUMNS_2025))


@st.cache_data
def get_population(year, scope, employment):
    """The population of one year, scope and employment: 6 combinations per year at most."""
    df = load_2026() if year == 2026 else load_2025()
    return build_population(df, scope, employment)


# ---------------------------------------------------------------------------
# Session data: the shared filters are kept when the reader changes page
# ---------------------------------------------------------------------------
def init_session():
    """Create the session values once, under a condition, so that a rerun does not reset them."""
    for key, value in DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = value
    if "filters_version" not in st.session_state:
        st.session_state.filters_version = 0


def _remember(key, widget_key):
    """Callback of a filter: copy the widget value into a session value that survives page changes."""
    st.session_state[key] = st.session_state[widget_key]


def reset_filters():
    """Callback of the reset button: back to the default population.

    The new version gives every widget a new key, so Streamlit draws them again
    from the default values (the pattern of the course, activity 5).
    """
    for key, value in DEFAULTS.items():
        st.session_state[key] = value
    st.session_state.filters_version += 1


def shared_filters():
    """Sidebar filters common to the whole app. Returns (scope, employment)."""
    init_session()
    version = st.session_state.filters_version
    scopes, employments = list(SCOPES), list(EMPLOYMENT_CHOICES)
    with st.sidebar:
        st.subheader("Population")
        st.radio("Respondents living in", scopes, index=scopes.index(st.session_state["scope"]),
                 key=f"scope_{version}", on_change=_remember, args=("scope", f"scope_{version}"),
                 help="Widen to Europe or World when a French group is too small.")
        st.radio("Employment", employments, index=employments.index(st.session_state["employment"]),
                 key=f"employment_{version}", on_change=_remember, args=("employment", f"employment_{version}"))
        st.button("Reset filters", on_click=reset_filters)
        st.caption(f"A share computed on fewer than {MIN_N} respondents is hatched or hidden: "
                   "it is not a result.")
    return st.session_state["scope"], st.session_state["employment"]


# ---------------------------------------------------------------------------
# The population, shown everywhere
# ---------------------------------------------------------------------------
def population_banner(df, year=YEAR):
    """The population of the page, above its figures."""
    st.info(describe_population(year, st.session_state["scope"], st.session_state["employment"], n=len(df)),
            icon="👥")


def caption_for(n, year=YEAR, note=None):
    """Caption of one figure: who, which year, how many respondents answered this question."""
    text = describe_population(year, st.session_state["scope"], st.session_state["employment"], n=n)
    return text if note is None else f"{text} · {note}"


def show_figure(fig):
    """Draw a matplotlib figure from src/charts.py, then free its memory."""
    st.pyplot(fig, clear_figure=True)
    plt.close(fig)


def small_n_warning(n, what="this view"):
    """Warn when a view rests on too few respondents. Returns True when it is too small."""
    if n < MIN_N:
        st.warning(f"Only {n} respondents in {what}: too few to draw a conclusion. "
                   "Widen the population (Europe, World) or remove a filter.")
        return True
    return False


def stop_if_too_few(n, what="this selection"):
    """Same check, then stop the page: nothing below is drawn on a selection that is too small."""
    if small_n_warning(n, what):
        st.stop()