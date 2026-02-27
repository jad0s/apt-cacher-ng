#!/usr/bin/env python3

import sys
import pandas as pd
import matplotlib.pyplot as plt


def main(path):
    df = pd.read_json(path, lines=True)

    numeric_cols = [
        "duration_s",
        "rx_bytes",
        "tx_bytes",
        "start_time",
        "end_time"
    ]

    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df[~df["client_id"].isin(["pc3", "pc12"])]

    df["Scenario"] = df["experiment_id"].map({
        "before": "Without Cache",
        "after": "With Cache"
    })

    df["Scenario"] = pd.Categorical(
        df["Scenario"],
        categories=["Without Cache", "With Cache"],
        ordered=True
    )

    df["rx_MB"] = df["rx_bytes"] / (1024 * 1024)
    df["throughput_MBps"] = df["rx_MB"] / df["duration_s"]

    for op in ["update", "upgrade"]:
        subset = df[df["operation"] == op]

        median_duration = (
            subset.groupby("Scenario")["duration_s"]
            .median()
            .reindex(["Without Cache", "With Cache"])
        )

        median_duration.plot(kind="bar")
        plt.ylabel("Median Duration (seconds)")
        plt.title(f"Median {op.capitalize()} Time")
        plt.xticks(rotation=0)
        plt.tight_layout()
        plt.savefig(f"{op}_median_duration.png")
        plt.close()

    for op in ["update", "upgrade"]:
        subset = df[df["operation"] == op]

        slowest = (
            subset.groupby("Scenario")["duration_s"]
            .max()
            .reindex(["Without Cache", "With Cache"])
        )

        slowest.plot(kind="bar")
        plt.ylabel("Slowest Completion Time (seconds)")
        plt.title(f"Slowest PC - {op.capitalize()}")
        plt.xticks(rotation=0)
        plt.tight_layout()
        plt.savefig(f"{op}_slowest_pc.png")
        plt.close()

    for op in ["update", "upgrade"]:
        subset = df[df["operation"] == op]

        median_tp = (
            subset.groupby("Scenario")["throughput_MBps"]
            .median()
            .reindex(["Without Cache", "With Cache"])
        )

        median_tp.plot(kind="bar")
        plt.ylabel("Median Throughput (MB/s)")
        plt.title(f"Median Throughput - {op.capitalize()}")
        plt.xticks(rotation=0)
        plt.tight_layout()
        plt.savefig(f"{op}_median_throughput.png")
        plt.close()

    for op in ["update", "upgrade"]:
        subset = df[df["operation"] == op]

        pivot = subset.pivot_table(
            index="client_id",
            columns="Scenario",
            values="duration_s",
            aggfunc="median"
        )

        pivot = pivot.reindex(columns=["Without Cache", "With Cache"])

        pivot.plot(kind="bar")
        plt.ylabel("Duration (seconds)")
        plt.title(f"PC-by-PC Comparison - {op.capitalize()}")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(f"{op}_pc_comparison.png")
        plt.close()

    print("Graphs saved successfully.")
    print("Generated files:")
    print(" - update_median_duration.png")
    print(" - upgrade_median_duration.png")
    print(" - update_slowest_pc.png")
    print(" - upgrade_slowest_pc.png")
    print(" - update_median_throughput.png")
    print(" - upgrade_median_throughput.png")
    print(" - update_total_data.png")
    print(" - upgrade_total_data.png")
    print(" - update_pc_comparison.png")
    print(" - upgrade_pc_comparison.png")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 graph.py data.jsonl")
        sys.exit(1)

    main(sys.argv[1])
