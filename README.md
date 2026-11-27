# Developers at work in France: a Stack Overflow 2026 analytics app

Final project, ECE Data Visualisation. Group of five.

**Sponsor:** the HR director of a French IT services company (ESN) of 3,000 people.
**Question:** what makes developers satisfied at work, and what should an ESN act on first to retain them?
**Message of the main dashboard:** *provisional, to be confirmed by the five axes.*

## Current state of the repository

| Part | Status |
|---|---|
| Common core: `src/data.py`, `src/population.py`, `src/logic/common.py`, `src/charts.py`, `notebooks/00_common_core.ipynb` | done |
| Axis 2 · Work conditions: `notebooks/axis_2_conditions.ipynb`, `src/logic/axis2_conditions.py` | notebook and logic done, page to do |
| Axes 1, 3, 4, 5 | to do |
| Streamlit app: `app.py`, `pages/`, `src/app_utils.py` | to do |
| Documentation: `docs/ARCHITECTURE.md`, `docs/HARMONISATION.md` | to do |

Until `app.py` exists, the results are reproduced by running the notebooks (see below).

## Reproduce the results from a fresh clone

### 1 · Requirements

- **Python 3.11 or later** (developed and tested with Python 3.14.4).
- Git, and an internet connection for the first data download (about 265 MB).
- About 1.5 GB of free RAM to load the two survey editions.

### 2 · Install

