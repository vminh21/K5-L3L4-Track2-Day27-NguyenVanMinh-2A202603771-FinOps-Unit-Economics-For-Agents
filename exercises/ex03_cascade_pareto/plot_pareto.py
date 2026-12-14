"""Vẽ lại biểu đồ sau khi chạy cascade.py từ exercises/ (cần matplotlib)."""

import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parents[1]
if __package__:
    from . import cascade
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import cascade

X, Y = "cost_per_resolved", "resolution_rate"


def main():
    with (ROOT / "pareto.csv").open(encoding="utf-8", newline="") as f:
        rows = [{k: float(v) for k, v in row.items()} for row in csv.DictReader(f)]
    gate = 0.90
    best = cascade.choose_threshold(rows, gate)
    base = cascade.large_only(cascade.generate_eval_dataset())
    front = cascade.pareto_frontier(rows)
    if best is None:
        raise ValueError("Không có ngưỡng nào đạt gate")
    saving = 1 - best[X] / base[X]

    navy, teal, orange = "#18344A", "#087D77", "#C44914"
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    fig.subplots_adjust(left=.09, right=.97, bottom=.16, top=.77)
    fig.text(.09, .90, f"Ngưỡng {best['threshold']:.1f} giảm {saving:.2%} chi phí mỗi ticket đã giải quyết",
             color=navy, weight="bold", size=17)
    fig.text(.09, .84, "So với gọi thẳng Sonnet  •  1.000 ticket  •  seed 42  •  phí chuyển cho người bằng 0",
             color="#466276", size=11)
    ax.set(xlim=(0, .0093), ylim=(.80, 1.005), xlabel="USD / ticket đã giải quyết",
           ylabel="Tỷ lệ giải quyết")
    ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.set_yticks([.80, .85, .90, .95, 1.0])
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=7, colors=navy)
    ax.grid(axis="y", color="#DBE5EB")
    ax.axhline(gate, ls="--", lw=1.3, color="#758B9A")
    ax.text(.00915, gate + .005, "Gate 90%", ha="right", color="#466276")
    ax.plot([r[X] for r in front], [r[Y] for r in front], lw=2.4, color=teal)
    ax.scatter([r[X] for r in rows], [r[Y] for r in rows], color=teal, zorder=3)

    # Những ngưỡng trùng toạ độ dùng chung một nhãn.
    labels = {}
    for r in rows:
        labels.setdefault((r[X], r[Y]), []).append(r["threshold"])
    for point, thresholds in labels.items():
        if point == (best[X], best[Y]):
            continue
        label = f"{min(thresholds):.1f}"
        if len(thresholds) > 1:
            label += f"–{max(thresholds):.1f}"
        offset = (0, 9) if point[1] >= .97 else (9, -5)
        ax.annotate(label, point, xytext=offset, textcoords="offset points", color=teal,
                    ha="center" if offset[0] == 0 else "left")
    ax.scatter(base[X], base[Y], color=navy, marker="D", s=60, zorder=4)
    ax.annotate(f"Chỉ Sonnet · {base[Y]:.1%}\n{base[X]:.5f} USD", (base[X], base[Y]),
                xytext=(-10, -32), ha="right", textcoords="offset points", color=navy)
    ax.scatter(best[X], best[Y], c=orange, s=140, edgecolor="white", linewidth=2, zorder=5)
    ax.annotate(f"Chọn {best['threshold']:.1f} · {best[Y]:.1%}\n{best[X]:.5f} USD", (best[X], best[Y]),
                xytext=(18, -38), textcoords="offset points", color=orange, weight="bold",
                arrowprops={"arrowstyle": "-", "color": orange, "shrinkB": 8})
    ax.text(.00915, .813, "Đường Pareto của cascade  •  Nhãn điểm là ngưỡng confidence",
            color=teal, ha="right", fontsize=9)
    fig.savefig(ROOT / "pareto.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
