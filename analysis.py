"""Solar growth in Nigeria: builds the charts and findings.csv.

Run: python analysis.py
Every year is compared over January to November, because 2026 ends in November.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
CHARTS = ROOT / "charts"
CHARTS.mkdir(exist_ok=True)
BLUE, ORANGE, GRAY = "#257de0", "#f47230", "#c2c2c2"
INK, INK2, GRID = "#191919", "#666666", "#e7e7e7"
SOURCE = "Data: Ember, China's solar PV exports (updated 22 Dec 2026). MW are Ember estimates."
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Helvetica Neue", "Arial", "DejaVu Sans"],
    "text.color": INK, "axes.edgecolor": GRAY,
    "xtick.color": INK2, "ytick.color": INK2, "font.size": 13,
})

# ---------- Load and check ----------
df = pd.read_csv(ROOT / "data" / "ember_china_solar_exports_africa.csv", parse_dates=["Date"])
df = df.rename(columns={"Capacity (MW)": "mw", "Commodity type": "kind"})
assert not df.duplicated(["Area", "Date", "kind"]).any(), "duplicate rows"
assert df.Date.max() == pd.Timestamp("2026-11-01"), "last month changed: review the Jan-Nov window"
df["year"] = df.Date.dt.year
ytd = df[df.Date.dt.month <= 11]
nigeria = df[df.Area == "Nigeria"]
months = nigeria[nigeria.kind == "Panels"].groupby("year").Date.nunique()
assert (months.loc[:2025] == 12).all() and months[2026] == 11, "missing months"

official = pd.read_csv(ROOT / "data" / "official_figures.csv")


def off(figure, period):
    row = official[(official.figure == figure) & (official.period == period)]
    assert len(row) == 1
    return row.value.iloc[0]


# ---------- Analysis ----------
by = ytd[ytd.Area == "Nigeria"].pivot_table(index="year", columns="kind", values="mw", aggfunc="sum")
panels, cells = by.Panels, by.Cells
monthly = nigeria.pivot_table(index="Date", columns="kind", values="mw", aggfunc="sum")
march = monthly.Panels[pd.Timestamp("2026-03-01")]
march_25 = monthly.Panels[pd.Timestamp("2025-03-01")]
rank = (ytd[(ytd.year == 2026) & (ytd.kind == "Panels")].groupby("Area").mw.sum()
        .sort_values(ascending=False))
nbs_25, nbs_26 = (off("Solar panel imports", p) for p in ("Q3 2025", "Q3 2026"))
solar_twh, total_twh = off("Recorded solar electricity", "2025"), off("Recorded total electricity", "2025")
landed = nigeria[(nigeria.kind == "Panels") & (nigeria.year <= 2024)].mw.sum()

F = {
    "panels_mw_jan_nov_2021": panels[2021], "panels_mw_jan_nov_2025": panels[2025],
    "panels_mw_jan_nov_2026": panels[2026],
    "panels_growth_pct_2025_26": (panels[2026] / panels[2025] - 1) * 100,
    "panels_multiple_2021_26": panels[2026] / panels[2021],
    "panels_growth_pct_without_march": ((panels[2026] - march) / (panels[2025] - march_25) - 1) * 100,
    "cells_mw_jan_nov_2025": cells[2025], "cells_mw_jan_nov_2026": cells[2026],
    "cells_multiple_2025_26": cells[2026] / cells[2025],
    "cells_vs_domestic_capacity": cells[2026] / off("Domestic panel manufacturing capacity", "August 2026"),
    "nigeria_rank_africa_panels_2026": list(rank.index).index("Nigeria") + 1,
    "nigeria_share_africa_panels_pct_2026": rank["Nigeria"] / rank.sum() * 100,
    "nbs_import_value_growth_pct_q3": (nbs_26 / nbs_25 - 1) * 100,
    "recorded_solar_share_pct_2025": solar_twh / total_twh * 100,
    "panels_mw_landed_2017_2024": landed,
}
pd.Series(F, name="value").round(2).rename_axis("metric").to_csv(ROOT / "findings.csv")


# ---------- Charts ----------
def frame(title, subtitle, left=0.08):
    fig, ax = plt.subplots(figsize=(10, 6.25), dpi=160)
    fig.subplots_adjust(left=left, right=0.92, top=0.80, bottom=0.14)
    fig.text(0.04, 0.93, title, fontsize=20, fontweight="bold")
    fig.text(0.04, 0.875, subtitle, fontsize=13, color=INK2)
    fig.text(0.04, 0.025, SOURCE, fontsize=10, color=INK2)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0)
    ax.set_axisbelow(True)
    return fig, ax


def save(fig, name):
    fig.savefig(CHARTS / name, facecolor="white")
    plt.close(fig)


fig, ax = frame(f"Solar panel shipments to Nigeria rose {F['panels_growth_pct_2025_26']:.0f}% in 2026",
                "Panels exported from China to Nigeria, January to November of each year, MW")
ax.bar(panels.index.astype(str), panels, width=0.5, color=[GRAY] * (len(panels) - 1) + [BLUE])
for i, v in enumerate(panels):
    ax.text(i, v + 40, f"{v:,.0f}", ha="center", fontsize=12)
ax.set_yticks([])
save(fig, "1_panels_by_year.png")

fig, ax = frame("Solar cells, used to make panels, surged even faster",
                "Monthly exports from China to Nigeria, MW")
recent = monthly.loc["2025-01-01":]
for kind, color in (("Panels", BLUE), ("Cells", ORANGE)):
    ax.plot(recent.index, recent[kind], color=color, lw=2, solid_capstyle="round", label=kind)
ax.axvline(pd.Timestamp("2026-04-01"), color=INK2, lw=1.5, ls=(0, (6, 4)), zorder=1)
ax.text(pd.Timestamp("2026-03-22"), 960, "China ends export\ntax rebate, 1 April", ha="right", va="center",
        color=INK2, fontsize=12)
ax.set_ylim(0, 1000)
ax.set_yticks(range(0, 1001, 250))
ax.set_yticklabels(["0", "250", "500", "750", "1,000"])
ax.grid(axis="y", color=GRID, lw=0.8)
ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 5, 9)))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
ax.legend(loc="upper left", frameon=False)
save(fig, "2_panels_and_cells_by_month.png")

fig, ax = frame("Nigeria is now second in Africa for Chinese solar panels",
                "Panels exported from China, January to November 2026, MW", left=0.20)
top = rank.head(6)[::-1]
ax.barh(top.index, top, height=0.5, color=[BLUE if k == "Nigeria" else GRAY for k in top.index])
for i, v in enumerate(top):
    ax.text(v + 40, i, f"{v:,.0f}", va="center")
ax.set_xticks([])
ax.spines["bottom"].set_visible(False)
ax.tick_params(axis="y", labelcolor=INK)
save(fig, "3_africa_ranking.png")

cell_rank = (ytd[(ytd.year == 2026) & (ytd.kind == "Cells")].groupby("Area").mw.sum()
             .sort_values(ascending=False).rename({"Tanzania (the United Republic of)": "Tanzania"}))
assert list(cell_rank.index[:2]) == ["Kenya", "Nigeria"]
fig, ax = frame("The surge in solar cells was not only in Nigeria",
                "Cells exported from China, January to November 2026, MW", left=0.20)
top = cell_rank.head(6)[::-1]
ax.barh(top.index, top, height=0.5, color=[BLUE if k == "Nigeria" else GRAY for k in top.index])
for i, v in enumerate(top):
    ax.text(v + 150, i, f"{v:,.0f}", va="center")
ax.set_xticks([])
ax.spines["bottom"].set_visible(False)
ax.tick_params(axis="y", labelcolor=INK)
save(fig, "4_cells_by_country.png")

print(pd.Series(F).round(2).to_string())
