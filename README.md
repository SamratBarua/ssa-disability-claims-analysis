# Disability Claims Under Pressure: State Agencies, FY2001–2010

When the Great Recession hit, Americans filed for Social Security disability in record numbers. Every one of those claims was decided first by a **state agency** (a Disability Determination Services office), not by SSA in Washington. This project asks how those agencies held up, and whether a claimant's odds depended on where they filed.

**Interactive dashboard:** _add your public link here once you share it_

## The data

- **Source:** Social Security Administration, *State Agency Fiscal Year Workload Data* (`SSA-SA-FYWL.csv`), https://www.ssa.gov/disability/data/SSA-SA-FYWL.csv
- **Found via:** [Data Is Plural](https://www.data-is-plural.com/archive/), edition of 2024-10-09 ("Disability claims processing")
- **Grain:** one row per state agency (50 states, DC, Puerto Rico) per fiscal year: population, beneficiaries, initial adult and child claims received, decisions and favorable decisions
- **Scope used here:** FY2001–FY2010, 520 rows. The decade covers the run-up to the recession, the surge, and its peak.

## Business questions

1. **Volume:** How much did the recession push initial disability claims, and which state agencies saw the biggest surge?
2. **Consistency:** Does a claimant's chance of approval depend on which state agency decides the claim?
3. **Pennsylvania:** How did Pennsylvania's agency compare with its SSA region and the nation over the decade?

## Findings

| Question | Answer |
|---|---|
| Volume | Adult claims rose **22.5%** in three years, from 2.12M (FY2007) to 2.60M (FY2010). Claims per 1,000 eligible adults went from 11.7 to 14.1. Decisions rose from 2.47M to 2.96M. |
| Fastest surge | Excluding DC's unusual tripling, Delaware (+54%), Puerto Rico (+51%), Arizona (+51%) and Florida (+43%) grew fastest. Pennsylvania grew 13%; Maryland barely moved (+0.6%). |
| Consistency | In FY2010 the adult approval rate ran from **24.1%** (Mississippi) to **49.4%** (New Hampshire), roughly two to one among the 50 states and DC. Puerto Rico (63.4%) is an outlier because SSI does not cover it. |
| National trend | The national adult approval rate drifted down from 39.1% (FY2001) to 34.3% (FY2010). |
| Pennsylvania | PA approved adults at **10.5 points above** the US rate in FY2001 and **2.5 points below** it in FY2010. Its 17.8-point drop was the third steepest of any state agency (after Arizona and Nevada), while PA's claim rate per 1,000 eligible adults stayed above the national rate every year. |

**What it means for a program team:** a sudden volume shock showed up as a three-year surge, not a one-year spike, so staffing and backlog plans had to hold for years. And the same federal rules produced very different outcomes by state, which is the kind of variance a quality or policy review would want to explain before it becomes a fairness question.

## Project structure

```
data-project/
├── data/
│   ├── raw/        fywl_part1-6.csv: the source rows for FY2001-FY2010
│   └── clean/      ssa_state_disability_workload_fy2001_2010.csv, ssa_disability.db (SQLite)
├── sql/analysis.sql            the five named queries behind every number
├── scripts/
│   ├── 01_clean.py             combine, rename, type and validate the raw rows
│   ├── 02_analyze.py           run sql/analysis.sql on SQLite, write output/
│   └── 03_export_dashboard_data.py   package results + SQL for the dashboard
├── output/         one CSV per query, plus results.json
└── dashboard/      page code of the hosted dashboard (index.html) and its data/*.json
```

## Reproduce

```bash
python3 scripts/01_clean.py      # needs pandas
python3 scripts/02_analyze.py
python3 scripts/03_export_dashboard_data.py
```

`01_clean.py` stops with a list of problems if any check fails. It checks: 52 agencies in every year, no duplicate agency-years, adult + child decisions equal the total, adult + child approvals equal the total, and recomputed approval rates match the file. All 520 rows pass.

## Methods and caveats

- **Approval rate** = favorable initial decisions / all initial decisions. Reconsiderations and hearings are not in this file.
- Counts belong to the state agency that handled the claim, which is usually, but not always, the claimant's state. That likely explains DC's FY2010 jump.
- In the FY2010 rows, SSA's own percentage columns repeat FY2009's values, so every rate here is recomputed from the counts.
- Puerto Rico has no SSI program, so its child counts are near zero and its adult rate is not comparable.
- SSA's file runs beyond FY2010; the scripts work unchanged on the full download if you want to extend the timeline.

## Tools

Python (pandas), SQL (SQLite: CTEs, window functions, joins), and an interactive web dashboard with D3.

---
Samrat Barua · [samratbarua.com](https://samratbarua.com) · [github.com/SamratBarua](https://github.com/SamratBarua)
