"""Figures shared by the notebooks and the app. Matplotlib only, no Streamlit inside.

The five gestures of the course are built in: a title that claims (passed by the caller),
grey for context and one colour for the message, direct values, decluttering, and a caption
with the population.
"""
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

from src.population import MIN_N

GREY = "#B8BCC4"
ACCENT = "#C2410C"
INK = "#1F2937"
SMALL_N_NOTE = f"hatched: fewer than {MIN_N} respondents, not a result"


def declutter(ax):
    """Remove the borders and ticks that carry no information."""
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(left=False)
    ax.grid(False)


def add_caption(fig, caption):
    """Source and population line under the figure."""
    fig.text(0.01, -0.02, caption, fontsize=8, color="#666666", ha="left", va="top", wrap=True)


def hatch_small(bars, counts):
    """Hatch every bar computed on fewer than MIN_N respondents. Returns True when at least one is hatched."""
    small = False
    for bar, n in zip(bars, counts):
        if n < MIN_N:
            bar.set_hatch("//")
            bar.set_alpha(0.5)
            small = True
    return small


def with_small_n_note(caption, small):
    """Add the meaning of the hatching to the caption, once, when a bar is hatched."""
    return f"{caption}; {SMALL_N_NOTE}" if small and "hatched" not in caption else caption


def barh_shares(table, title, caption, highlight=None, value="share", fmt="{:.0%}", xlabel="Share of respondents"):
    """Horizontal bars of a share_table / mean_by result, with direct values and n on each bar."""
    data = table.iloc[::-1]
    labels = [str(i) for i in data.index]
    colours = [ACCENT if (highlight is not None and str(i) in highlight) else GREY for i in data.index]
    fig, ax = plt.subplots(figsize=(9, 0.42 * len(data) + 1.4), layout="constrained")
    bars = ax.barh(labels, data[value].to_numpy(), color=colours)
    # The base of a bar: its own group for a mean or a share within the group, all who answered for a share table
    if "enough_n" in data:
        bases = [MIN_N if ok else 0 for ok in data["enough_n"]]
    elif value == "share" and "n_answered" in table.attrs:
        bases = [table.attrs["n_answered"]] * len(data)
    else:
        bases = data["n"]
    small = hatch_small(bars, bases)
    ax.bar_label(bars, labels=[f"{fmt.format(v)}  (n = {n})" for v, n in zip(data[value], data["n"])],
                 padding=3, fontsize=8)
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color=INK)
    ax.set(xlabel=xlabel, xlim=(0, data[value].max() * 1.35))
    if "%" in fmt:
        ax.xaxis.set_major_formatter(PercentFormatter(1.0))
    declutter(ax)
    add_caption(fig, with_small_n_note(caption, small))
    return fig


def bars_by_group(table, title, caption, value="mean", highlight=None, ylabel="Mean satisfaction (0-10)", ylim=(0, 10), fmt="{:.1f}"):
    """Vertical bars of a mean_by result; groups below MIN_N are drawn hatched."""
    labels = [str(i) for i in table.index]
    colours = [ACCENT if (highlight is not None and str(i) in highlight) else GREY for i in table.index]
    fig, ax = plt.subplots(figsize=(9, 4), layout="constrained")
    bars = ax.bar(labels, table[value].to_numpy(), color=colours)
    bases = [MIN_N if ok else 0 for ok in table["enough_n"]] if "enough_n" in table else table["n"]
    small = hatch_small(bars, bases)
    ax.bar_label(bars, labels=[f"{fmt.format(v)}\n(n = {n})" for v, n in zip(table[value], table["n"])],
                 padding=3, fontsize=8)
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color=INK)
    ax.set(ylabel=ylabel, ylim=ylim)
    ax.tick_params(axis="x", labelsize=8)
    declutter(ax)
    add_caption(fig, with_small_n_note(caption, small))
    return fig


def histogram(series, title, caption, bins=20, xlabel="", clip=None, colour=GREY):
    """Distribution of a numeric column."""
    data = series.dropna()
    if clip is not None:
        data = data.clip(upper=clip)
    fig, ax = plt.subplots(figsize=(9, 3.6), layout="constrained")
    ax.hist(data, bins=bins, color=colour)
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color=INK)
    ax.set(xlabel=xlabel, ylabel="Respondents")
    declutter(ax)
    add_caption(fig, caption)
    return fig


