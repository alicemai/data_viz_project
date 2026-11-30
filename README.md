# Developers at work in France: a Stack Overflow 2026 analytics app

Final project, ECE Data Visualisation. Group of five.

**Sponsor:** the HR director of a French IT services company (ESN) of 3,000 people.
**Question:** what makes developers satisfied at work, and what should an ESN act on first to retain them?
**Message of the main dashboard:** *provisional, to be confirmed by the five axes.*

## Current state of the repository

| Part | Status |
|---|---|
| Common core: `src/data.py`, `src/population.py`, `src/logic/common.py`, `src/charts.py`, `notebooks/00_common_core.ipynb` | done |
| Axes 1, 2, 3, 4, 5: notebooks, logic and Streamlit pages | files present; validation and integration in progress |
| Streamlit app: `app.py`, `pages/`, `src/app_utils.py` | app files present; integration in progress |
| Documentation: `docs/ARCHITECTURE.md`, `docs/HARMONISATION.md` | to do |

## Project structure

```text
data_viz_project/
├── .venv/                                      local virtual environment
├── README.md                                   project docs
├── requirements.txt                            Python dependencies
├── .gitignore                                  ignored files
├── app.py                                      Streamlit entry point
│
├── scripts/                                    command-line tools
│   └── download_data.py                        downloads survey data
│
├── src/                                        shared Python code
│   ├── __init__.py                             package initialisation
│   ├── app_utils.py                            shared Streamlit helpers
│   ├── data.py                                 download and load data
│   ├── population.py                           population rules
│   ├── charts.py                               shared figures
│   └── logic/                                  axis calculations
│       ├── __init__.py                         package initialisation
│       ├── common.py                           shared calculations
│       ├── dashboard.py                        dashboard indicators
│       ├── axis1_profiles.py                   axis 1 · profiles
│       ├── axis2_conditions.py                 axis 2 · work conditions
│       ├── axis3_satisfaction.py               axis 3 · satisfaction
│       ├── axis4_ease_difficulty.py            axis 4 · ease and difficulty
│       └── axis5_information.py                axis 5 · information
│
├── notebooks/                                  analysis notebooks
│   ├── 00_common_core.ipynb                    shared analysis
│   ├── axis-4.ipynb                            axis 4 · ease and difficulty
│   ├── axis_1_profiles.ipynb                   axis 1 · profiles
│   ├── axis_2_conditions.ipynb                 axis 2 · work conditions
│   ├── axis_3_satisfaction.ipynb               axis 3 · satisfaction
│   └── axis_5_information.ipynb                axis 5 · information
│
├── pages/                                      Streamlit pages
│   ├── Axis_1_Profiles.py                      axis 1 page
│   ├── Axis_2_Work_conditions.py               axis 2 page
│   ├── Axis_3_Satisfaction.py                  axis 3 page
│   ├── Axis_4_Ease_and_difficulty.py           axis 4 page
│   └── Axis_5_Information.py                   axis 5 page
│
├── data/                                       downloaded survey data
│   └── so_2026_results.csv                     2026 survey results
├── outputs/                                    notebook outputs
│   └── axis_1/                                 axis 1 outputs
│       ├── figure_1.png                        first figure
│       ├── figure_2.png                        second figure
│       └── journal.csv                         analysis journal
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
| 1 · Who are the developers | ... | `axis-1` | `notebooks/axis_1_profiles.ipynb` | `src/logic/axis1_profiles.py` | `pages/Axis_1_Profiles.py` |
| 2 · Work conditions | ... | `axis-2` | `notebooks/axis_2_conditions.ipynb` | `src/logic/axis2_conditions.py` | `pages/Axis_2_Work_conditions.py` |
| 3 · Satisfaction | ... | `axis-3` | `notebooks/axis_3_satisfaction.ipynb` | `src/logic/axis3_satisfaction.py` | `pages/Axis_3_Satisfaction.py` |
| 4 · What helps, what hinders | ... | `axis-4` | `notebooks/axis-4.ipynb` | `src/logic/axis4_ease_difficulty.py` | `pages/Axis_4_Ease_and_difficulty.py` |
| 5 · Information and learning | ... | `axis-5` | `notebooks/axis_5_information.ipynb` | `src/logic/axis5_information.py` | `pages/Axis_5_Information.py` |

## Working with Git

- The common core (`src/data.py`, `src/population.py`, `src/logic/common.py`, `src/charts.py`,
  `notebooks/00_common_core.ipynb`, and later `src/app_utils.py`, `app.py`, `docs/`) is built together on `main`.
- Each axis lives on its own branch, carried by one member, then is merged into `main` through a pull request:

```bash
git switch main && git pull
git switch -c axis-3
# work on notebooks/axis_3_…, src/logic/axis3_…, pages/3_…
git add notebooks/axis_3_satisfaction.ipynb src/logic/axis3_satisfaction.py pages/Axis_3_Satisfaction.py
git commit -m "Axis 3: satisfaction by work setting"
git push -u origin axis-3
```

Before opening the pull request, check that the axis notebook runs from top to bottom on a fresh kernel
(`jupyter nbconvert --execute`, see above) and that any new package is added to `requirements.txt`.
Never commit `data/`, `outputs/` or `.venv/`.

## Data

Stack Overflow Developer Survey 2026 and 2025, ODbL licence. Respondents selected themselves: the shares shown
in the app describe the respondents, not all developers.

## Reproduce the results from a fresh clone

### 1 · Set up your machine

You need **Python 3.11 or later**, **Git**, an internet connection for the first data download (about 265 MB) and
a few GB of free disk space. The project is developed on **Windows with WSL 2 (Ubuntu)**: that is the recommended
setup on Windows. macOS and Linux users can skip to step 1.2.

#### 1.1 · Windows: install WSL 2 and Ubuntu

WSL (Windows Subsystem for Linux) runs a real Ubuntu inside Windows, so every command of this README works as
written.

1. Open **PowerShell as administrator** (Start menu → type *PowerShell* → right click → *Run as administrator*)
   and run:

   ```powershell
   wsl --install
   ```

   This installs WSL 2 and Ubuntu. **Restart the computer** when asked.
2. After the restart, open **Ubuntu** from the Start menu. The first launch asks for a Linux **username and
   password** (independent from your Windows account; the password is asked by `sudo`, and nothing is displayed
   while you type it).
3. Check that the distribution runs on WSL **2**, from PowerShell:

   ```powershell
   wsl -l -v          # the VERSION column must show 2
   wsl --set-version Ubuntu 2   # only if it shows 1
   ```

From now on, **every command is typed in the Ubuntu terminal**, not in PowerShell.

> Work inside the Linux file system (`~/…`, i.e. `/home/<you>/…`), **not** under `/mnt/c/…`: files on the Windows
> disk are much slower to read from WSL (the data are 265 MB) and can get Windows line endings. From Windows, the
> Linux files are visible in the Explorer under `\\wsl$\Ubuntu\home\<you>`.

#### 1.2 · Install Python and Git

**Ubuntu / WSL / Debian:**

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git
python3 --version     # must print 3.11 or later
git --version
```