```bash
git clone https://github.com/alicemai/data_viz_project.git
cd data_viz_project
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Versions used to produce the committed results (`pip freeze`), in case a newer release changes a behaviour:

| Package | Version |
|---|---|
| pandas | 3.1.1 |
| numpy | 2.5.5 |
| matplotlib | 3.11.2 |
| streamlit | 1.67.0 |
| jupyter | 1.1.1 |
| ipykernel | 7.4.0 |

To install exactly these versions:
`pip install pandas==3.1.1 numpy==2.5.5 matplotlib==3.11.2 streamlit==1.67.0 jupyter==1.1.1 ipykernel==7.4.0`.

### 3 · Download the data

```bash
python scripts/download_data.py --with-2025
```

The data are **never committed** (`data/` is in `.gitignore`). The script downloads the survey answers and
schemas of 2026 and 2025 from the official Stack Overflow archive
([github.com/StackExchange/Survey](https://github.com/StackExchange/Survey)) into `data/`, then checks the
**SHA-256 checksum** of each file against the values written in `src/data.py` (`FILES`). A file that does not
match is deleted and the script stops: everyone in the group therefore works on byte-identical data.

| Local file | Archive path | Size |
|---|---|---|
| `data/so_2026_results.csv` | `2026/survey_results_public.csv` | 122 MB |
| `data/so_2026_schema.csv` | `2026/survey_results_schema.csv` | small |
| `data/so_2025_results.csv` | `2025/results.csv` | 141 MB |
| `data/so_2025_schema.csv` | `2025/schema.csv` | small |

`--with-2025` is required: the common core notebook and axis 2 compare 2025 with 2026. Files already present are
not downloaded again, only checked. The notebooks also call the same check (`load_survey` → `fetch`), so a missing
file is downloaded on first use.

### 4 · Run the notebooks

Register the virtual environment as a Jupyter kernel once, then open Jupyter from the project root:

```bash
python -m ipykernel install --user --name dataviz-so --display-name "Python (dataviz-so)"
jupyter lab
```

Select the kernel **Python (dataviz-so)** and run each notebook from top to bottom (*Run → Restart Kernel and Run
All Cells*), in this order:

1. `notebooks/00_common_core.ipynb`: frame, data checks, population, 2025 ↔ 2026 harmonisation.
2. `notebooks/axis_2_conditions.ipynb`: axis 2, work conditions.

To re-run them without the interface, which is the check to do before every merge:

```bash
jupyter nbconvert --to notebook --execute --inplace notebooks/00_common_core.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/axis_2_conditions.ipynb
```

The notebooks find the project root by themselves (they work when started from the root or from `notebooks/`).
They write their outputs, never committed, into `outputs/`:

| Folder | Content |
|---|---|
| `outputs/core/` | common core outputs |
| `outputs/axis_N/` | `journal.csv` (exploration journal), `figure_*.png` (figures of the views), `evidence_axis_N.csv` (evidence table) |

The results are deterministic: no sampling and no random step, so the same data and the same code give the same
tables and figures.

### 5 · Run the app *(once `app.py` exists)*

```bash
streamlit run app.py
```

## Where the rules live

Every analysis choice is written once, in code, and reused by the notebooks and the app. Change the value there,
never filter the data by hand in a notebook.

| Rule | Where |
|---|---|
| Data sources, checksums, data folder | `src/data.py` (`REPOSITORY`, `FILES`, `DATA_DIR`) |
| Columns loaded from each edition | `src/population.py` (`COLUMNS_2026`, `COLUMNS_2025`) |
| Population: scope (France / Europe / World), employment, satisfaction answered | `src/population.py` (`build_population`, `exclusion_chain`) |
| Minimum count before a share is shown (`MIN_N = 30`) | `src/population.py` |
| Low satisfaction threshold (score ≤ 5 / 10), short labels, experience bands | `src/population.py` |
| 2025 → 2026 harmonisation (renamed columns, `ICorPM` regrouping, `Industry` dropped) | `src/population.py` (`harmonise_2025`, `harmonise_icorpm`) |
| Shared calculations, always returned with their count `n` | `src/logic/common.py` |
| Figures (colours, captions with population and `n`) | `src/charts.py` |

No module in `src/` imports Streamlit: the notebooks and the app use the same code.

## The five axes

| Axis | Owner | Branch | Notebook | Logic | Page |
|---|---|---|---|---|---|
| 1 · Who are the developers | ... | `axis-1` | `notebooks/axis_1_profiles.ipynb` | `src/logic/axis1_profiles.py` | `pages/1_Axis_1_Profiles.py` |
| 2 · Work conditions | ... | `axis-2` | `notebooks/axis_2_conditions.ipynb` | `src/logic/axis2_conditions.py` | `pages/2_Axis_2_Work_conditions.py` |
| 3 · Satisfaction | ... | `axis-3` | `notebooks/axis_3_satisfaction.ipynb` | `src/logic/axis3_satisfaction.py` | `pages/3_Axis_3_Satisfaction.py` |
| 4 · What helps, what hinders | ... | `axis-4` | `notebooks/axis_4_ease_difficulty.ipynb` | `src/logic/axis4_ease_difficulty.py` | `pages/4_Axis_4_Ease_and_difficulty.py` |
| 5 · Information and learning | ... | `axis-5` | `notebooks/axis_5_information.ipynb` | `src/logic/axis5_information.py` | `pages/5_Axis_5_Information.py` |

## Working with Git

- The common core (`src/data.py`, `src/population.py`, `src/logic/common.py`, `src/charts.py`,
  `notebooks/00_common_core.ipynb`, and later `src/app_utils.py`, `app.py`, `docs/`) is built together on `main`.
- Each axis lives on its own branch, carried by one member, then is merged into `main` through a pull request:

```bash
git switch main && git pull
git switch -c axis-3
# work on notebooks/axis_3_…, src/logic/axis3_…, pages/3_…
git add notebooks/axis_3_satisfaction.ipynb src/logic/axis3_satisfaction.py pages/3_Axis_3_Satisfaction.py
git commit -m "Axis 3: satisfaction by work setting"
git push -u origin axis-3
```

Before opening the pull request, check that the axis notebook runs from top to bottom on a fresh kernel
(`jupyter nbconvert --execute`, see above) and that any new package is added to `requirements.txt`.
Never commit `data/`, `outputs/` or `.venv/`.

## Data

Stack Overflow Developer Survey 2026 and 2025, ODbL licence. Respondents selected themselves: the shares shown
in the app describe the respondents, not all developers.
