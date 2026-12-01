# Harmonisation 2025 ↔ 2026

Every comparison between 2025 and 2026 relies on the rules below. They are coded in
`src/population.py` (`harmonise_2025`, `harmonise_icorpm`) and checked in `notebooks/00_common_core.ipynb`.

## Population

The same rules apply to both years (`build_population`): scope (France, Europe or World), employment
(`Employed` and/or `Independent contractor, freelancer, or self-employed`, same answers both years),
satisfaction answered.

## Variables

| Variable | 2025 | 2026 | Decision |
|---|---|---|---|
| Satisfaction | `JobSat`, 0 to 10 | `JobSat`, 0 to 10 | Comparable as is. |
| Work setting | `RemoteWork` | `WorkSetting` | Renamed to `WorkSetting`; the five answers are identical. |
| Organisation size | `OrgSize` | `OrgSize` | Same answers. Comparable as is. |
| Employment | `Employment` | `Employment` | Same six answers. |
| Experience | `WorkExp` | `WorkExp` | Same question; same bands (`experience`). |
| Age | `Age` | `Age` | Same bands. |
| IC or manager | `ICorPM`: 2 answers | `ICorPM`: 4 answers | 2026 grouped into the 2025 answers: both IC answers → *Individual contributor*; *People manager* and *Both people manager and individual contributor* → *People manager*. The choice for *Both* is debatable: say it in the defence. |
| Role | `DevType` | `Role` | Renamed; answer lists to check before any comparison. |
| Industry | `Industry` | `Industry` | **Not comparable**: the answer lists changed (the ESN answer exists only in 2026). Removed from the 2025 data on purpose. |

## Limits to state in the app

- Respondents selected themselves both years, and they are not the same people: a change of the mean
  can come from a change of respondents, not of practices.
- France has 983 respondents in the 2025 population and 659 in 2026 (employed or freelance, satisfaction answered).
