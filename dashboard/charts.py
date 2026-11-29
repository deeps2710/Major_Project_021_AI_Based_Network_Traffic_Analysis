"""Restrained charts built from saved numerical evidence; PNG output is 300 DPI."""
from io import BytesIO
from threading import RLock

import numpy as np
from matplotlib.figure import Figure

COLORS = ["#176B87", "#27805B", "#B7791F", "#C24141", "#172B3A", "#64748B", "#408A96"]
SHORT = {"random_forest": "RF", "isolation_forest": "IF", "xgboost": "XGB", "autoencoder": "AE", "rf_if": "RF + IF", "xgb_if": "XGB + IF", "rf_ae": "RF + AE"}
LOCK = RLock()


def chart(kind, data, title, columns=None):
    """No file writes or model work. The same bytes serve the UI and report exports."""
    with LOCK:
        fig = Figure(figsize=(8, 4.6), layout="constrained", facecolor="white")
        ax = fig.subplots()
        ax.set_title(title, loc="left", fontsize=15, color="#17212B", pad=16, weight="medium")
        ax.tick_params(labelsize=11, colors="#64748B")
        ax.xaxis.label.set_size(12)
        ax.yaxis.label.set_size(12)
        ax.spines[["top", "right"]].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color("#DCE3E9")
        if kind == "bar":
            labels, values = data
            palette = ["#27805B", "#C24141"] if list(labels) == ["Benign", "Malicious"] else COLORS[0]
            bars = ax.barh(labels, values, color=palette, height=.6)
            if len(labels) <= 7:
                ax.bar_label(bars, labels=[f"{v:,.0f}" if columns is None else f"{v:.3g}" for v in values], padding=5, fontsize=11, color="#17212B")
                ax.set_xlim(0, max(values) * 1.2 if max(values) else 1)
            ax.invert_yaxis()
            ax.set_xlabel(columns or "Records")
            ax.ticklabel_format(axis="x", style="plain")
        elif kind == "grouped":
            x = np.arange(len(data))
            width = .8 / len(columns)
            for i, col in enumerate(columns):
                ax.bar(x - .4 + width * (i + .5), data[col] * 100, width, label=col.replace("_", " ").title(), color=COLORS[i])
            ax.set_xticks(x, [SHORT.get(m, m) for m in data.model], fontsize=10)
            ax.set_ylabel("Percent")
            ax.set_ylim(0, 108)
            ax.legend(loc="upper center", bbox_to_anchor=(.5, -.14), ncol=len(columns), frameon=False, fontsize=10)
        elif kind in ("roc", "pr"):
            for i, (name, frame) in enumerate(data.items()):
                x, y = ("false_positive_rate", "true_positive_rate") if kind == "roc" else ("recall", "precision")
                ax.plot(frame[x], frame[y], label=SHORT[name], color=COLORS[i], linewidth=1.3, linestyle="--" if i > 3 else "-")
            ax.set(xlabel="False positive rate" if kind == "roc" else "Recall", ylabel="True positive rate" if kind == "roc" else "Precision", xlim=(0, 1), ylim=(0, 1.02))
            ax.legend(loc="lower right" if kind == "roc" else "lower left", frameon=False, fontsize=10, ncol=2)
        elif kind == "hist":
            scores, threshold = data
            ax.hist(scores, bins=35, color=COLORS[0], edgecolor="white")
            ax.axvline(threshold, color=COLORS[3], linestyle="--", label=f"Threshold {threshold:.5g}")
            ax.set(xlabel="Model score (raw scale)", ylabel="Records")
            ax.legend(frameon=False, fontsize=10)
        elif kind == "tradeoff":
            for i, row in enumerate(data.itertuples()):
                ax.scatter(row.false_positive_rate * 100, row.unseen_attack_recall * 100, color=COLORS[i], label=SHORT[row.model], s=40)
            ax.set(xlabel="Benign false positive rate (%) — log scale", ylabel="Held-out DDoS recall (%)", xscale="log")
            ax.legend(frameon=False, fontsize=10, ncol=2)
        else:
            raise ValueError(kind)
        ax.grid(axis="y" if kind != "bar" else "x", color="#DCE3E9", alpha=.4)
        ax.set_axisbelow(True)
        output = BytesIO()
        fig.savefig(output, format="png", dpi=300)
        return output.getvalue()
