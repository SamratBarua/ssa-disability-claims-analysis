# When the economy crashed, who got disability benefits?

### A look at how every state's disability claims office handled the Great Recession, FY2001–2010

Hi, I'm **Sam** 👋 I'm a business analyst who works on state public programs. I wanted to see what happens inside one of America's biggest safety-net programs when the economy breaks, so I took ten years of Social Security Administration data and followed the numbers.

Every Social Security disability claim is decided first by a **state agency** (a Disability Determination Services office), not by SSA in Washington. That raises two questions I couldn't stop thinking about: how did those offices cope when claims flooded in, and did your odds of approval depend on where you lived?

**Short answer: yes, a lot.**

---

## 📌 Three things I found

**1. The recession wasn't a spike. It was a three-year wave.**
Adult claims rose **22.5%** from FY2007 to FY2010, from 2.12 million to 2.60 million a year, and kept climbing even after the recession officially ended.

![Line chart: adult disability claims per year, flat near 2.1 million until FY2008, then rising to 2.6 million by FY2010](docs/claims_trend.svg)

**2. The same federal rules produced very different outcomes by state.**
In FY2010 the adult approval rate ran from **24.1%** in Mississippi to **49.4%** in New Hampshire, roughly two to one.

![Bar chart: adult approval rate by state agency in FY2010, from 63.4% in Puerto Rico down to 24.1% in Mississippi, with Pennsylvania at 31.8%](docs/approval_by_state.svg)

<sub>Puerto Rico sits at the top partly because SSI doesn't cover it, so its rate isn't comparable with the states.</sub>

**3. Pennsylvania went from a top-10 state for approvals to the bottom half.**
Pennsylvania ranked 7th of 52 in FY2001, approving adults at **10.5 points above** the national rate. By FY2010 it ranked 36th, **2.5 points below** it. That 17.8-point drop was the third steepest in the country, even though Pennsylvania's claim rate stayed above the national rate every single year.

![Line chart: adult approval rate for Pennsylvania, the rest of its SSA region and the US. Pennsylvania falls from 49.6% to 31.8% and crosses below the others around FY2008](docs/pa_vs_us.svg)

### Why this matters

If you run or support a public program, two lessons carry over:

- **Plan for a wave, not a spike.** A demand shock showed up as three straight years of growth, so staffing and backlog plans had to last for years.
- **Explain the variance before someone else does.** When the same rules lead to very different outcomes by office, that's worth understanding early, before it turns into a fairness question.

---

## 🔍 The questions

| # | Question | Where to look |
|---|---|---|
| 1 | How much did the recession push claim volume, and where did it surge most? | `national_trend`, `surge_by_state` in [`sql/analysis.sql`](sql/analysis.sql) |
| 2 | Does a claimant's chance of approval depend on which state decides the claim? | `approval_rank_2010`, `approval_change_2001_2010` |
| 3 | How did Pennsylvania compare with its region and the nation? | `pa_vs_region_vs_nation` |

A few more numbers worth knowing:

- Claims per 1,000 eligible adults rose from **11.7** (FY2007) to **14.1** (FY2010), and decisions rose from 2.47 million to 2.96 million.
- Setting aside DC's unusual tripling, the fastest-growing offices were **Delaware (+54%)**, **Puerto Rico (+51%)**, **Arizona (+51%)** and **Florida (+43%)**. Pennsylvania grew 13%; Maryland barely moved.
- Nationally, the adult approval rate drifted from **39.1%** in FY2001 to **34.3%** in FY2010.

---

## 🗂️ The data

- **Source:** Social Security Administration, [State Agency Fiscal Year Workload Data](https://www.ssa.gov/disability/data/SSA-SA-FYWL.csv)
- **Found through:** [Data Is Plural](https://www.data-is-plural.com/archive/), a great newsletter of unusual public datasets (edition of Oct 9, 2024)
- **What one row is:** one state agency (50 states, DC and Puerto Rico) in one fiscal year: population, beneficiaries, initial adult and child claims received, decisions, and approvals
- **What I used:** FY2001–FY2010, 520 rows, covering the years before, during and after the Great Recession

---

## 🛠️ How I built it

```
Raw SSA rows  →  Python (clean + validate)  →  SQLite  →  SQL (5 questions)  →  charts + dashboard
```

| Step | What happens | File |
|---|---|---|
| Clean | Combine the raw rows, name and type the 27 columns, strip thousands separators | [`scripts/01_clean.py`](scripts/01_clean.py) |
| Validate | 52 agencies every year, no duplicates, adult + child = totals, recomputed rates match the file. **All 520 rows pass.** | same script |
| Analyze | Five named SQL queries using CTEs, joins and window functions | [`sql/analysis.sql`](sql/analysis.sql), [`scripts/02_analyze.py`](scripts/02_analyze.py) |
| Share | Results packaged with their SQL for the dashboard, and the README charts drawn as SVG | [`scripts/03_export_dashboard_data.py`](scripts/03_export_dashboard_data.py), [`scripts/04_make_readme_charts.py`](scripts/04_make_readme_charts.py) |

**Tools:** Python (pandas), SQL (SQLite), D3 for the interactive dashboard

### Run it yourself

```bash
git clone https://github.com/SamratBarua/ssa-disability-claims-analysis.git
cd ssa-disability-claims-analysis
pip install -r requirements.txt

python3 scripts/01_clean.py               # clean + validate (stops if any check fails)
python3 scripts/02_analyze.py             # run the SQL, write output/
python3 scripts/03_export_dashboard_data.py
python3 scripts/04_make_readme_charts.py  # redraw the charts above
```

### What's in the folder

```
├── data/raw/        the source rows for FY2001–FY2010
├── data/clean/      cleaned CSV + SQLite database
├── sql/             analysis.sql: every number in this README comes from here
├── scripts/         the four steps above
├── output/          one CSV per question, plus results.json
├── docs/            the charts in this README
└── dashboard/       page code and data for the interactive dashboard
```

---

## ⚠️ Good to know

- **Approval rate** means favorable initial decisions divided by all initial decisions. Appeals and hearings aren't in this file.
- Counts belong to the state agency that handled the claim, which is usually, but not always, the claimant's own state. That likely explains DC's jump in FY2010.
- In the FY2010 rows, SSA's own percentage columns repeat FY2009's values, so every rate here is recomputed from the raw counts.
- SSA's file goes beyond FY2010. The scripts work unchanged on the full download if you'd like to extend the timeline.

---

## 👋 Say hello

Questions, ideas or a dataset you think I should look at next? I'd love to hear from you.

**Samrat (Sam) Barua** · [samratbarua.com](https://samratbarua.com) · [GitHub](https://github.com/SamratBarua)

<sub>Data: U.S. Social Security Administration (public domain). Analysis and opinions are my own.</sub>
