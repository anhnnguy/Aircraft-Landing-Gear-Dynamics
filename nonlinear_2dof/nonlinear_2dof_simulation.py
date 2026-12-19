
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from scipy.integrate import solve_ivp, cumulative_trapezoid

# 1. PROJECT CONFIGURATION

OUTPUT_DIR = Path(__file__).resolve().parent / "results"
FIGURE_DIR = OUTPUT_DIR / "figures"
CSV_DIR = OUTPUT_DIR / "csv"

FIGURE_DIR.mkdir(parents=True, exist_ok=True)
CSV_DIR.mkdir(parents=True, exist_ok=True)

# 2. PHYSICAL PARAMETERS

params = {
    "ms": 680.0,
    "mu": 18.0,

    "k1": 46680.0,
    "c1": 7337.0,

    "kt": 412000.0,
    "ct": 0.0,

    "g": 9.807,
    "v0": 3.05,

    "t_end": 2.0,
    "n_points": 4001,

    "rtol": 1e-8,
    "atol": 1e-10,
    "max_step": 0.001,
}

# 3. NONLINEAR PARAMETER IDENTIFICATION

x_ref = 0.263268
v_ref = params["v0"]

k1 = params["k1"]
c1 = params["c1"]

# Dimensionless nonlinear coefficients
alpha_values = [0.10, 0.25, 0.50]
beta_values = [0.10, 0.25, 0.50]

def calculate_nonlinear_parameters(alpha, beta):

    k3 = alpha * k1 / x_ref**2
    c2 = beta * c1 / v_ref

    return k3, c2

# 4. NONLINEAR EQUATIONS OF MOTION

def nonlinear_landing_gear(t, X, p):

    # State variables
    zs, vs, zu, vu = X

    # Relative displacement and velocity
    x = zs - zu
    v_rel = vs - vu

    # Nonlinear spring force
    F_spring = (
        p["k1"] * x
        + p["k3"] * x**3
    )

    # Nonlinear damping force
    F_damper = (
        p["c1"] * v_rel
        + p["c2"] * abs(v_rel) * v_rel
    )

    # Total suspension force
    Fs = F_spring + F_damper

    # Unilateral tire contact
    Ft = max(
        0.0,
        p["kt"] * zu + p["ct"] * vu
    )

    # Equations of motion
    dzs = vs
    dvs = p["g"] - Fs / p["ms"]

    dzu = vu
    dvu = p["g"] + (Fs - Ft) / p["mu"]

    return [dzs, dvs, dzu, dvu]

# 5. SIMULATION FUNCTION

def simulate_case(case_name, alpha, beta):

    p = params.copy()

    # Calculate nonlinear coefficients
    k3, c2 = calculate_nonlinear_parameters(
        alpha, beta
    )

    p["k3"] = k3
    p["c2"] = c2

    # Initial conditions
    X0 = [
        0.0,
        p["v0"],
        0.0,
        p["v0"]
    ]

    # Time vector
    t_eval = np.linspace(
        0.0,
        p["t_end"],
        p["n_points"]
    )

    # Numerical integration
    sol = solve_ivp(
        nonlinear_landing_gear,
        [0.0, p["t_end"]],
        X0,
        args=(p,),
        method="RK45",
        t_eval=t_eval,
        rtol=p["rtol"],
        atol=p["atol"],
        max_step=p["max_step"]
    )

    if not sol.success:
        raise RuntimeError(
            f"Simulation failed for {case_name}: {sol.message}"
        )

    # Extract state variables
    zs, vs, zu, vu = sol.y

    # Relative variables
    x = zs - zu
    v_rel = vs - vu

    # Calculate forces
    F_spring = (
        p["k1"] * x
        + p["k3"] * x**3
    )

    F_damper = (
        p["c1"] * v_rel
        + p["c2"] * np.abs(v_rel) * v_rel
    )

    Fs = F_spring + F_damper

    Ft = np.maximum(
        0.0,
        p["kt"] * zu + p["ct"] * vu
    )

    # Calculate accelerations
    acc_s = p["g"] - Fs / p["ms"]

    acc_u = (
        p["g"] + (Fs - Ft) / p["mu"]
    )

     # ENERGY VALIDATION

    # 1. Kinetic energy
    E_kinetic = (
        0.5 * p["ms"] * vs**2
        + 0.5 * p["mu"] * vu**2
    )

    # 2. Suspension elastic energy
    E_suspension = (
        0.5 * p["k1"] * x**2
        + 0.25 * p["k3"] * x**4
    )

    # 3. Tire elastic energy
    E_tire = (
        0.5 * p["kt"] * np.maximum(zu, 0.0)**2
    )

    # 4. Gravitational potential energy
    E_gravity = (
        -p["ms"] * p["g"] * zs
        -p["mu"] * p["g"] * zu
    )

    # 5. Damping power
    P_damping = (
        p["c1"] * v_rel**2
        + p["c2"] * np.abs(v_rel)**3
    )

    # 6. Cumulative dissipated energy
    E_dissipated = cumulative_trapezoid(
        P_damping,
        sol.t,
        initial=0.0
    )

    # 7. Total mechanical energy + dissipated energy
    E_total = (
        E_kinetic
        + E_suspension
        + E_tire
        + E_gravity
        + E_dissipated
    )

    # 8. Initial energy
    E_initial = E_total[0]

    # 9. Energy balance residual
    E_residual = E_total - E_initial

    # Relative energy error
    energy_error_percent = (
        np.abs(E_residual) / E_initial * 100.0
    )

   # Contact status
    tire_contact = (
        p["kt"] * zu + p["ct"] * vu
        ) > 0.0

    # Save results
    df = pd.DataFrame({

        "time_s": sol.t,

        "zs_m": zs,
        "vs_m_s": vs,

        "zu_m": zu,
        "vu_m_s": vu,

        "suspension_compression_m": x,
        "relative_velocity_m_s": v_rel,

        "spring_force_N": F_spring,
        "damper_force_N": F_damper,
        "suspension_force_N": Fs,

        "tire_force_N": Ft,

        "acc_s_m_s2": acc_s,
        "acc_u_m_s2": acc_u,

        "kinetic_energy_J": E_kinetic,
        "suspension_energy_J": E_suspension,
        "tire_energy_J": E_tire,
        "gravity_energy_J": E_gravity,
        "dissipated_energy_J": E_dissipated,
        "total_energy_J": E_total,
        "energy_residual_J": E_residual,
        "energy_error_percent": energy_error_percent,

        "tire_contact": tire_contact

    })

    return df, p

