"""Axis 5 · Information, context and learning: the Streamlit page.

Interface only: every number comes from src/ (population, logic, charts). Until src/app_utils.py and
app.py exist, the page caches the data itself and can be run alone:
    streamlit run pages/5_Axis_5_Information.py
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:  # needed when the page is run alone
    sys.path.insert(0, str(PROJECT_ROOT))

from src import charts  # noqa: E402
from src.data import load_survey  # noqa: E402
from src.logic import axis5_information as logic  # noqa: E402
from src.logic.common import keep_enough  # noqa: E402
from src.population import COLUMNS_2026, EMPLOYMENT_CHOICES, MIN_N, SCOPES, build_population, describe_population  # noqa: E402

st.set_page_config(page_title="Axis 5 · Information and context", layout="wide")


@st.cache_data
def get_survey():
    """The 2026 answers, loaded and checked once, reused by every rerun (to move to src/app_utils.py)."""
    return load_survey(2026, COLUMNS_2026)


def show(fig):
    """Draw a matplotlib figure, then free it."""
    st.pyplot(fig)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Filters: each answers a question of the reader; a version counter resets them (ch. V)
# ---------------------------------------------------------------------------
if "axis5_filters_version" not in st.session_state:
    st.session_state.axis5_filters_version = 0


def reset_filters():
    """Callback of the reset button: new widget keys, hence default values."""
    st.session_state.axis5_filters_version += 1


version = st.session_state.axis5_filters_version
with st.sidebar:
    st.subheader("Filters")
    scope = st.radio("Respondents living in", list(SCOPES), key=f"axis5_scope_{version}",
                     help="When a French group is too small, widen the scope instead of reading a fragile number.")
    employment = st.selectbox("Employment", list(EMPLOYMENT_CHOICES), key=f"axis5_employment_{version}")
    industry = st.radio("Industry", logic.INDUSTRY_CHOICES, key=f"axis5_industry_{version}",
                        help="ESN = 'IT services, consulting, systems integration, or managed services'.")
    st.button("Reset filters", on_click=reset_filters)

pop = build_population(get_survey(), scope, employment)
selection = logic.select_industry(pop, industry)


def caption(n, note=None):
    """Who, which year, how many respondents: under every figure."""
    text = describe_population(2026, scope, employment, n=n)
    if industry != "All industries":
        text += f" · industry: {industry}"
    return text if note is None else f"{text} · {note}"


# ---------------------------------------------------------------------------
# Header and safeguard
# ---------------------------------------------------------------------------
comparison = logic.satisfaction_by_late_context(selection)
gap = logic.context_gap(selection)
low = comparison["low_share"]

if gap["enough_n"] and low.get(logic.LATE, 0) > low.get(logic.NOT_LATE, 1):
    st.title(f"Context discovered too late goes with low satisfaction: {low[logic.LATE]:.0%} "
             f"score 5 or less, against {low[logic.NOT_LATE]:.0%}")
else:
    st.title("Axis 5 · Information, context and satisfaction")
st.caption(caption(len(selection)))

if not gap["enough_n"]:
    st.warning(f"Only {gap['n_late']} respondents with late context and {gap['n_not_late']} without in this selection: "
               f"fewer than {MIN_N} in a group, too few to compare their satisfaction. Widen the scope (Europe, World) "
               "or choose all industries.")
    st.stop()

hours = logic.hours_looking_for_information(selection)
n_ctx = gap["n_late"] + gap["n_not_late"]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Respondents in the selection", f"{len(selection):,}")
c2.metric("Discover context late (often or very often)", f"{gap['n_late'] / n_ctx:.0%}",
          help=f"Among the {n_ctx} respondents who gave a frequency (not applicable and not sure excluded).")
c3.metric("Median hours per week looking for information",
          f"{hours['median']:.0f} h" if hours["n"] >= MIN_N else "n < 30", help=f"n = {hours['n']} who answered.")
c4.metric("Mean satisfaction with late context", f"{gap['mean_late']:.1f} / 10",
          delta=f"{-gap['gap']:+.1f} vs never to sometimes", help=f"n = {gap['n_late']} vs {gap['n_not_late']}.")

st.markdown("**So what?** Respondents who often discover context too late are more than twice as often among the "
            "low scores (5 or less) in the default view, and the gap holds in every segment with enough respondents. "
            "Context is an organisational lever an ESN controls, and it can be measured per mission. "
            "*Association, not cause: self-selected respondents, observational data.*")

finding, segments_tab, lever, time_tab, data_tab = st.tabs(
    ["The finding", "Does it hold everywhere?", "Where to act", "Time and learning", "Data"])

# ---------------------------------------------------------------------------
# The finding: gradient and shape
# ---------------------------------------------------------------------------
with finding:
    ctx_table = logic.satisfaction_by_context(selection)
    shown = keep_enough(ctx_table)
    dropped = [f"{i} (n = {n})" for i, n in ctx_table.loc[~ctx_table["enough_n"], "n"].items()]
    title = ("The more often context comes too late, the lower the satisfaction"
             if len(shown) > 1 and shown["mean"].is_monotonic_decreasing
             else "Mean satisfaction by frequency of late context")
    note = "respondents who gave a frequency" + (f" · not shown, n < {MIN_N}: " + ", ".join(dropped) if dropped else "")
    show(charts.bars_by_group(shown, title, caption(ctx_table.attrs["n_answered"], note), highlight=logic.CONTEXT_LATE))

    dist = logic.satisfaction_distribution_by_context(selection)
    panels = {f"{g} (n = {dist.loc[g, 'n']})": dist.loc[g, list(range(11))] for g in logic.CONTEXT_GROUPS}
    show(charts.small_multiples_shares(
        panels, f"Scores of 5 or less: {low[logic.NOT_LATE]:.0%} without late context, {low[logic.LATE]:.0%} with it",
        caption(dist.attrs["n_answered"], "share of each score within the group · low = 5 or less"),
        xlabel="Job satisfaction (0-10)"))

# ---------------------------------------------------------------------------
# The nuance: the gap within the segments chosen by the reader
# ---------------------------------------------------------------------------
with segments_tab:
    segment = st.radio("Segment", list(logic.SEGMENTS), format_func=logic.SEGMENTS.get, horizontal=True,
                       key=f"axis5_segment_{version}")
    table = logic.context_gap_by_segment(selection, segment)
    ok, hidden = table[table["enough_n"]], table[~table["enough_n"]]
    if ok.empty:
        st.warning(f"No group of this segment has {MIN_N} respondents in both context groups. Widen the scope.")
    else:
        dots = ok[["gap"]].copy()
        dots.index = [f"{g} (n = {a} / {b})" for g, a, b in zip(ok.index, ok["n_not_late"], ok["n_late"])]
        title = (f"Late context goes with lower satisfaction in every group by {logic.SEGMENTS[segment].lower()}"
                 if (dots["gap"] > 0).all() else f"Satisfaction gap by {logic.SEGMENTS[segment].lower()}")
        show(charts.dot_plot(dots, ["gap"], title,
                             caption(table.attrs["n_answered"], "gap = mean (never to sometimes) − mean (often or very "
                                     "often) · n = not late / late"),
                             reference=gap["gap"], reference_label=f"All: {gap['gap']:.1f} points", fmt="{:+.1f}",
                             xlabel="Gap in mean satisfaction (points out of 10)"))
    for g, row in hidden.iterrows():
        st.caption(f"Not shown: {g} ({row['n_not_late']} not late / {row['n_late']} late, fewer than {MIN_N} in a group).")

# ---------------------------------------------------------------------------
# The lever: which context problems
# ---------------------------------------------------------------------------
with lever:
    top = logic.context_problems_by_group(selection, top=6)
    n_groups = top.attrs["n_groups"]
    if min(n_groups.values()) < MIN_N:
        st.warning(f"Fewer than {MIN_N} respondents in a context group answered the problems question. Widen the scope.")
    else:
        pairs = top[logic.CONTEXT_GROUPS].rename(columns={g: f"{g} (n = {n_groups[g]})" for g in logic.CONTEXT_GROUPS})
        show(charts.dot_plot(pairs, list(pairs.columns),
                             "The context problems most over-cited by respondents who discover context late",
                             caption(top.attrs["n_answered"], "answered both questions · select all that apply · "
                                     "the 6 problems with the largest gap"),
                             fmt="{:.0%}", xlabel="Share of the group citing the problem", xlim=(0, 1)))

# ---------------------------------------------------------------------------
# Time and learning: descriptive views
# ---------------------------------------------------------------------------
with time_tab:
    bands = logic.hours_bands(selection)
    if bands.attrs["n_answered"] < MIN_N:
        st.warning(f"Fewer than {MIN_N} respondents answered the hours question. Widen the scope.")
    else:
        show(charts.barh_shares(bands, "Hours per week spent looking for information",
                                caption(bands.attrs["n_answered"], "respondents who answered the question")))
    sources = logic.learning_sources(selection).head(8)
    if sources.attrs["n_answered"] < MIN_N:
        st.warning(f"Fewer than {MIN_N} respondents answered the learning question. Widen the scope.")
    else:
        show(charts.barh_shares(sources, "How respondents learned to code in the past year",
                                caption(sources.attrs["n_answered"], "those who learned something new · select all "
                                        "that apply: shares do not add up to 100%"),
                                highlight=["Colleague or on-the-job training"]))

# ---------------------------------------------------------------------------
# Data behind the figures
# ---------------------------------------------------------------------------
with data_tab:
    st.write("Satisfaction by frequency of late context")
    st.dataframe(ctx_table.style.format({"mean": "{:.2f}", "median": "{:.0f}", "low_share": "{:.0%}"}))
    st.write("Gap within every segment (both groups must reach MIN_N for the gap to be shown)")
    st.dataframe(logic.context_gap_all_segments(selection).style.format(
        {"mean_not_late": "{:.2f}", "mean_late": "{:.2f}", "gap": "{:+.2f}"}))
    st.write("Calculation variants")
    st.dataframe(logic.context_gap_variants(selection).style.format({"gap": "{:+.2f}"}))
