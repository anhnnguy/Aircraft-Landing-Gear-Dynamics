from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = ROOT / "literature_data" / "liu_2023_figure10_summary.csv"
RESULTS_DIR = ROOT / "results"

RESULTS_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA_FILE)

# Relative difference between simulation and test peak loads
df["relative_peak_difference_percent"] = (
    df["peak_difference_kN"] / df["Tmax_kN"] * 100
)

# Save the calculated results
df.to_csv(
    RESULTS_DIR / "liu_2023_figure10_analysis.csv",
    index=False
)

# --------------------------------------------------
# Figure 1: Peak load comparison
# --------------------------------------------------

for component in ["V", "L"]:
    subset = df[df["component"] == component]

    labels = [
        f"Case {row.case}\n{row.location}"
        for row in subset.itertuples()
    ]

    x = range(len(subset))
    width = 0.36

    plt.figure(figsize=(10, 6))

    plt.bar(
        [i - width / 2 for i in x],
        subset["Smax_kN"],
        width,
        label="Simulation"
    )

    plt.bar(
        [i + width / 2 for i in x],
        subset["Tmax_kN"],
        width,
        label="Drop test"
    )

    plt.xticks(list(x), labels)
    plt.ylabel("Maximum load (kN)")
    plt.title(
        f"Liu et al. (2023) - Figure 10 - "
        f"{'Vertical' if component == 'V' else 'Longitudinal'} loads"
    )

    plt.grid(axis="y", alpha=0.3)
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        RESULTS_DIR / f"figure10_peak_comparison_{component}.png",
        dpi=300
    )

    plt.close()

# --------------------------------------------------
# Figure 2: Relative peak difference
# --------------------------------------------------

for component in ["V", "L"]:
    subset = df[df["component"] == component]

    labels = [
        f"Case {row.case}\n{row.location}"
        for row in subset.itertuples()
    ]

    plt.figure(figsize=(10, 6))

    plt.bar(
        labels,
        subset["relative_peak_difference_percent"]
    )

    plt.axhline(0, linewidth=1)
    plt.ylabel("Relative peak difference (%)")
    plt.title(
        f"Relative peak-load difference - "
        f"{'Vertical' if component == 'V' else 'Longitudinal'} loads"
    )

    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        RESULTS_DIR / f"figure10_relative_error_{component}.png",
        dpi=300
    )

    plt.close()

print("\nFIGURE 10 ANALYSIS")
print("=" * 60)

print(
    df[
        [
            "case",
            "location",
            "component",
            "relative_peak_difference_percent",
            "max_abs_difference_kN",
            "delta_tpeak_s"
        ]
    ].to_string(index=False)
)

print("\nResults saved in:", RESULTS_DIR)