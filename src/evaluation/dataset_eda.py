"""Six publication-oriented dataset plots with their numerical source tables."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd

from src.preprocessing.dataset import transform

BLUE, RED, GOLD = "#35698b", "#a85252", "#aa8136"


def generate_eda(output, summary, quality, metadata, values, bundles, splits, split_table, cleaning):
    output.mkdir(parents=True, exist_ok=True)
    figures = output / "figures"
    figures.mkdir(exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.facecolor": "white", "figure.facecolor": "white",
                         "axes.titleweight": "bold", "savefig.dpi": 300})
    paths = []

    def save(fig, name):
        fig.savefig(figures / f"{name}.png", dpi=300, bbox_inches="tight", facecolor="white")
        plt.close(fig)
        paths.append(f"figures/{name}.png")

    binary = pd.DataFrame([
        {"stage": "Original", "class": "BENIGN", "records": summary["original_benign_records"]},
        {"stage": "Original", "class": "ATTACK", "records": summary["original_malicious_records"]},
        {"stage": "Sampled", "class": "BENIGN", "records": int((metadata.binary_label == 0).sum())},
        {"stage": "Sampled", "class": "ATTACK", "records": int((metadata.binary_label == 1).sum())},
    ])
    binary.to_csv(output / "eda_binary_distribution.csv", index=False)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), constrained_layout=True)
    for ax, stage in zip(axes, ("Original", "Sampled")):
        rows = binary[binary.stage == stage]
        bars = ax.bar(rows["class"], rows.records, color=[BLUE, RED], width=.58)
        ax.bar_label(bars, labels=[f"{n:,}\n({n / rows.records.sum():.1%})" for n in rows.records], padding=5)
        ax.set_ylim(0, rows.records.max() * 1.28)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:,.0f}"))
        ax.set(title=f"{stage} traffic", ylabel="Records")
    save(fig, "01_benign_vs_malicious")

    cats = pd.DataFrame({"original": pd.Series(summary["original_category_counts"]),
                         "sampled": metadata.attack_category.value_counts()}).fillna(0).astype(int)
    cats.index.name = "attack_category"
    cats = cats.sort_values("original")
    cats.to_csv(output / "eda_category_distribution.csv")
    fig, ax = plt.subplots(figsize=(12, 8), constrained_layout=True)
    positions = np.arange(len(cats))
    ax.barh(positions + .18, cats.original, height=.34, color=BLUE, label="Original records")
    ax.barh(positions - .18, cats.sampled, height=.34, color=GOLD, label="Sampled unique groups")
    for i, row in enumerate(cats.itertuples()):
        ax.text(max(row.original, 1) * 1.08, i + .18, f"{row.original:,}", va="center", fontsize=9)
        if row.sampled:
            ax.text(row.sampled * 1.08, i - .18, f"{row.sampled:,}", va="center", fontsize=9)
    ax.set_yticks(positions, cats.index)
    ax.set_xscale("log")
    ax.set_xlim(.8, cats.original.max() * 8)
    ax.set(title="CICIDS2017 category coverage", xlabel="Records (log scale; exact counts shown)")
    ax.legend(loc="lower right")
    save(fig, "02_attack_categories")

    aggregate = quality.groupby("feature").sum(numeric_only=True)
    aggregate["infinite"] = aggregate.positive_infinity + aggregate.negative_infinity
    plotted = aggregate[["missing", "invalid_nonnumeric", "infinite"]]
    plotted = plotted.loc[plotted.sum(axis=1).sort_values(ascending=False).head(12).index]
    plotted = plotted[plotted.sum(axis=1) > 0].sort_values("infinite")
    plotted.to_csv(output / "eda_quality_summary.csv")
    fig, ax = plt.subplots(figsize=(10, max(4.5, len(plotted) * .5)), constrained_layout=True)
    if len(plotted):
        left = np.zeros(len(plotted))
        for column, color, label in zip(plotted, [BLUE, GOLD, RED], ["Missing", "Nonnumeric", "Infinite"]):
            ax.barh(plotted.index, plotted[column], left=left, color=color, label=label)
            left += plotted[column].to_numpy()
        for i, n in enumerate(left):
            ax.text(n, i, f"  {int(n):,}", va="center")
        ax.set_xlim(0, max(left) * 1.2)
        ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), frameon=False)
    else:
        ax.text(.5, .5, "No missing, invalid or infinite feature values found", transform=ax.transAxes, ha="center")
    ax.set(title="Original feature quality: affected values", xlabel="Values (disjoint missing / nonnumeric / infinity counts)")
    save(fig, "03_missing_invalid_values")

    preferred = ["Destination Port", "Flow Duration", "Total Fwd Packets", "Total Backward Packets",
                 "Total Length of Fwd Packets", "Total Length of Bwd Packets", "Fwd Packet Length Mean",
                 "Bwd Packet Length Mean", "Flow Bytes/s", "Flow Packets/s", "Flow IAT Mean", "Flow IAT Std",
                 "Fwd IAT Total", "Bwd IAT Total", "Packet Length Mean", "Average Packet Size"]
    available = bundles["standard"]["output_features"]
    subset = [f for f in preferred if f in available]
    if len(subset) < 2:
        subset = available[:16]
    train = transform(values[splits["standard"]["train"]], bundles["standard"])
    correlation = pd.DataFrame(train[:, [available.index(f) for f in subset]], columns=subset).corr()
    correlation.to_csv(output / "eda_correlation.csv")
    fig, ax = plt.subplots(figsize=(11, 9), constrained_layout=True)
    im = ax.imshow(correlation, vmin=-1, vmax=1, cmap="RdBu_r")
    ax.set_xticks(range(len(subset)), subset, rotation=60, ha="right", fontsize=9)
    ax.set_yticks(range(len(subset)), subset, fontsize=9)
    ax.set_title("Pearson correlation: standard training subset only")
    fig.colorbar(im, ax=ax, label="Pearson r", shrink=.8)
    save(fig, "04_feature_correlation")

    chart_rows = []
    for row in split_table.itertuples():
        traffic = "BENIGN" if row.binary_label == 0 else "Held-out attack" if row.is_held_out else "Known attack"
        chart_rows.append({"experiment": row.experiment, "split": row.split, "traffic": traffic, "records": row.records})
    chart_data = pd.DataFrame(chart_rows).groupby(["experiment", "split", "traffic"], as_index=False).sum()
    chart_data.to_csv(output / "eda_split_distribution.csv", index=False)
    fig, axes = plt.subplots(1, len(bundles), figsize=(6 * len(bundles), 5), squeeze=False, constrained_layout=True)
    for ax, name in zip(axes.flat, bundles):
        subset_data = chart_data[chart_data.experiment == name]
        pivot = subset_data.pivot(index="split", columns="traffic", values="records").fillna(0).reindex(["train", "validation", "test"])
        bottom = np.zeros(3)
        for label, color in zip(["BENIGN", "Known attack", "Held-out attack"], [BLUE, RED, GOLD]):
            if label in pivot:
                ax.bar(pivot.index, pivot[label], bottom=bottom, label=label, color=color, width=.6)
                bottom += pivot[label].to_numpy()
        for i, n in enumerate(bottom):
            ax.text(i, n, f"{int(n):,}", ha="center", va="bottom")
        ax.set_ylim(0, max(bottom) * 1.17)
        ax.set(title=name.replace("_", " ").title(), ylabel="Records")
        ax.legend(fontsize=9)
    save(fig, "05_split_distributions")

    records = pd.DataFrame([
        {"stage": "Original raw records", "records": summary["original_records"]},
        {"stage": "Valid labels", "records": summary["original_records"] - summary["invalid_label_records_removed"]},
        {"stage": "After conflicting-group removal", "records": summary["original_records"] - summary["invalid_label_records_removed"] - summary["conflicting_records_removed"]},
        {"stage": "Unique nonconflicting groups", "records": summary["eligible_unique_records"]},
        {"stage": "Category-aware sample", "records": len(metadata)},
        {"stage": "Standard experiment after preprocessing", "records": sum(len(v) for v in splits["standard"].values())},
    ])
    records.to_csv(output / "eda_record_counts.csv", index=False)
    fig, ax = plt.subplots(figsize=(11, 5), constrained_layout=True)
    bars = ax.barh(records.stage, records.records, color=BLUE)
    ax.invert_yaxis()
    ax.bar_label(bars, labels=[f"{n:,}" for n in records.records], padding=5)
    ax.set_xlim(0, records.records.max() * 1.2)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:,.0f}"))
    ax.set(title="Dataset record accounting", xlabel="Records")
    save(fig, "06_preprocessing_record_counts")
    return paths
