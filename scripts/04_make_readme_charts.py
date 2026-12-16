"""Draw the README's charts as plain SVG files in docs/, from output/results.json (no plotting library needed)."""
import json, pathlib
from xml.sax.saxutils import escape

root = pathlib.Path(__file__).resolve().parent.parent
res = json.loads((root / "output/results.json").read_text())
out = root / "docs"
out.mkdir(exist_ok=True)

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00a888"
INK, MUTED, GRID, AXIS, BAR = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#c9cdd3"
FONT = "font-family='system-ui,-apple-system,Segoe UI,Helvetica,Arial,sans-serif'"


def svg(w, h, body, title):
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}' role='img' aria-label='{escape(title)}'>"
            f"<rect width='{w}' height='{h}' rx='10' fill='#ffffff'/>{body}</svg>\n")


def text(x, y, s, size=13, fill=MUTED, anchor="start", weight=400):
    return f"<text x='{x:.1f}' y='{y:.1f}' {FONT} font-size='{size}' fill='{fill}' text-anchor='{anchor}' font-weight='{weight}'>{escape(s)}</text>"


def line_chart(name, rows, series, title, subtitle, y0, y1, ticks, fmt, band=None, legend=True):
    W, H = 760, 360
    l, r, t, b = 64, 24, 92, 40
    years = [int(rw["fiscal_year"]) for rw in rows]
    X = lambda v: l + (v - years[0]) / (years[-1] - years[0]) * (W - l - r)
    Y = lambda v: H - b - (v - y0) / (y1 - y0) * (H - t - b)
    p = [text(24, 34, title, 19, INK, weight=600), text(24, 56, subtitle, 13)]
    if band:
        p.append(f"<rect x='{X(band[0]):.1f}' y='{t}' width='{X(band[1]) - X(band[0]):.1f}' height='{H - t - b}' fill='#f2f3f5'/>")
        p.append(text(X(band[0]) + 6, t + 16, "Recession", 12))
    for v in ticks:
        p.append(f"<line x1='{l}' x2='{W - r}' y1='{Y(v):.1f}' y2='{Y(v):.1f}' stroke='{GRID}'/>")
        p.append(text(l - 8, Y(v) + 4, fmt(v), 12, anchor="end"))
    for yr in years:
        p.append(text(X(yr), H - b + 20, f"FY{str(yr)[2:]}", 12, anchor="middle"))
    lx = 24
    for idx, (key, label, color) in enumerate(series):
        pts = " ".join(f"{X(int(rw['fiscal_year'])):.1f},{Y(rw[key]):.1f}" for rw in rows)
        p.append(f"<polyline points='{pts}' fill='none' stroke='{color}' stroke-width='2.5' stroke-linejoin='round'/>")
        for rw in rows:
            p.append(f"<circle cx='{X(int(rw['fiscal_year'])):.1f}' cy='{Y(rw[key]):.1f}' r='4' fill='{color}' stroke='#fff' stroke-width='2'/>")
        last = rows[-1]
        if idx == 0:
            p.append(text(X(years[-1]) - 6, Y(last[key]) + (18 if len(series) > 1 else -10), fmt(last[key]), 12, INK, "end", 600))
        if legend:
            p.append(f"<rect x='{lx}' y='70' width='10' height='10' rx='2' fill='{color}'/>")
            p.append(text(lx + 16, 79, label, 12))
            lx += 16 + len(label) * 7 + 22
    (out / name).write_text(svg(W, H, "".join(p), title))


nat = res["national_trend"]
line_chart("claims_trend.svg", nat, [("adult_claims_received", "Adult claims received", BLUE)],
           "Adult disability claims jumped once the recession hit",
           "Initial adult claims received by state agencies, FY2001 to FY2010", 1.5e6, 2.8e6,
           [1.5e6, 1.8e6, 2.1e6, 2.4e6, 2.7e6], lambda v: f"{v / 1e6:.1f}M", band=(2008, 2009), legend=False)

pa = res["pa_vs_region_vs_nation"]
line_chart("pa_vs_us.svg", pa, [("pa_adult_approval_pct", "Pennsylvania", BLUE),
                                ("rest_of_region_adult_approval_pct", "Rest of Philadelphia region", ORANGE),
                                ("us_adult_approval_pct", "United States", AQUA)],
           "Pennsylvania slid from well above the nation to below it",
           "Adult approval rate on initial claims, FY2001 to FY2010", 25, 55, [25, 30, 35, 40, 45, 50, 55],
           lambda v: f"{v:.0f}%" if float(v).is_integer() else f"{v:.1f}%")

# State approval, FY2010: every state agency, ranked, Pennsylvania highlighted.
rows = sorted(res["approval_rank_2010"], key=lambda r: -r["adult_approval_pct"])
us = next(r for r in nat if int(r["fiscal_year"]) == 2010)["adult_approval_pct"]
W, step, l, r, t = 760, 15, 44, 60, 92
H = t + step * len(rows) + 20
X = lambda v: l + v / 70 * (W - l - r)
p = [text(24, 34, "Approval odds ranged about two to one by state", 19, INK, weight=600),
     text(24, 56, "Adult approval rate by state agency, FY2010. Dashed line: national rate.", 13)]
for i, rw in enumerate(rows):
    y = t + i * step
    pa_row = rw["state"] == "PA"
    p.append(text(l - 8, y + 11, rw["state"], 11, INK if pa_row else MUTED, "end", 700 if pa_row else 400))
    p.append(f"<rect x='{l}' y='{y + 2}' width='{X(rw['adult_approval_pct']) - l:.1f}' height='{step - 4}' rx='3' fill='{BLUE if pa_row else BAR}'/>")
    if pa_row or i in (0, len(rows) - 1):
        p.append(text(X(rw["adult_approval_pct"]) + 6, y + 11, f"{rw['adult_approval_pct']:.1f}%", 11, INK, weight=600))
p.append(f"<line x1='{X(us):.1f}' x2='{X(us):.1f}' y1='{t - 6}' y2='{H - 16}' stroke='{MUTED}' stroke-width='1.5' stroke-dasharray='4 3'/>")
p.append(text(X(us), t - 12, f"US {us:.1f}%", 12, MUTED, "middle"))
(out / "approval_by_state.svg").write_text(svg(W, H, "".join(p), "Adult approval rate by state agency, FY2010"))
print("wrote", sorted(f.name for f in out.glob("*.svg")))