# 6. POST-PROCESSING AND METRICS

def calculate_metrics(df, p, case_name, alpha, beta):

    compression = df["suspension_compression_m"]
    tire_compression = df["zu_m"]
    # Check tire contact loss after first contact
    contact = df["tire_contact"].to_numpy()
    contact_indices = np.flatnonzero(contact)

    contact_loss = (
        bool(np.any(~contact[contact_indices[0]:]))
        if contact_indices.size > 0
        else True
        )
    metrics = {

        "case": case_name,

        "alpha": alpha,
        "beta": beta,

        "k3_N_m3": p["k3"],
        "c2_N_s2_m2": p["c2"],

        "max_suspension_compression_m":
            compression.max(),

        "max_tire_compression_m":
            tire_compression.max(),

        "max_suspension_force_N":
            df["suspension_force_N"].max(),

        "max_tire_force_N":
            df["tire_force_N"].max(),

        "max_abs_acc_s_m_s2":
            df["acc_s_m_s2"].abs().max(),

        "max_abs_acc_u_m_s2":
            df["acc_u_m_s2"].abs().max(),

        "tire_contact_loss": contact_loss,

        "min_suspension_compression_m":
            compression.min(),
        
         "max_energy_residual_J":
            df["energy_residual_J"].abs().max(),

        "max_energy_error_percent":
            df["energy_error_percent"].max(),

    }

    return metrics

# 7. PLOT GENERATION

