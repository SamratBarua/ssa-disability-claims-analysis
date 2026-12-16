"""Run each named query in sql/analysis.sql against the SQLite database and save the results as CSV and JSON."""
import json, os, re, sqlite3
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
con = sqlite3.connect(os.path.join(ROOT, "data", "clean", "ssa_disability.db"))
sql = open(os.path.join(ROOT, "sql", "analysis.sql")).read()
out_dir = os.path.join(ROOT, "output"); os.makedirs(out_dir, exist_ok=True)
results = {}
for name, body in re.findall(r"-- name: (\w+)\n(.*?;)", sql, flags=re.S):
    df = pd.read_sql_query(body, con)
    df.to_csv(os.path.join(out_dir, f"{name}.csv"), index=False)
    results[name] = df.to_dict(orient="records")
    print(f"\n== {name} ==\n{df.to_string(index=False, max_rows=60)}")
json.dump(results, open(os.path.join(out_dir, "results.json"), "w"), indent=1)
