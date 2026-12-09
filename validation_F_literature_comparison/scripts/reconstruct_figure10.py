
from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# PATHS

ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT / "literature_data" / "liu_2023_figure10_data"
RESULTS_DIR = ROOT / "results"

RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# LOAD DATA

cases = {
    1: pd.read_csv(DATA_DIR / "case_1_landing_loads.csv"),
    2: pd.read_csv(DATA_DIR / "case_2_landing_loads.csv"),
    3: pd.read_csv(DATA_DIR / "case_3_landing_loads.csv"),
}

# RECONSTRUCT FIGURE 10

fig, axes = plt.subplots(
    3, 2,
    figsize=(12, 9.5),
    dpi=150
)

subplots_cfg = [
    (1, "WA", "(a)"),
    (1, "GC", "(b)"),
    (2, "WA", "(c)"),
    (2, "GC", "(d)"),
    (3, "WA", "(e)"),
    (3, "GC", "(f)"),
]

results = []

for idx, (case, mode, tag) in enumerate(subplots_cfg):

    ax = axes[idx // 2, idx % 2]

    df = cases[case]
    t = df["Time_s"].values

    s_v = df[f"S{case}_{mode}_V_kN"].values
    s_l = df[f"S{case}_{mode}_L_kN"].values

    t_v = df[f"T{case}_{mode}_V_kN"].values
    t_l = df[f"T{case}_{mode}_L_kN"].values

    if not (
        len(t) == len(s_v) == len(s_l)
        == len(t_v) == len(t_l)
    ):
        raise ValueError(
            f"Data length mismatch: Case {case}, {mode}"
        )

    # Plot vertical and longitudinal loads
    ax.plot(
        t, s_v,
        color="#0a11aa",
        linestyle="-",
        linewidth=1.6,
        label=f"S{case}-{mode}-V"
    )

    ax.plot(
        t, s_l,
        color="#34bb30",
        linestyle="-.",
        linewidth=1.4,
        label=f"S{case}-{mode}-L"
    )

    ax.plot(
        t, t_v,
        color="#d18a56",
        linestyle="--",
        linewidth=1.6,
        label=f"T{case}-{mode}-V"
    )

    ax.plot(
        t, t_l,
        color="#a66d66",
        linestyle=":",
        linewidth=1.6,
        label=f"T{case}-{mode}-L"
    )

    # Axis formatting
    ax.set_xlim(0.0, 0.55)
    ax.set_ylim(-100, 240)

    ax.set_xticks(
        [0.0, 0.1, 0.2, 0.3, 0.4, 0.5]
    )

    ax.set_yticks([-100, 0, 100, 200])

    ax.set_xlabel(f"{tag} Time (s)")
    ax.set_ylabel("Landing Loads (kN)")

    ax.legend(
        frameon=False,
        loc="upper right",
        fontsize=8.5
    )

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # ERROR ANALYSIS

    for component, s_arr, t_arr in [
        ("V", s_v, t_v),
        ("L", s_l, t_l)
    ]:

        idx_s = np.argmax(s_arr)
        idx_t = np.argmax(t_arr)

        s_max = s_arr[idx_s]
        t_s = t[idx_s]

        t_max = t_arr[idx_t]
        t_t = t[idx_t]

        max_abs_err = np.max(
            np.abs(s_arr - t_arr)
        )

        peak_diff = s_max - t_max

        dt_peak = t_s - t_t

        relative_peak_error = (
            peak_diff / t_max * 100
            if abs(t_max) > 1e-9
            else np.nan
        )

        results.append({
            "Case": case,
            "Location": mode,
            "Component": component,

            "S_max_kN": s_max,
            "t_S_max_s": t_s,

            "T_max_kN": t_max,
            "t_T_max_s": t_t,

            "max_abs_difference_kN": max_abs_err,
            "peak_difference_kN": peak_diff,

            "relative_peak_error_percent":
                relative_peak_error,

            "delta_tpeak_s": dt_peak
        })

# SAVE RECONSTRUCTED FIGURE

plt.tight_layout()

fig.savefig(
    RESULTS_DIR / "reconstructed_figure10.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

# SAVE ERROR ANALYSIS

df_results = pd.DataFrame(results)

df_results.to_csv(
    RESULTS_DIR / "figure10_error_analysis.csv",
    index=False
)

print("\nFIGURE 10 - ERROR ANALYSIS")
print("=" * 90)

print(
    df_results.round(3).to_string(index=False)
)

print("\nFiles saved in:", RESULTS_DIR)
