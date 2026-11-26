# Developers at work in France: a Stack Overflow 2026 analytics app

Final project, ECE Data Visualisation. Group of five.

**Sponsor:** the HR director of a French IT services company (ESN) of 3,000 people.
**Question:** what makes developers satisfied at work, and what should an ESN act on first to retain them?
**Message of the main dashboard:** *provisional, to be confirmed by the five axes.*

## Run the app from a fresh clone

```bash
git clone https://github.com/<owner>/<repo>.git
cd <repo>
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/download_data.py --with-2025
streamlit run app.py
```

The data are never committed: `scripts/download_data.py` downloads them from the official Stack Overflow archive
(github.com/StackExchange/Survey) into `data/` and checks their checksum.

## Architecture

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md): features, files and functions, data flow, cache and session data.
2025 ↔ 2026 comparisons: [`docs/HARMONISATION.md`](docs/HARMONISATION.md).

## The five axes

| Axis | Owner | Branch | Notebook | Logic | Page |
|---|---|---|---|---|---|
| 1 · Who are the developers | ... | `axis-1` | `notebooks/axis_1_profiles.ipynb` | `src/logic/axis1_profiles.py` | `pages/1_Axis_1_Profiles.py` |
| 2 · Work conditions | ... | `axis-2` | `notebooks/axis_2_conditions.ipynb` | `src/logic/axis2_conditions.py` | `pages/2_Axis_2_Work_conditions.py` |
| 3 · Satisfaction | ... | `axis-3` | `notebooks/axis_3_satisfaction.ipynb` | `src/logic/axis3_satisfaction.py` | `pages/3_Axis_3_Satisfaction.py` |
| 4 · What helps, what hinders | ... | `axis-4` | `notebooks/axis_4_ease_difficulty.ipynb` | `src/logic/axis4_ease_difficulty.py` | `pages/4_Axis_4_Ease_and_difficulty.py` |
| 5 · Information and learning | ... | `axis-5` | `notebooks/axis_5_information.ipynb` | `src/logic/axis5_information.py` | `pages/5_Axis_5_Information.py` |

## Working with Git

- The common core (`src/data.py`, `src/population.py`, `src/logic/common.py`, `src/charts.py`, `src/app_utils.py`,
  `app.py`, `docs/`, `notebooks/00_common_core.ipynb`) is built together on `main`.
- Each axis lives on its own branch, carried by one member, then is merged into `main` through a pull request:

```bash
git switch main && git pull
git switch -c axis-3
# work on notebooks/axis_3_…, src/logic/axis3_…, pages/3_…
git add notebooks/axis_3_satisfaction.ipynb src/logic/axis3_satisfaction.py pages/3_Axis_3_Satisfaction.py
git commit -m "Axis 3: satisfaction by work setting"
git push -u origin axis-3
```

## Data

Stack Overflow Developer Survey 2026 and 2025, ODbL licence. Respondents selected themselves: the shares shown
in the app describe the respondents, not all developers.
