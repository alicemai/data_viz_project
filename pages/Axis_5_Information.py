"""Axis 5: information, context and learning. The Streamlit page.

Interface only: every number comes from src/ (population, logic, charts). The data are loaded and cached
by src/app_utils.py, and the shared filters (scope, employment) come from its sidebar, like every page.
Run the app from the project root:
    streamlit run app.py
"""
import streamlit as st

from src import charts
from src.app_utils import caption_for, get_population, shared_filters, show_figure
from src.logic import axis5_information as logic
from src.population import MIN_N

st.set_page_config(page_title="Axis 5: Information and context", layout="wide")

# ---------------------------------------------------------------------------
# Filters: the shared ones (scope, employment) come from src/app_utils.py and are kept in
# st.session_state across pages; the industry is a choice of this page only (ch. V)
# ---------------------------------------------------------------------------
scope, employment = shared_filters()
st.session_state.setdefault("axis5_industry", logic.INDUSTRY_CHOICES[0])
with st.sidebar:
    industry = st.radio("Industry", logic.INDUSTRY_CHOICES, key="axis5_industry",
                        help="ESN = 'IT services, consulting, systems integration, or managed services'.")

pop = get_population(2026, scope, employment)
selection = logic.select_industry(pop, industry)
show = show_figure


def caption(n, note=None):
    """Who, which year, how many respondents: under every figure, with the industry when one is chosen."""
    notes = [f"industry: {industry}"] if industry != logic.INDUSTRY_CHOICES[0] else []
    if note is not None:
        notes.append(note)
    return caption_for(n, note="; ".join(notes) if notes else None)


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
    st.title("Axis 5: information, context and satisfaction")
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
          f"{hours['median']:.0f} h" if hours["n"] >= MIN_N else f"n < {MIN_N}", help=f"n = {hours['n']} who answered.")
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
    enough = ctx_table[ctx_table["enough_n"]]
    title = ("The more often context comes too late, the lower the satisfaction"
             if len(enough) > 1 and enough["mean"].is_monotonic_decreasing
             else "Mean satisfaction by frequency of late context")
    show(charts.bars_by_group(ctx_table, title, caption(ctx_table.attrs["n_answered"], "respondents who gave a frequency"),
                              highlight=logic.CONTEXT_LATE))

    dist = logic.satisfaction_distribution_by_context(selection)
    panels = {f"{g} (n = {dist.loc[g, 'n']})": dist.loc[g, list(range(11))] for g in logic.CONTEXT_GROUPS}
    show(charts.small_multiples_shares(
        panels, f"Scores of 5 or less: {low[logic.NOT_LATE]:.0%} without late context, {low[logic.LATE]:.0%} with it",
        caption(dist.attrs["n_answered"], "share of each score within the group - low = 5 or less"),
        xlabel="Job satisfaction (0-10)", counts=[dist.loc[g, "n"] for g in logic.CONTEXT_GROUPS]))

# ---------------------------------------------------------------------------
# The nuance: the gap within the segments chosen by the reader
# ---------------------------------------------------------------------------
with segments_tab:
    segment = st.radio("Segment", list(logic.SEGMENTS), format_func=logic.SEGMENTS.get, horizontal=True,
                       key="axis5_segment")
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
                                     "often) - n = not late / late"),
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
                             caption(top.attrs["n_answered"], "answered both questions - select all that apply - "
                                     "the 6 problems with the largest gap"),
                             fmt="{:.0%}", xlabel="Share of the group citing the problem", xlim=(0, 1)))

# ---------------------------------------------------------------------------
# Time and learning: descriptive views
# ---------------------------------------------------------------------------
with time_tab:
    bands = logic.hours_bands(selection)
    if bands.attrs["n_answered"] < MIN_N:
        st.warning(f"Fewer than {MIN_N} respondents answered the hours question: the bars are hatched. Widen the scope.")
    show(charts.barh_shares(bands, "Hours per week spent looking for information",
                            caption(bands.attrs["n_answered"], "respondents who answered the question")))
    sources = logic.learning_sources(selection).head(8)
    if sources.attrs["n_answered"] < MIN_N:
        st.warning(f"Fewer than {MIN_N} respondents answered the learning question: the bars are hatched. Widen the scope.")
    show(charts.barh_shares(sources, "How respondents learned to code in the past year",
                            caption(sources.attrs["n_answered"], "those who learned something new; select all "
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
