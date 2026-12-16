"""Write each analysis result as JSON ({rows, meta}) for the dashboard, with the SQL that made it."""
import json, re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
results = json.loads((root / "output/results.json").read_text())
sql = (root / "sql/analysis.sql").read_text()
blocks = dict((m.group(1), m.group(2).strip()) for m in re.finditer(r"-- name: (\w+)\n(.*?)(?=\n-- |\Z)", sql, re.S))
out = root / "dashboard/data"
out.mkdir(parents=True, exist_ok=True)
for name, rows in results.items():
    meta = [{"label": "analysis.sql", "value": blocks[name], "type": "code", "lang": "sql"},
            {"label": "Input", "value": "SSA State Agency Fiscal Year Workload Data (SSA-SA-FYWL.csv), FY2001-FY2010, cleaned by scripts/01_clean.py"}]
    (out / f"{name}.json").write_text(json.dumps({"rows": rows, "meta": meta}, indent=1))
    print(name, len(rows))