**macOS** (with [Homebrew](https://brew.sh)): `brew install python git`, then use `python3` below.

If `python3 --version` prints a version older than 3.11, install a newer one (Ubuntu:
`sudo apt install python3.12 python3.12-venv`, then use `python3.12` instead of `python3` in step 1.4).

Configure Git once, with the name and e-mail of your GitHub account:

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

Cloning the repository works without logging in. To **push** your branch, log in to GitHub once, for example with
the GitHub CLI: `sudo apt install -y gh` then `gh auth login` (choose *GitHub.com → HTTPS → Login with a web
browser*).

#### 1.3 · Clone the repository

```bash
mkdir -p ~/projets && cd ~/projets
git clone https://github.com/alicemai/data_viz_project.git
cd data_viz_project
```

#### 1.4 · Create the virtual environment (`.venv`)

The virtual environment keeps the project's packages apart from the system Python. It lives in the `.venv/`
folder of the project and is **never committed** (it is in `.gitignore`): each member creates their own.

```bash
python3 -m venv .venv               # create it, once
source .venv/bin/activate           # activate it
python -m pip install --upgrade pip
pip install -r requirements.txt     # pandas, numpy, matplotlib, streamlit, jupyter, ipykernel
```

Once activated, the prompt starts with `(.venv)` and `python` / `pip` are those of the project. Check the install:

```bash
python -c "import pandas, numpy, matplotlib, streamlit; print('Environment OK')"
```

Good habits:

- **Activate the environment in every new terminal**, from the project root: `source .venv/bin/activate`.
  Leave it with `deactivate`.
- When a member adds a package to `requirements.txt`, run `pip install -r requirements.txt` again after `git pull`.
- If the environment is broken, delete it and start step 1.4 again: `deactivate; rm -rf .venv`.

#### 1.5 · Editor: VS Code (optional, recommended)

1. On Windows, install [VS Code](https://code.visualstudio.com) and its **WSL** extension, then from the Ubuntu
   terminal, in the project folder, run `code .`: VS Code opens the project inside WSL.
2. Install the **Python** and **Jupyter** extensions (inside WSL: VS Code proposes it).
3. `Ctrl+Shift+P` → *Python: Select Interpreter* → choose `./.venv/bin/python`. In a notebook, click
   *Select Kernel* (top right) and choose the same `.venv`.

#### 1.6 · Without WSL: native Windows (fallback)

Install Python from [python.org](https://www.python.org/downloads/) (tick **Add python.exe to PATH**) and
[Git for Windows](https://git-scm.com/download/win), then in PowerShell:

```powershell
git clone https://github.com/alicemai/data_viz_project.git
cd data_viz_project
py -m venv .venv
.venv\Scripts\Activate.ps1          # if refused: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The other commands of this README are the same, with `\` instead of `/` in paths.

#### 1.7 · Common problems

| Message | Fix |
|---|---|
| `The virtual environment was not created successfully because ensurepip is not available` | `sudo apt install python3-venv` (or `python3.X-venv` for your version), then `rm -rf .venv` and step 1.4 again |
| `error: externally-managed-environment` | the `.venv` is not activated: `source .venv/bin/activate` |
| `python: command not found` | outside the `.venv`, Ubuntu only knows `python3`; activate the `.venv` |
| `ModuleNotFoundError: No module named 'src'` or `'pandas'` | activate the `.venv`, launch from the project root, and in Jupyter/VS Code select the `.venv` kernel |
| Very slow loading of the data | the project is under `/mnt/c/…`: clone it again under `~/` |
| `wsl --install` shows the help text only | WSL is already installed: run `wsl --install -d Ubuntu` |

### 2 · Download the data

```bash
python scripts/download_data.py --with-2025     # with the .venv activated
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

### 3 · Run the notebooks

With the `.venv` activated, register it as a Jupyter kernel once, then open Jupyter from the project root
(in WSL, open the `http://localhost:8888/lab?token=…` link it prints in your Windows browser):

```bash
python -m ipykernel install --user --name dataviz-so --display-name "Python (dataviz-so)"
jupyter lab
```

Select the kernel **Python (dataviz-so)** and run each notebook from top to bottom (*Run → Restart Kernel and Run
All Cells*), in this order:

1. `notebooks/00_common_core.ipynb`: frame, data checks, population, 2025 ↔ 2026 harmonisation.
2. `notebooks/axis_1_profiles.ipynb`: axis 1, developer profiles.
3. `notebooks/axis_2_conditions.ipynb`: axis 2, work conditions.
4. `notebooks/axis_3_satisfaction.ipynb`: axis 3, satisfaction.
5. `notebooks/axis-4.ipynb`: axis 4, ease and difficulty.
6. `notebooks/axis_5_information.ipynb`: axis 5, information and learning.

To re-run them without the interface, which is the check to do before every merge:

```bash
jupyter nbconvert --to notebook --execute --inplace notebooks/00_common_core.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/axis_1_profiles.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/axis_2_conditions.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/axis_3_satisfaction.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/axis-4.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/axis_5_information.ipynb
```

The notebooks find the project root by themselves (they work when started from the root or from `notebooks/`).
They write their outputs, never committed, into `outputs/`:

| Folder | Content |
|---|---|
| `outputs/core/` | common core outputs |
| `outputs/axis_N/` | `journal.csv` (exploration journal), `figure_*.png` (figures of the views), `evidence_axis_N.csv` (evidence table) |

The results are deterministic: no sampling and no random step, so the same data and the same code give the same
tables and figures.

### 4 · Run the app

```bash
streamlit run app.py
```