def plot_case(df, case_name):

    t = df["time_s"]

    fig, axes = plt.subplots(
        2, 2,
        figsize=(13, 9)
    )

    # Displacements
    axes[0, 0].plot(
        t, df["zs_m"],
        label="Sprung mass"
    )

    axes[0, 0].plot(
        t, df["zu_m"],
        label="Unsprung mass"
    )

    axes[0, 0].plot(
        t, df["suspension_compression_m"],
        label="Suspension compression"
    )

    axes[0, 0].set_title("Displacements")
    axes[0, 0].set_ylabel("Displacement (m)")
    axes[0, 0].legend()
    axes[0, 0].grid(True)

    # Velocities
    axes[0, 1].plot(
        t, df["vs_m_s"],
        label="Sprung mass"
    )

    axes[0, 1].plot(
        t, df["vu_m_s"],
        label="Unsprung mass"
    )

    axes[0, 1].plot(
        t, df["relative_velocity_m_s"],
        label="Relative velocity"
    )

    axes[0, 1].set_title("Velocities")
    axes[0, 1].set_ylabel("Velocity (m/s)")
    axes[0, 1].legend()
    axes[0, 1].grid(True)

    # Forces
    axes[1, 0].plot(
        t, df["suspension_force_N"],
        label="Suspension force"
    )

    axes[1, 0].plot(
        t, df["tire_force_N"],
        label="Tire force"
    )

    axes[1, 0].set_title("Forces")
    axes[1, 0].set_ylabel("Force (N)")
    axes[1, 0].set_xlabel("Time (s)")
    axes[1, 0].legend()
    axes[1, 0].grid(True)

    # Accelerations
    axes[1, 1].plot(
        t, df["acc_s_m_s2"],
        label="Sprung mass"
    )

    axes[1, 1].plot(
        t, df["acc_u_m_s2"],
        label="Unsprung mass"
    )

    axes[1, 1].set_title("Accelerations")
    axes[1, 1].set_ylabel("Acceleration (m/s²)")
    axes[1, 1].set_xlabel("Time (s)")
    axes[1, 1].legend()
    axes[1, 1].grid(True)

    fig.suptitle(
        f"Nonlinear Landing Gear - {case_name}"
    )

    plt.tight_layout()

    fig.savefig(
        FIGURE_DIR / f"{case_name}.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

# 8. PARAMETRIC STUDY - 10 CASES

cases = [
    ("case_0_linear", 0.0, 0.0),

    ("case_1_spring_weak", 0.10, 0.0),
    ("case_2_spring_medium", 0.25, 0.0),
    ("case_3_spring_strong", 0.50, 0.0),

    ("case_4_damping_weak", 0.0, 0.10),
    ("case_5_damping_medium", 0.0, 0.25),
    ("case_6_damping_strong", 0.0, 0.50),

    ("case_7_combined_weak", 0.10, 0.10),
    ("case_8_combined_medium", 0.25, 0.25),
    ("case_9_combined_strong", 0.50, 0.50)
]

# 9. RUN ALL SIMULATIONS

all_metrics = []

for case_name, alpha, beta in cases:

    print(f"\nRunning {case_name}...")

    df, p = simulate_case(
        case_name,
        alpha,
        beta
    )

    # Export time-history data
    df.to_csv(
        CSV_DIR / f"{case_name}.csv",
        index=False
    )

    # Generate figures
    plot_case(df, case_name)

    # Calculate metrics
    metrics = calculate_metrics(
        df,
        p,
        case_name,
        alpha,
        beta
    )

    all_metrics.append(metrics)

    print(
        f"Maximum suspension compression: "
        f"{metrics['max_suspension_compression_m']:.6f} m"
    )

    print(
        f"Maximum suspension force: "
        f"{metrics['max_suspension_force_N']:.2f} N"
    )

# 10. EXPORT SUMMARY

summary = pd.DataFrame(all_metrics)

summary.to_csv(
    OUTPUT_DIR / "summary.csv",
    index=False
)

print("\n===================================")
print("ALL SIMULATIONS COMPLETED")
print("===================================")

print(summary.to_string(index=False))

# PARAMETRIC STUDY - SUMMARY PLOTS

# 1. Maximum suspension compression
plt.figure(figsize=(12, 6))
plt.bar(
    summary["case"],
    summary["max_suspension_compression_m"]
)
plt.ylabel("Maximum suspension compression (m)")
plt.xlabel("Simulation case")
plt.title("Maximum Suspension Compression")
plt.xticks(rotation=45, ha="right")
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(
    FIGURE_DIR / "parametric_suspension_compression.png",
    dpi=300
)
plt.close()


# 2. Maximum suspension force
plt.figure(figsize=(12, 6))
plt.bar(
    summary["case"],
    summary["max_suspension_force_N"]
)
plt.ylabel("Maximum suspension force (N)")
plt.xlabel("Simulation case")
plt.title("Maximum Suspension Force")
plt.xticks(rotation=45, ha="right")
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(
    FIGURE_DIR / "parametric_suspension_force.png",
    dpi=300
)
plt.close()


# 3. Maximum sprung-mass acceleration
plt.figure(figsize=(12, 6))
plt.bar(
    summary["case"],
    summary["max_abs_acc_s_m_s2"]
)
plt.ylabel("Maximum absolute acceleration (m/s²)")
plt.xlabel("Simulation case")
plt.title("Maximum Sprung-Mass Acceleration")
plt.xticks(rotation=45, ha="right")
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(
    FIGURE_DIR / "parametric_sprung_acceleration.png",
    dpi=300
)
plt.close()


# 4. Maximum relative energy error
plt.figure(figsize=(12, 6))
plt.bar(
    summary["case"],
    summary["max_energy_error_percent"]
)
plt.ylabel("Maximum energy error (%)")
plt.xlabel("Simulation case")
plt.title("Energy Balance Validation")
plt.xticks(rotation=45, ha="right")
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(
    FIGURE_DIR / "parametric_energy_error.png",
    dpi=300
)
plt.close()

print("\nPARAMETRIC STUDY PLOTS EXPORTED SUCCESSFULLY")

