"""Combine the raw SSA State Agency FY Workload rows, clean types, and check every row.

Source: SSA "State Agency Fiscal Year Workload Data" (SSA-SA-FYWL.csv),
https://www.ssa.gov/disability/data/SSA-SA-FYWL.csv (file version 2, updated 3/13/2023),
featured in Data Is Plural, 2024-10-09.
"""
import csv, glob, os, sqlite3
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAW = os.path.join(ROOT, "data", "raw")
CLEAN = os.path.join(ROOT, "data", "clean")

COLS = ["region","state","date_type","fiscal_year","pop_18_64","adult_beneficiaries","pct_adult_pop_on_benefits",
 "eligible_adult_pop","adult_receipts","adult_filing_rate","adult_favorable","adult_allowance_rate",
 "adult_determinations","adult_favorable_rate","pop_under_18","child_beneficiaries","pct_child_pop_on_benefits",
 "eligible_child_pop","child_receipts","child_filing_rate","child_favorable","child_allowance_rate",
 "child_determinations","child_favorable_rate","all_determinations","all_favorable","all_favorable_rate"]
COUNTS = [c for c in COLS if not c.endswith(("rate","on_benefits")) and c not in ("region","state","date_type")]

rows = []
for path in sorted(glob.glob(os.path.join(RAW, "fywl_part*.csv"))):
    with open(path, newline="") as f:
        rows += list(csv.reader(f))
df = pd.DataFrame(rows, columns=COLS)

# 1. Clean text: state codes carry a trailing space; some FY2010 counts are quoted with thousands commas.
df["state"] = df["state"].str.strip()
df["region"] = df["region"].str.strip()
for c in COLS[3:]:
    df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", "", regex=False))
df["fiscal_year"] = df["fiscal_year"].astype(int)
for c in COUNTS:
    df[c] = df[c].astype("int64")

# 2. Validation checks
issues = []
dupes = df.duplicated(["state","fiscal_year"]).sum()
if dupes: issues.append(f"{dupes} duplicate state-year rows")
per_year = df.groupby("fiscal_year").size()
if (per_year != 52).any(): issues.append(f"year counts off: {per_year.to_dict()}")
bad_total = df[(df.adult_determinations + df.child_determinations) != df.all_determinations]
bad_fav = df[(df.adult_favorable + df.child_favorable) != df.all_favorable]
issues += [f"determinations don't add up: {r.state} {r.fiscal_year}" for r in bad_total.itertuples()]
issues += [f"favorables don't add up: {r.state} {r.fiscal_year}" for r in bad_fav.itertuples()]
# recompute the published adult approval rate and compare (rounded to 2 dp in source)
calc = (100 * df.adult_favorable / df.adult_determinations).round(2)
off = df[(calc - df.adult_favorable_rate).abs() > 0.02]
issues += [f"adult rate mismatch {r.state} {r.fiscal_year}: file {r.adult_favorable_rate}" for r in off.itertuples()]

# Published rate columns are recomputed from counts (the FY2010 percentage-of-population
# columns in the source repeat FY2009 values, so those columns are not used in the analysis).
df["adult_approval_pct"] = (100 * df.adult_favorable / df.adult_determinations).round(2)
child_det = df.child_determinations.where(df.child_determinations > 0)
df["child_approval_pct"] = (100 * df.child_favorable / child_det).round(2)
df["all_approval_pct"] = (100 * df.all_favorable / df.all_determinations).round(2)
df["adult_claims_per_1000_eligible"] = (1000 * df.adult_receipts / df.eligible_adult_pop).round(3)

os.makedirs(CLEAN, exist_ok=True)
df.to_csv(os.path.join(CLEAN, "ssa_state_disability_workload_fy2001_2010.csv"), index=False)
con = sqlite3.connect(os.path.join(CLEAN, "ssa_disability.db"))
df.to_sql("workload", con, if_exists="replace", index=False)
con.close()

print(f"rows: {len(df)}, years: {df.fiscal_year.min()}-{df.fiscal_year.max()}, agencies: {df.state.nunique()}")
print("validation issues:", len(issues))
for i in issues[:40]: print("  -", i)
