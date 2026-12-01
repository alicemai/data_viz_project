# Technical architecture

The first document the jury reads. It follows the data from the raw file to each figure.

## Overview

```mermaid
flowchart LR
    subgraph CORE["Common core, built together (main)"]
        D["Data<br/>2026 survey<br/>(+ 2025, optional)<br/><i>src/data.py</i>"] --> L["Loading<br/>cached, @st.cache_data<br/><i>src/app_utils.py</i>"]
        L --> P["Population<br/>defined, harmonised if 2025<br/><i>src/population.py</i>"]
        P --> S["Shared logic<br/>no Streamlit inside<br/><i>src/logic/common.py - src/charts.py</i>"]
        SS["Session data: filters and choices kept in st.session_state<br/><i>src/app_utils.py</i>"]
    end
    CORE --> M["Main dashboard<br/>the message for the sponsor<br/><i>app.py</i>"]
    M --> A1["Axis 1<br/>Who are the developers<br/><i>pages/1_…</i>"]
    M --> A2["Axis 2<br/>Work conditions<br/><i>pages/2_…</i>"]
    M --> A3["Axis 3<br/>Satisfaction<br/><i>pages/3_…</i>"]
    M --> A4["Axis 4<br/>What helps, what hinders<br/><i>pages/4_…</i>"]
    M --> A5["Axis 5<br/>Information and learning<br/><i>pages/5_…</i>"]
```

Each figure shows its population. Each axis is a Streamlit page, carried by one member on the branch `axis-N`.
Until an axis is merged into `main`, the dashboard shows it as *coming soon*: `main` always runs.

## Files

```
app.py                         main dashboard (message, KPIs, links to the axes)
pages/
  1_Axis_1_Profiles.py         axis 1 - views and filters
  2_Axis_2_Work_conditions.py  axis 2
  3_Axis_3_Satisfaction.py     axis 3
  4_Axis_4_Ease_and_difficulty.py  axis 4
  5_Axis_5_Information.py      axis 5
src/
  data.py                      download, checksum, read the CSV          (no Streamlit)
  population.py                population, derived columns, harmonisation (no Streamlit)
  charts.py                    figures with population caption           (no Streamlit)
  logic/
    common.py                  share_table, mean_by, crosstab_shares     (no Streamlit)
    dashboard.py               indicators of the main dashboard          (no Streamlit)
    axis1_profiles.py … axis5_information.py   one module per axis       (no Streamlit)
  app_utils.py                 the ONLY Streamlit module of src/: cache, session data, captions
scripts/download_data.py       download the data from the command line
notebooks/
  00_common_core.ipynb         framing, population, harmonisation
  axis_1_… to axis_5_….ipynb   one notebook per axis: exploration → logic → views → screen
docs/                          this file, HARMONISATION.md
```

## Main features and the code that carries them

| Feature | Files | Functions |
|---|---|---|
| Download and check the data | `src/data.py`, `scripts/download_data.py` | `fetch`, `load_survey`, `load_schema` |
| Load once per server | `src/app_utils.py` | `load_2026`, `load_2025`, `get_population` (`@st.cache_data`) |
| Define the population | `src/population.py` | `build_population`, `exclusion_chain`, `add_derived_columns` |
| Show the population everywhere | `src/population.py`, `src/app_utils.py`, `src/charts.py` | `describe_population`, `population_banner`, `caption_for`, `add_caption` |
| Shared filters across pages | `src/app_utils.py` | `shared_filters`, `init_session` |
| Hide small groups | `src/population.py`, `src/logic/common.py`, `src/charts.py` | `MIN_N`, `mean_by` (`enough_n`), hatched bars |
| Harmonise 2025 | `src/population.py` | `harmonise_2025`, `harmonise_icorpm` |
| Main dashboard | `app.py`, `src/logic/dashboard.py` | `satisfaction_summary`, `esn_vs_others`, `satisfaction_by_context` |
| Axis 1 - profiles | `src/logic/axis1_profiles.py`, `pages/1_…` | `top_roles`, `experience_distribution`, `satisfaction_by_profile` |
| Axis 2 - conditions | `src/logic/axis2_conditions.py`, `pages/2_…` | `setting_distribution`, `esn_share`, `setting_esn_vs_others` |
| Axis 3 - satisfaction | `src/logic/axis3_satisfaction.py`, `pages/3_…` | `satisfaction_by`, `esn_vs_others`, `compare_years` |
| Axis 4 - ease and difficulty | `src/logic/axis4_ease_difficulty.py`, `pages/4_…` | `difficulty_factors`, `difficulty_low_vs_high`, `ai_role` |
| Axis 5 - information | `src/logic/axis5_information.py`, `pages/5_…` | `satisfaction_by_context`, `context_problems`, `hours_looking_for_information` |

## Data flow

```
GitHub archive (StackExchange/Survey)
  └─ src.data.fetch()                 → data/so_2026_results.csv (checksum checked, never committed)
      └─ src.data.load_survey()       → DataFrame, only the columns in COLUMNS_2026
          └─ src.population.build_population(scope, employment)
                                      → France / Europe / World - employed or freelance - JobSat answered
                                      → + derived columns: setting, org_size, experience, is_esn, low_sat
              └─ src.logic.axisN.*()  → tables with their count (n) and n_answered
                  └─ src.charts.*()   → matplotlib figure, title that claims, population caption
                      └─ pages/N_*.py → st.pyplot, st.metric, population banner
```

## What is cached, what is kept in the session

| | Where | What | Why |
|---|---|---|---|
| Cache (`@st.cache_data`) | `load_2026`, `load_2025` | the raw survey, selected columns | a 120 MB CSV is read once per server |
| Cache (`@st.cache_data`) | `get_population(year, scope, employment)` | one population per combination | changing page does not recompute it |
| Session (`st.session_state`) | `scope`, `employment` | the shared filters of the sidebar | kept when the reader changes page |
| Session (`st.session_state`) | `axis1_profile`, `axis2_view`, `axis3_group`, `axis3_compare`, `axis4_kind`, `axis5_view` | the choices of each axis | each axis keeps its own state |

## Rules shared by every axis

- The analysis is separated from the interface: no `import streamlit` outside `app.py`, `pages/` and `src/app_utils.py`.
- Every figure carries a caption built by `describe_population`: survey and year, scope, employment, n, self-selection.
- A group of fewer than `MIN_N = 30` respondents is hatched or hidden, and never commented as a result.
- Every comparison with 2025 goes through `harmonise_2025` (see `HARMONISATION.md`).
