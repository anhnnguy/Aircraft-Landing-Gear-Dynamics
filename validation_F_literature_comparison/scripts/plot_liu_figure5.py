from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = ROOT / "literature_data" / "liu_2023_figure5_A1.csv"
OUTPUT_FILE = ROOT / "results" / "liu_2023_figure5_A1.png"

df = pd.read_csv(DATA_FILE)

plt.figure(figsize=(9, 6))

for branch, group in df.groupby("branch"):
    group = group.sort_values(
        "sprung_mass_travel_mm",
        ascending=(branch == "loading")
    )

    plt.plot(
        group["sprung_mass_travel_mm"],
        group["vertical_force_kN"],
        marker="o",
        markersize=4,
        linewidth=2,
        label=branch.capitalize()
    )

plt.xlabel("Sprung-mass travel (mm)")
plt.ylabel("Vertical force (kN)")
plt.title("Liu et al. (2023) – Figure 5 – Case A1")

plt.grid(True)
plt.legend()
plt.tight_layout()

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
plt.savefig(OUTPUT_FILE, dpi=300)
plt.show()

print(f"Figure saved to: {OUTPUT_FILE}")