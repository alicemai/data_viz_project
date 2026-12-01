# Technical architecture

The first document the jury reads. It follows the data from the raw file to each figure: the main features, the
files and functions that carry them, the flow of the data, and what is cached or kept in the session data.

## Overview

```mermaid
flowchart LR
    subgraph CORE["Common core, built together (main)"]
        D["Data<br/>2026 survey<br/>(+ 2025, optional)<br/><i>src/data.py</i>"] --> L["Loading<br/>cached, @st.cache_data<br/><i>src/app_utils.py</i>"]
        L --> P["Population<br/>defined, harmonised if 2025 is used<br/><i>src/population.py</i>"]
        P --> S["Shared logic<br/>no Streamlit inside<br/><i>src/logic/, src/charts.py</i>"]
        SS["Session data: filters and choices kept in st.session_state<br/><i>src/app_utils.py</i>"]
    end
    CORE --> M["Main dashboard<br/>the message for the sponsor<br/><i>app.py</i>"]
    M --> A1["Axis 1<br/>Who are the developers<br/><i>pages/Axis_1_Profiles.py</i>"]
    M --> A2["Axis 2<br/>Work conditions<br/><i>pages/Axis_2_Work_conditions.py</i>"]
    M --> A3["Axis 3<br/>Satisfaction<br/><i>pages/Axis_3_Satisfaction.py</i>"]
    M --> A4["Axis 4<br/>What helps, what hinders<br/><i>pages/Axis_4_Ease_and_difficulty.py</i>"]
    M --> A5["Axis 5<br/>Information and learning<br/><i>pages/Axis_5_Information.py</i>"]
```

Each figure shows its population. Each axis is a Streamlit page with its own filters and views, carried by one
member on the branch `axis-N`. Until an axis is merged into `main`, the dashboard shows it as *coming soon*, so
`main` always runs.

## Files

```
app.py                              main dashboard: message, key figures, links to the axes
.streamlit/config.toml              theme of the app (same accent colour as src/charts.py)
pages/
  Axis_1_Profiles.py                axis 1: who are the developers
  Axis_2_Work_conditions.py         axis 2: work conditions
  Axis_3_Satisfaction.py            axis 3: satisfaction
  Axis_4_Ease_and_difficulty.py     axis 4: what helps, what hinders
  Axis_5_Information.py             axis 5: information and learning
src/
  data.py                           download, checksum, read the CSV           (no Streamlit)
  population.py                     population, derived columns, harmonisation (no Streamlit)
  charts.py                         figures with a population caption          (no Streamlit)
  logic/
    common.py                       share_table, mean_by, crosstab_shares      (no Streamlit)
    dashboard.py                    indicators of the main dashboard           (no Streamlit)
    axis1_profiles.py ... axis5_information.py   one module per axis          (no Streamlit)
  app_utils.py                      the ONLY Streamlit module of src/: cache, session data, captions
scripts/download_data.py            download the data from the command line
notebooks/
  00_common_core.ipynb              framing, population, harmonisation
  axis_1_profiles.ipynb ... axis_5_information.ipynb   one notebook per axis: exploration, logic, views, screen
docs/ARCHITECTURE.md                this file
```

## Main features and the code that carries them

