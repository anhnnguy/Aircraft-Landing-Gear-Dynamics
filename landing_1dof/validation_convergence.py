
"""
VALIDATION A - CONVERGENCE NUMERIQUE
Aircraft Landing Gear Dynamics

Objective:
Verify numerical convergence of the 1-DOF landing impact model
by varying the maximum integration step.

Base parameters:
m  = 816.5 kg
kc = 46680 N/m
cc = 7337 N.s/m
v0 = 3.05 m/s
g  = 9.81 m/s²
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar

# 1. PHYSICAL PARAMETERS

m = 816.5
kc = 46680.0
cc = 7337.0
v0 = 3.05
g = 9.81

t0 = 0.0
tfin = 2.0

z0 = 0.0
zdot0 = v0

y0 = [z0, zdot0]

# 2. OUTPUT DIRECTORY

# Results folder located inside landing_impact_model
BASE_DIR = Path(__file__).resolve().parent

RESULTS_DIR = BASE_DIR / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# 3. EQUATIONS OF MOTION

def equations(t, y):

    z, zdot = y

    if z > 0:
        Fc = max(0.0, kc * z + cc * zdot)
    else:
        Fc = 0.0

    zddot = g - Fc / m

    return [zdot, zddot]

# 4. MAXIMUM VALUE WITH LOCAL OPTIMIZATION

def find_maximum(t, values, function):

    # Initial maximum from evaluation grid
    idx = np.argmax(values)

    # Handle maximum at boundaries
    if idx == 0 or idx == len(t) - 1:
        return values[idx], t[idx]

    # Local optimization around the detected maximum
    result = minimize_scalar(
        lambda time: -function(time),
        bounds=(t[idx - 1], t[idx + 1]),
        method="bounded",
        options={"xatol": 1e-12}
    )

    t_max = result.x
    value_max = function(t_max)

    # Compare with grid value
    if values[idx] > value_max:
        return values[idx], t[idx]

    return value_max, t_max

# 5. SIMULATION FUNCTION

def run_simulation(max_step, rtol, atol):

    solution = solve_ivp(
        equations,
        (t0, tfin),
        y0,
        method="DOP853",
        rtol=rtol,
        atol=atol,
        max_step=max_step,
        dense_output=True
    )

    if not solution.success:
        raise RuntimeError(solution.message)

    # Evaluation grid used to bracket extrema
    t = np.linspace(t0, tfin, 20001)

    z, zdot = solution.sol(t)

    # Contact force
    Fc = np.where(
        z > 0,
        np.maximum(0.0, kc * z + cc * zdot),
        0.0
    )

    # Acceleration
    zddot = g - Fc / m

    # Continuous functions
    def position(time):
        return solution.sol(time)[0]

    def contact_force(time):

        z_local, zdot_local = solution.sol(time)

        if z_local > 0:
            return max(
                0.0,
                kc * z_local + cc * zdot_local
            )

        return 0.0

    def acceleration(time):

        return g - contact_force(time) / m

    # Maximum compression
    z_max, t_compression = find_maximum(
        t,
        z,
        position
    )

    # Maximum contact force
    F_max, t_force = find_maximum(
        t,
        Fc,
        contact_force
    )

    # Maximum absolute acceleration
    acc_max, t_acceleration = find_maximum(
        t,
        np.abs(zddot),
        lambda time: abs(acceleration(time))
    )

    return {
        "max_step": max_step,
        "rtol": rtol,
        "atol": atol,
        "compression_mm": z_max * 1000,
        "force_kN": F_max / 1000,
        "acceleration": acc_max,
        "time_s": t_compression,
        "time_force_s": t_force,
        "time_acceleration_s": t_acceleration
    }
# 6. CONVERGENCE TEST
step_values = [
    0.010,
    0.005,
    0.0025,
    0.00125,
    0.000625
]

# Solver tolerances kept constant
rtol = 1e-10
atol = 1e-12

results = []

print("=" * 100)
print("NUMERICAL CONVERGENCE STUDY - 1 DOF MODEL")
print("=" * 100)

for step in step_values:

    result = run_simulation(
        max_step=step,
        rtol=rtol,
        atol=atol
    )

    results.append(result)

    print(
        f"max_step = {step:.6f} s | "
        f"Compression = {result['compression_mm']:.9f} mm | "
        f"Force = {result['force_kN']:.9f} kN | "
        f"Acceleration = {result['acceleration']:.9f} m/s² | "
        f"Time = {result['time_s']:.9f} s"
    )

# 7. CONVERGENCE ERRORS

df = pd.DataFrame(results)

# Finest-step simulation used as numerical reference
reference = df.iloc[-1]

parameters = [
    "compression_mm",
    "force_kN",
    "acceleration",
    "time_s"
]

for column in parameters:

    error_column = f"error_{column}_percent"

    denominator = abs(reference[column])

    if denominator > 0:

        df[error_column] = (
            abs(df[column] - reference[column])
            / denominator
            * 100
        )

    else:
        df[error_column] = 0.0

# 8. DISPLAY AND EXPORT RESULTS

print("\n" + "=" * 100)
print("CONVERGENCE RESULTS")
print("=" * 100)

print(df.to_string(index=False))

csv_path = RESULTS_DIR / "convergence_results.csv"

df.to_csv(csv_path, index=False)

print(f"\nResults exported to: {csv_path}")

# 9. CONVERGENCE PLOTS

plot_parameters = [
    ("compression_mm", "Maximum compression (mm)"),
    ("force_kN", "Maximum contact force (kN)"),
    ("acceleration", "Maximum acceleration (m/s²)"),
    ("time_s", "Time of maximum compression (s)")
]

fig, axes = plt.subplots(2, 2, figsize=(12, 8))

for ax, (column, label) in zip(axes.flat, plot_parameters):

    ax.plot(
        df["max_step"],
        df[column],
        marker="o"
    )

    ax.set_xlabel("Maximum integration step (s)")
    ax.set_ylabel(label)
    ax.set_title(label)
    ax.invert_xaxis()
    ax.grid(True)

plt.suptitle("Numerical Convergence - 1 DOF Model")
plt.tight_layout()

convergence_path = RESULTS_DIR / "convergence_analysis.png"

fig.savefig(
    convergence_path,
    dpi=300,
    bbox_inches="tight"
)

plt.close(fig)

print(f"Convergence plot saved to: {convergence_path}")


# 10. RELATIVE ERROR PLOTS

fig, axes = plt.subplots(2, 2, figsize=(12, 8))

error_columns = [
    "error_compression_mm_percent",
    "error_force_kN_percent",
    "error_acceleration_percent",
    "error_time_s_percent"
]

for ax, column, (_, label) in zip(
    axes.flat,
    error_columns,
    plot_parameters
):

    errors = df[column].to_numpy()
    errors = np.maximum(errors, 1e-15)

    ax.plot(
        df["max_step"],
        errors,
        marker="o"
    )

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Maximum integration step (s)")
    ax.set_ylabel("Relative error (%)")
    ax.set_title(label)
    ax.invert_xaxis()
    ax.grid(True, which="both")

plt.suptitle("Relative Numerical Errors - 1 DOF Model")
plt.tight_layout()

error_path = RESULTS_DIR / "convergence_errors.png"

fig.savefig(
    error_path,
    dpi=300,
    bbox_inches="tight"
)

plt.close(fig)

print(f"Error plot saved to: {error_path}")


# 11. FINAL MESSAGE

print("\n" + "=" * 100)
print("CONVERGENCE STUDY COMPLETED")
print("=" * 100)

print(f"All results are saved in: {RESULTS_DIR}")
