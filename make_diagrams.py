"""Draw the explanatory diagrams used in the NYC inspections notebook.

Run:  python make_diagrams.py   ->  writes PNG files into ./images/
The diagrams use only matplotlib (no data needed), with the notebook's colour palette.
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

OUT = Path("images")
OUT.mkdir(exist_ok=True)

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
LIGHT, MID, DARK = "#cce3fd", "#84b9f3", "#0e3d7e"
GREY, TEXT = "#9c9c9c", "#1f1f1f"
GRADE = {"A": "#84b9f3", "B": "#257de0", "C": "#0e3d7e"}
plt.rcParams.update({"font.size": 10, "font.family": "DejaVu Sans"})


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h), dpi=130)
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text, fc=LIGHT, ec=BLUE, tc=TEXT, size=9.5, bold=False, lw=1.4, ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=fc, ec=ec, lw=lw, ls=ls))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", color=tc, fontsize=size,
            fontweight="bold" if bold else "normal", linespacing=1.3)


def arrow(ax, x1, y1, x2, y2, color=GREY, text=None, tdx=0, tdy=0.12, size=8.5, rad=0.0):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=13,
                                 color=color, lw=1.4, connectionstyle=f"arc3,rad={rad}"))
    if text:
        ax.text((x1 + x2) / 2 + tdx, (y1 + y2) / 2 + tdy, text, ha="center", va="bottom",
                fontsize=size, color="#4a4a4a")


def save(fig, name):
    fig.savefig(OUT / name, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", OUT / name)


# 1. Project workflow ---------------------------------------------------------------------------
def workflow():
    fig, ax = canvas(15, 6.4)
    ax.text(0.2, 6.05, "Project workflow: each box is a section of this notebook", fontsize=13,
            fontweight="bold", color=TEXT)

    def row(y, label, steps, fc, ec, tc):
        ax.text(0.2, y + 0.45, label, fontsize=10.5, fontweight="bold", color=ec, va="center")
        n = len(steps)
        x0, gap = 2.4, 0.28
        w = (15 - x0 - 0.2 - gap * (n - 1)) / n
        for i, (title, sec) in enumerate(steps):
            x = x0 + i * (w + gap)
            box(ax, x, y, w, 0.9, title, fc=fc, ec=ec, tc=tc, size=9)
            ax.text(x + w / 2, y - 0.2, sec, ha="center", va="top", fontsize=8.5, color="#4a4a4a")
            if i < n - 1:
                arrow(ax, x + w + 0.02, y + 0.45, x + w + gap - 0.02, y + 0.45)

    row(4.4, "PART I\nDATA", [("Data\ncollection", "§1"), ("Data\nunderstanding", "§2"), ("Data\ncleaning", "§3"),
                              ("Transformation &\npreprocessing", "§4"), ("Exploratory\ndata analysis", "§5"),
                              ("Analytical\nfindings", "§6")], LIGHT, BLUE, TEXT)
    row(2.3, "PART II\nMACHINE\nLEARNING", [("Problem\ndefinition", "§7"), ("Features &\nchronological split", "§8"),
                                            ("Model selection\n& tuning", "§9"), ("Evaluation &\ncomparison", "§10"),
                                            ("Best model &\ntest set", "§11"), ("Interpretation", "§12"),
                                            ("Conclusions", "§13")], BLUE, DARK, "white")
    arrow(ax, 13.6, 4.2, 3.2, 3.42, color=GREY, rad=-0.06)
    ax.text(8.5, 3.85, "findings decide the target, the features, the split and the metrics", ha="center",
            fontsize=8.5, color="#4a4a4a", style="italic")
    box(ax, 2.4, 0.35, 12.4, 0.8, "FINAL OUTPUT:   Jupyter notebook   +   technical report   +   presentation   +   oral defence",
        fc="white", ec=DARK, tc=DARK, size=10, bold=True)
    save(fig, "workflow.png")


# 2. How NYC grades restaurants ------------------------------------------------------------------
def grading():
    fig, ax = canvas(14, 6.6)
    ax.text(0.2, 6.25, "How a NYC restaurant gets its letter grade", fontsize=13, fontweight="bold", color=TEXT)

    box(ax, 0.3, 3.6, 2.3, 1.1, "Initial\ninspection", fc=LIGHT, ec=BLUE, bold=True)
    box(ax, 4.0, 4.9, 2.6, 0.9, "Grade A\nposted", fc=GRADE["A"], ec=BLUE, bold=True)
    box(ax, 4.0, 2.5, 2.6, 0.9, "No grade yet\n(re-inspection due)", fc="white", ec=GREY)
    arrow(ax, 2.6, 4.35, 4.0, 5.35, text="score 0–13", tdx=-0.3, tdy=0.05)
    arrow(ax, 2.6, 3.95, 4.0, 2.95, text="score 14+", tdx=-0.35, tdy=-0.4)

    box(ax, 7.6, 2.3, 2.4, 1.3, "Re-inspection\n(7+ days later)", fc=ORANGE, ec=ORANGE, tc="white", bold=True)
    arrow(ax, 6.6, 2.95, 7.6, 2.95)
    for i, (g, rng) in enumerate([("A", "0–13"), ("B", "14–27"), ("C", "28+")]):
        y = 4.3 - i * 1.25
        box(ax, 11.4, y, 2.2, 0.85, f"Grade {g}", fc=GRADE[g], ec=DARK, tc="white" if g != "A" else TEXT, bold=True)
        arrow(ax, 10.0, 2.95, 11.4, y + 0.42, text=rng, tdx=0.1, tdy=0.0 if i != 1 else 0.05)
    ax.add_patch(Rectangle((7.35, 0.6), 6.5, 4.85, fill=False, ec=ORANGE, lw=1.6, ls="--"))
    ax.text(10.6, 0.75, "THIS PROJECT: predict the re-inspection grade", ha="center", fontsize=9.5,
            color=ORANGE, fontweight="bold")
    ax.text(12.0, 0.95 + 0.35, "B or C can be contested:\n'Grade Pending' (Z) until the hearing",
            ha="center", fontsize=8, color="#4a4a4a")

    # score scale
    ax.text(0.3, 1.75, "Score scale (penalty points, lower is better)", fontsize=9, color="#4a4a4a")
    x0, scale = 0.3, 6.6 / 42
    for g, a, b in [("A", 0, 14), ("B", 14, 28), ("C", 28, 42)]:
        ax.add_patch(Rectangle((x0 + a * scale, 1.05), (b - a) * scale, 0.5, fc=GRADE[g], ec="white", lw=2))
        ax.text(x0 + (a + b) / 2 * scale, 1.3, g, ha="center", va="center", fontweight="bold",
                color="white" if g != "A" else TEXT)
    for t in [0, 14, 28]:
        ax.text(x0 + t * scale, 0.9, str(t), ha="center", va="top", fontsize=8.5)
    ax.text(x0 + 42 * scale, 0.9, "…", ha="center", va="top", fontsize=8.5)
    save(fig, "grading_system.png")


# 3. Raw data structure -> inspection level -------------------------------------------------------
def structure():
    fig, ax = canvas(14.6, 3.5)
    ax.text(0.2, 3.2, "From violation rows to one row per inspection (illustrative example)", fontsize=13,
            fontweight="bold", color=TEXT)

    def table(x, y, cols, rows, widths, head_fc, title):
        ax.text(x, y + 0.5, title, fontsize=10, fontweight="bold", color=DARK)
        cx = x
        for c, w in zip(cols, widths):
            ax.add_patch(Rectangle((cx, y), w, 0.4, fc=head_fc, ec="white"))
            ax.text(cx + w / 2, y + 0.2, c, ha="center", va="center", fontsize=8, color="white", fontweight="bold")
            cx += w
        for r, vals in enumerate(rows):
            cx, yy = x, y - 0.4 * (r + 1)
            for v, w in zip(vals, widths):
                ax.add_patch(Rectangle((cx, yy), w, 0.4, fc="#f5f9ff" if r % 2 == 0 else "white", ec="#dddddd"))
                ax.text(cx + w / 2, yy + 0.2, v, ha="center", va="center", fontsize=8)
                cx += w

    table(0.2, 2.2, ["camis", "date", "violation", "critical?", "score"],
          [["4103…", "2025-03-12", "04L mice", "Critical", "24"],
           ["4103…", "2025-03-12", "06C food unprotected", "Critical", "24"],
           ["4103…", "2025-03-12", "10F surface", "Not critical", "24"]],
          [0.8, 1.05, 1.75, 1.05, 0.6], BLUE, "Raw data: 1 row = 1 violation  (295,706 rows)")
    ax.text(2.8, 0.35, "restaurant, date and score repeat on every row", ha="center", fontsize=8.5,
            color="#4a4a4a", style="italic")

    arrow(ax, 5.6, 1.4, 6.9, 1.4, color=ORANGE)
    ax.text(6.25, 1.6, "group by\nrestaurant + date\n+ inspection type", ha="center", va="bottom", fontsize=8.5, color=ORANGE)

    table(7.1, 2.2, ["n_viol", "n_crit", "n_noncrit", "v_contam_pests", "v_hygiene", "v_maint", "score"],
          [["3", "2", "1", "1", "1", "1", "24"]],
          [0.7, 0.7, 0.95, 1.45, 1.0, 0.85, 0.6], DARK, "Inspection level: 1 row = 1 inspection  (92,927 rows)")
    ax.text(10.2, 1.2, "+ history features (from earlier inspections only):\nprev_score, days_since_prev, prior_closures, …",
            ha="center", va="top", fontsize=8.5, color="#4a4a4a")
    save(fig, "data_structure.png")


# 4. Chronological split -------------------------------------------------------------------------
def split():
    import matplotlib.dates as mdates
    import pandas as pd
    fig, ax = plt.subplots(figsize=(13, 4.4), dpi=130)
    d = pd.Timestamp
    parts = [("Train  (11,336)", d("2022-01-04"), d("2025-07-10"), BLUE, "white"),
             ("Val.\n(2,429)", d("2025-07-10"), d("2025-11-03"), AQUA, "white"),
             ("Test\n(2,430)", d("2025-11-03"), d("2026-05-01"), ORANGE, "white")]
    for label, a, b, c, tc in parts:
        ax.barh(3, b - a, left=a, height=0.6, color=c, edgecolor="white")
        ax.text(a + (b - a) / 2, 3, label, ha="center", va="center", color=tc, fontsize=9 if "Train" in label else 8, fontweight="bold")
    a, b = d("2026-05-01"), d("2026-11-25")
    ax.barh(3, b - a, left=a, height=0.6, color="white", edgecolor=GREY, hatch="///")
    ax.text(a + (b - a) / 2, 3.55, "excluded:\nmany grades still\n'pending' (Z)", ha="center", va="bottom", fontsize=8,
            color="#4a4a4a")

    # TimeSeriesSplit inside the training period
    start, end = d("2022-01-04"), d("2025-07-10")
    span = (end - start) / 5
    for k in range(4):
        y = 1.9 - k * 0.42
        ax.barh(y, span * (k + 1), left=start, height=0.3, color=MID)
        ax.barh(y, span, left=start + span * (k + 1), height=0.3, color=DARK)
        ax.text(start - pd.Timedelta(days=20), y, f"CV fold {k + 1}", ha="right", va="center", fontsize=8)
    ax.text(end + pd.Timedelta(days=25), 1.25, "TimeSeriesSplit (4 folds) inside the training\n"
            "period for hyperparameter tuning:\nlight = fit,  dark = validate (always later)",
            va="center", fontsize=8, color="#4a4a4a")
    ax.set_ylim(0.3, 4.4)
    ax.set_yticks([])
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.set_title("Chronological split: train on the past, test on the future", fontweight="bold", loc="left",
                 fontsize=13)
    save(fig, "split_timeline.png")


# 5. Leakage-safe preprocessing pipeline ---------------------------------------------------------
def pipeline():
    fig, ax = canvas(14, 4.4)
    ax.text(0.2, 4.05, "One scikit-learn Pipeline: preprocessing is learned from training data only",
            fontsize=13, fontweight="bold", color=TEXT)
    box(ax, 0.2, 1.6, 2.0, 1.2, "Input features\n(23 columns)", fc="white", ec=DARK, bold=True)
    ax.add_patch(FancyBboxPatch((2.9, 0.55), 6.6, 3.0, boxstyle="round,pad=0.02,rounding_size=0.15",
                                fc="#f5f9ff", ec=BLUE, lw=1.2, ls="--"))
    ax.text(6.2, 3.3, "ColumnTransformer", ha="center", fontsize=9.5, color=BLUE, fontweight="bold")
    box(ax, 3.1, 2.15, 1.5, 0.85, "20 numerical", fc=LIGHT, ec=BLUE, size=9)
    box(ax, 5.0, 2.15, 2.0, 0.85, "SimpleImputer\n(median + indicator)", fc="white", ec=BLUE, size=8.5)
    box(ax, 7.4, 2.15, 1.9, 0.85, "StandardScaler", fc="white", ec=BLUE, size=8.5)
    box(ax, 3.1, 0.85, 1.5, 0.85, "3 categorical", fc=LIGHT, ec=BLUE, size=9)
    box(ax, 5.0, 0.85, 4.3, 0.85, "OneHotEncoder (handle_unknown='ignore')", fc="white", ec=BLUE, size=8.5)
    arrow(ax, 2.2, 2.4, 3.1, 2.55)
    arrow(ax, 2.2, 2.0, 3.1, 1.3)
    arrow(ax, 4.6, 2.57, 5.0, 2.57); arrow(ax, 7.0, 2.57, 7.4, 2.57); arrow(ax, 4.6, 1.27, 5.0, 1.27)
    box(ax, 10.1, 1.5, 2.1, 1.4, "Classifier\nclass_weight=\n'balanced'", fc=BLUE, ec=DARK, tc="white", bold=True, size=9)
    arrow(ax, 9.5, 2.05, 10.1, 2.2)
    box(ax, 12.7, 1.75, 1.1, 0.9, "A / B / C", fc=DARK, ec=DARK, tc="white", bold=True)
    arrow(ax, 12.2, 2.2, 12.7, 2.2)
    ax.text(7.0, 0.15, "fit() sees only the training rows (and only the training part of each CV fold), "
            "so medians, means and categories never leak from validation or test data",
            ha="center", fontsize=8.5, color="#4a4a4a", style="italic")
    save(fig, "pipeline.png")


if __name__ == "__main__":
    workflow(); grading(); structure(); split(); pipeline()