| Feature | Files | Functions |
|---|---|---|
| Download and check the data | `src/data.py`, `scripts/download_data.py` | `fetch`, `load_survey`, `load_schema` |
| Load once per server | `src/app_utils.py` | `load_2026`, `load_2025`, `get_population` (`@st.cache_data`) |
| Define the population | `src/population.py` | `build_population`, `exclusion_chain`, `add_derived_columns` |
| Harmonise 2025 with 2026 | `src/population.py` | `harmonise_2025`, `harmonise_icorpm` |
| Shared filters across pages | `src/app_utils.py` | `shared_filters`, `init_session`, `reset_filters` |
| Show the population everywhere | `src/population.py`, `src/app_utils.py`, `src/charts.py` | `describe_population`, `population_banner`, `caption_for`, `add_caption` |
| Small groups (fewer than `MIN_N` respondents) | `src/population.py`, `src/logic/common.py`, `src/charts.py`, `src/app_utils.py` | `MIN_N`, `mean_by` (`enough_n`), `hatch_small` and `with_small_n_note` used by every bar chart, `small_n_warning`, `stop_if_too_few` |
| Main dashboard | `app.py`, `src/logic/dashboard.py` | `satisfaction_summary`, `esn_vs_others`, `satisfaction_by_context` |
| Axis 1: profiles | `src/logic/axis1_profiles.py`, `pages/Axis_1_Profiles.py` | `top_roles`, `experience_distribution`, `satisfaction_by_profile` |
| Axis 2: work conditions | `src/logic/axis2_conditions.py`, `pages/Axis_2_Work_conditions.py` | `setting_distribution`, `esn_share`, `setting_esn_vs_others` |
| Axis 3: satisfaction | `src/logic/axis3_satisfaction.py`, `pages/Axis_3_Satisfaction.py` | `satisfaction_by`, `esn_vs_others`, `compare_years` |
| Axis 4: ease and difficulty | `src/logic/axis4_ease_difficulty.py`, `pages/Axis_4_Ease_and_difficulty.py` | `difficulty_factors`, `difficulty_low_vs_high`, `ai_role` |
| Axis 5: information and learning | `src/logic/axis5_information.py`, `pages/Axis_5_Information.py` | `select_industry`, `satisfaction_by_late_context`, `context_gap`, `context_gap_by_segment`, `context_problems_by_group`, `hours_bands`, `learning_sources` |

## Data flow

```
GitHub archive (StackExchange/Survey)
  └─ src.data.fetch()                     → data/so_2026_results.csv (checksum checked, never committed)
      └─ src.data.load_survey()           → DataFrame, only the columns in COLUMNS_2026
          │                                 (2025: COLUMNS_2025, then harmonise_2025)
          └─ src.app_utils.load_2026()    → cached once per server (@st.cache_data)
              └─ src.app_utils.get_population(year, scope, employment)
                  └─ src.population.build_population()
                                          → France, Europe or World; employed or freelance; JobSat answered
                                          → derived columns: setting, org_size, experience, is_esn, low_sat
                  └─ src.logic.axisN.*()  → tables with their count (n) and n_answered
                      └─ src.charts.*()   → matplotlib figure, title that claims, population caption
                          └─ app.py, pages/Axis_N_*.py
                                          → st.pyplot (show_figure), st.metric, population banner
```

The notebooks call the same functions, without the cache: `load_survey`, then `build_population`, then
`src.logic`, then `src.charts`.

## What is cached, what is kept in the session

| | Where | What | Why |
|---|---|---|---|
| Cache (`@st.cache_data`) | `load_2026`, `load_2025` | the raw survey, selected columns (2025 harmonised) | a 120 MB CSV is read once per server |
| Cache (`@st.cache_data`) | `get_population(year, scope, employment)` | one population per combination | changing page or filter back does not recompute it |
| Session (`st.session_state`) | `scope`, `employment`, `filters_version` | the shared filters of the sidebar, and the counter used by the reset button | kept when the reader changes page |
| Session (`st.session_state`) | `axis1_profile`, `axis2_view`, `axis3_group`, `axis3_compare`, `axis4_kind`, `axis5_industry`, `axis5_segment` | the choices of each axis | each axis keeps its own state |

## Rules shared by every axis

- The analysis is separated from the interface: no `import streamlit` outside `app.py`, `pages/` and
  `src/app_utils.py`.
- Every figure carries a caption built by `describe_population`: survey and year, scope, employment, n,
  self-selection.
- A bar computed on fewer than `MIN_N = 30` respondents is drawn hatched by `src/charts.py` (`hatch_small`, in
  `bars_by_group`, `barh_shares`, `stacked_shares` and `small_multiples_shares`), the caption says so, and it is
  never commented as a result. A whole selection under `MIN_N` shows a warning and stops the page (`st.warning`, `st.stop`).
- Every comparison with 2025 goes through `harmonise_2025` in `src/population.py`. `Industry` is not comparable
  between the two years, so there is no ESN comparison between years.