def stacked_shares(table, title, caption, colours=None):
    """100% stacked horizontal bars of a crosstab_shares result (one bar per row group)."""
    data = table.drop(columns="n").iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 0.5 * len(data) + 1.8), layout="constrained")
    left = None
    small = False
    palette = colours or ["#1F4E79", "#4F81BD", "#B8BCC4", "#F4B183", "#C2410C", "#7F3F00", "#888888"]
    for k, col in enumerate(data.columns):
        vals = data[col].to_numpy()
        bars = ax.barh([f"{i} (n = {n})" for i, n in zip(data.index, table["n"].iloc[::-1])], vals,
                       left=left, color=palette[k % len(palette)], label=str(col))
        small = hatch_small(bars, table["n"].iloc[::-1]) or small
        left = vals if left is None else left + vals
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color=INK)
    ax.set(xlabel="Share of respondents in the group", xlim=(0, 1))
    ax.xaxis.set_major_formatter(PercentFormatter(1.0))
    ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), fontsize=8, frameon=False)
    declutter(ax)
    add_caption(fig, with_small_n_note(caption, small))
    return fig


def dot_plot(table, columns, title, caption, colours=None, reference=None, reference_label=None,
             fmt="{:.1f}", xlabel="", xlim=None):
    """One row per group, one dot per column (e.g. a gap, or two shares to compare), values written next to the dots.

    `reference` draws a coloured vertical line (e.g. the overall gap). The caller passes only the rows
    with enough respondents, and puts the counts in the row labels (index).
    """
    data = table.iloc[::-1]
    labels = [str(i) for i in data.index]
    palette = colours or ([GREY] if len(columns) == 1 else [GREY, ACCENT])
    fig, ax = plt.subplots(figsize=(9, 0.45 * len(data) + 1.6), layout="constrained")
    if len(columns) == 2:
        ax.hlines(labels, data[columns[0]], data[columns[1]], color="#DDDDDD", linewidth=2, zorder=1)
    for col, colour in zip(columns, palette):
        ax.scatter(data[col], labels, color=colour, s=55, zorder=3, label=str(col))
        for y, v in zip(labels, data[col]):
            ax.annotate(fmt.format(v), (v, y), textcoords="offset points", xytext=(0, 7), ha="center",
                        fontsize=8, color=colour if colour != GREY else "#555555")
    if reference is not None:
        ax.axvline(reference, color=ACCENT, linewidth=1.5, zorder=2)
        if reference_label:
            ax.annotate(reference_label, xy=(reference, 0), xycoords=("data", "axes fraction"), xytext=(6, 4),
                        textcoords="offset points", color=ACCENT, fontsize=9)
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color=INK)
    ax.set(xlabel=xlabel)
    if xlim is not None:
        ax.set_xlim(*xlim)
    if "%" in fmt:
        ax.xaxis.set_major_formatter(PercentFormatter(1.0))
    if len(columns) > 1:
        ax.legend(loc="lower right", fontsize=8, frameon=False)
    declutter(ax)
    add_caption(fig, caption)
    return fig


def small_multiples_shares(groups, title, caption, colours=None, xlabel="", ylabel="Share of the group", counts=None):
    """Side-by-side bars of value shares, one panel per group, on a common vertical scale (sharey=True).

    `groups` maps a panel title (with its n) to a Series of shares indexed by the values, in order.
    `counts` gives the number of respondents of each panel: a panel under MIN_N is drawn hatched.
    """
    palette = colours or [GREY, ACCENT]
    small = False
    fig, axes = plt.subplots(1, len(groups), figsize=(5 * len(groups), 3.6), layout="constrained", sharey=True)
    for k, (ax, (name, shares)) in enumerate(zip(axes, groups.items())):
        bars = ax.bar([str(i) for i in shares.index], shares.to_numpy(), color=palette[k % len(palette)])
        if counts is not None:
            small = hatch_small(bars, [counts[k]] * len(bars)) or small
        ax.set_title(name, loc="left", fontsize=10, color=INK)
        ax.set(xlabel=xlabel)
        ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
        declutter(ax)
    axes[0].set(ylabel=ylabel)
    fig.suptitle(title, x=0.01, ha="left", fontsize=12, fontweight="bold", color=INK)
    add_caption(fig, with_small_n_note(caption, small))
    return fig
