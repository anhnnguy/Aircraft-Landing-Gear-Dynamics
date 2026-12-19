
# Nonlinear 2-DOF Landing Gear Dynamics Model

## 1. Overview

This section presents a nonlinear two-degree-of-freedom (2-DOF) model of an aircraft landing gear suspension system.

The model extends the previous linear 2-DOF model by introducing:

- A nonlinear suspension spring.
- A nonlinear suspension damper.
- A unilateral linear tire stiffness model.

The objective is to investigate how nonlinear spring and damping characteristics affect suspension compression, transmitted forces, and acceleration during an aircraft landing impact.

A parametric study is performed using ten simulation cases, ranging from the linear reference model to combined nonlinear configurations.

## 2. Mathematical Model

### 2.1. Degrees of Freedom

The system consists of two lumped masses:

- Sprung mass (`ms`): represents the aircraft structure supported by the landing gear.
- Unsprung mass (`mu`): represents the landing gear wheel and associated components.

The vertical displacement coordinates are defined as:

- `zs`: vertical displacement of the sprung mass.
- `zu`: vertical displacement of the unsprung mass.

The positive vertical direction is defined downward.

The relative suspension displacement and velocity are:

$$
x=z_s-z_u
$$

$$
v_{rel}=\dot z_s-\dot z_u
$$

### 2.2. Nonlinear Suspension Spring

The suspension spring force is represented by a cubic nonlinear model:

$$
F_{spring}=k_1x+k_3x^3
$$

where:

- $k_1$: linear stiffness coefficient (N/m).
- $k_3$: cubic nonlinear stiffness coefficient (N/m³).
- $x$: relative suspension displacement (m).

The cubic term allows the model to represent a stiffness that increases with suspension compression.

### 2.3. Nonlinear Suspension Damper

The damping force is described by:

$$
F_{damper}=c_1v_{rel}+c_2|v_{rel}|v_{rel}
$$

where:

- $c_1$: linear damping coefficient (N·s/m).
- $c_2$: nonlinear damping coefficient (N·s²/m²).
- $v_{rel}$: relative suspension velocity (m/s).

The quadratic velocity-dependent term introduces nonlinear damping behaviour.

### 2.4. Total Suspension Force

The total force transmitted by the suspension is:

$$
F_s=F_{spring}+F_{damper}
$$

Therefore:

$$
F_s=k_1x+k_3x^3+c_1v_{rel}
+c_2|v_{rel}|v_{rel}
$$

### 2.5. Tire Force

The tire is modelled as a unilateral linear spring:

$$
F_t=\max(0,k_tz_u+c_t\dot z_u)
$$

where:

- $k_t$: tire stiffness (N/m).
- $c_t$: tire damping coefficient (N·s/m).

A negative tire force is not permitted, representing the inability of the tire to pull the ground.

For the current simulations, $c_t=0$.

### 2.6. Equations of Motion

Applying Newton's second law to both masses gives:

**Sprung mass:**

$$
m_s\ddot z_s=m_sg-F_s
$$

**Unsprung mass:**

$$
m_u\ddot z_u=m_ug+F_s-F_t
$$

The state-space equations are:

$$
\dot z_s=v_s
$$

$$
\dot v_s=g-\frac{F_s}{m_s}
$$

$$
\dot z_u=v_u
$$

$$
\dot v_u=g+\frac{F_s-F_t}{m_u}
$$

## 3. Simulation Parameters

The baseline physical parameters are retained from the previous linear 2-DOF model.

| Parameter | Symbol | Value | Unit |
|---|---|---:|---|
| Sprung mass | $m_s$ | 680 | kg |
| Unsprung mass | $m_u$ | 18 | kg |
| Linear suspension stiffness | $k_1$ | 46,680 | N/m |
| Linear damping coefficient | $c_1$ | 7,337 | N·s/m |
| Tire stiffness | $k_t$ | 412,000 | N/m |
| Tire damping coefficient | $c_t$ | 0 | N·s/m |
| Gravitational acceleration | $g$ | 9.807 | m/s² |
| Initial downward velocity | $v_0$ | 3.05 | m/s |
| Simulation duration | $T$ | 2.0 | s |
| Number of time samples | - | 4,001 | - |

### 3.1. Initial Conditions

The initial state is:

$$ [z_s,v_s,z_u,v_u]_0 = [0,v_0,0,v_0] $$

Both masses initially have the same downward velocity.

## 4. Nonlinear Parameter Definition

To define the nonlinear coefficients systematically, two dimensionless parameters are introduced:

$$
\alpha=\frac{k_3x_{ref}^2}{k_1}
$$

$$
\beta=\frac{c_2v_{ref}}{c_1}
$$

where:

- $x_{ref}=0.263268$ m: reference suspension compression from the linear model.
- $v_{ref}=3.05$ m/s: reference velocity.

The nonlinear coefficients are calculated as:

$$
k_3=\frac{\alpha k_1}{x_{ref}^2}
$$

$$
c_2=\frac{\beta c_1}{v_{ref}}
$$

Three nonlinear intensity levels are considered:

- Weak: 0.10
- Medium: 0.25
- Strong: 0.50

These values are selected for a parametric investigation. They are hypothetical modelling parameters and are not experimentally identified coefficients.

## 5. Parametric Study

Ten simulation cases are investigated.

| Case | Spring nonlinearity $\alpha$ | Damping nonlinearity $\beta$ | Configuration |
|---|---:|---:|---|
| Case 0 | 0 | 0 | Linear reference |
| Case 1 | 0.10 | 0 | Weak nonlinear spring |
| Case 2 | 0.25 | 0 | Medium nonlinear spring |
| Case 3 | 0.50 | 0 | Strong nonlinear spring |
| Case 4 | 0 | 0.10 | Weak nonlinear damping |
| Case 5 | 0 | 0.25 | Medium nonlinear damping |
| Case 6 | 0 | 0.50 | Strong nonlinear damping |
| Case 7 | 0.10 | 0.10 | Combined weak nonlinearities |
| Case 8 | 0.25 | 0.25 | Combined medium nonlinearities |
| Case 9 | 0.50 | 0.50 | Combined strong nonlinearities |

## 6. Numerical Method

The differential equations are solved using Python and the `solve_ivp` function from SciPy.

Numerical integration settings:

| Setting | Value |
|---|---|
| Integration method | RK45 |
| Maximum time step | 0.001 s |
| Relative tolerance | $10^{-8}$ |
| Absolute tolerance | $10^{-10}$ |
| Simulation duration | 2.0 s |
| Output samples | 4,001 |

The implementation uses:

- NumPy for numerical calculations.
- SciPy for numerical integration.
- Pandas for data processing and CSV export.
- Matplotlib for result visualization.

## 7. Simulation Results

### 7.1. Summary of All Simulation Cases

| Case | Maximum suspension compression (m) | Maximum tire compression (m) | Maximum suspension force (kN) | Maximum tire force (kN) |
|---|---:|---:|---:|---:|
| Case 0 – Linear | 0.263268 | 0.053701 | 21.799 | 22.125 |
| Case 1 – Spring weak | 0.257758 | 0.053768 | 21.838 | 22.153 |
| Case 2 – Spring medium | 0.250775 | 0.053877 | 21.900 | 22.197 |
| Case 3 – Spring strong | 0.241384 | 0.054083 | 22.016 | 22.282 |
| Case 4 – Damping weak | 0.255407 | 0.055970 | 22.675 | 23.060 |
| Case 5 – Damping medium | 0.244898 | 0.059004 | 23.854 | 24.310 |
| Case 6 – Damping strong | 0.230098 | 0.063267 | 25.526 | 26.066 |
| Case 7 – Combined weak | 0.250512 | 0.056023 | 22.705 | 23.081 |
| Case 8 – Combined medium | 0.235400 | 0.059109 | 23.915 | 24.353 |
| Case 9 – Combined strong | 0.216809 | 0.063430 | 25.618 | 26.133 |

### 7.2. Maximum Acceleration

| Case | Maximum sprung-mass acceleration (m/s²) | Maximum unsprung-mass acceleration (m/s²) |
|---|---:|---:|
| Case 0 | 22.251 | 131.185 |
| Case 1 | 22.308 | 131.185 |
| Case 2 | 22.399 | 131.185 |
| Case 3 | 22.569 | 131.185 |
| Case 4 | 23.538 | 128.545 |
| Case 5 | 25.273 | 125.039 |
| Case 6 | 27.731 | 120.249 |
| Case 7 | 23.583 | 128.545 |
| Case 8 | 25.362 | 125.039 |
| Case 9 | 27.866 | 120.249 |

### 7.3. Parametric Study Plots

The following plots are generated automatically by the simulation script:

**Maximum suspension compression**

`results/figures/parametric_suspension_compression.png`

**Maximum suspension force**

`results/figures/parametric_suspension_force.png`

**Maximum sprung-mass acceleration**

`results/figures/parametric_sprung_acceleration.png`

**Energy balance validation**

`results/figures/parametric_energy_error.png`

## 8. Discussion

### 8.1. Effect of Nonlinear Spring Stiffness

Increasing the nonlinear spring coefficient reduces the maximum suspension compression.

For the strong nonlinear spring case (Case 3), maximum suspension compression decreases from 0.263268 m to 0.241384 m compared with the linear reference.

This corresponds to an approximate reduction of 8.3%.

However, the maximum suspension force increases slightly.

This behaviour indicates that nonlinear spring stiffening limits suspension travel while increasing the force transmitted through the suspension system.

### 8.2. Effect of Nonlinear Damping

Increasing nonlinear damping also reduces suspension compression.

For Case 6, maximum suspension compression decreases to 0.230098 m, compared with 0.263268 m for the linear reference.

However, the maximum suspension force increases to approximately 25.53 kN.

The sprung-mass acceleration also increases from 22.25 m/s² to 27.73 m/s².

This demonstrates the trade-off between limiting suspension displacement and reducing the acceleration transmitted to the aircraft structure.

### 8.3. Combined Nonlinear Behaviour

Case 9 combines strong nonlinear spring and damping characteristics.

Compared with the linear reference:

- Maximum suspension compression decreases from 0.263268 m to 0.216809 m.
- Maximum suspension force increases from 21.80 kN to 25.62 kN.
- Maximum sprung-mass acceleration increases from 22.25 m/s² to 27.87 m/s².

The maximum suspension compression is reduced by approximately 17.6%.

These results highlight the importance of balancing suspension travel, transmitted forces, and aircraft structural acceleration when selecting nonlinear suspension characteristics.

## 9. Energy Balance Validation

An energy balance validation is performed to assess the numerical consistency of the model.

The total mechanical energy, including accumulated damping dissipation, is defined as:

$$
E_{total}=E_k+E_s+E_t+E_g+E_d
$$

### 9.1. Kinetic Energy

$$
E_k=\frac12m_sv_s^2+\frac12m_uv_u^2
$$

### 9.2. Suspension Elastic Energy

$$
E_s=\frac12k_1x^2+\frac14k_3x^4
$$

### 9.3. Tire Elastic Energy

$$
E_t=\frac12k_t\max(z_u,0)^2
$$

### 9.4. Gravitational Potential Energy

With the downward-positive coordinate convention:

$$
E_g=-m_sgz_s-m_ugz_u
$$

### 9.5. Damping Dissipation

The accumulated energy dissipated by the nonlinear damper is:

$$
E_d(t)=\int_0^t
\left(c_1v_{rel}^2+c_2|v_{rel}|^3\right)d\tau
$$

### 9.6. Energy Residual

The energy residual is:

$$
R_E(t)=E_{total}(t)-E_{total}(0)
$$

The relative energy error is calculated using the initial total energy:

$$
\varepsilon_E(t)=
\frac{|R_E(t)|}{E_{total}(0)}\times100
$$

### 9.7. Validation Results

| Case | Maximum energy residual (J) | Maximum relative energy error (%) |
|---|---:|---:|
| Case 0 – Linear | 0.042387 | 0.001306 |
| Case 9 – Combined strong | 0.037531 | 0.001156 |

The maximum relative energy error is below 0.002% for both reported cases.

This indicates good numerical energy consistency for the linear reference and the strongly nonlinear configuration.

## 10. Tire Contact Verification

Tire-ground contact is modelled using a unilateral force condition:

$$
F_t=\max(0,k_tz_u+c_t\dot z_u)
$$

The simulation checks whether tire contact is lost after contact has initially been established.

No tire contact loss is detected in any of the ten simulation cases.

This confirms that the tire remains in contact with the ground throughout the simulated landing response under the investigated configurations.

## 11. Output Files

The simulation automatically exports time-history data, summary results, and figures.

Expected directory structure:

```text
results/
│
├── summary.csv
│
├── csv/
│   ├── case_0_linear.csv
│   ├── case_1_spring_weak.csv
│   ├── case_2_spring_medium.csv
│   ├── case_3_spring_strong.csv
│   ├── case_4_damping_weak.csv
│   ├── case_5_damping_medium.csv
│   ├── case_6_damping_strong.csv
│   ├── case_7_combined_weak.csv
│   ├── case_8_combined_medium.csv
│   └── case_9_combined_strong.csv
│
└── figures/
    ├── case_0_linear.png
    ├── case_1_spring_weak.png
    ├── case_2_spring_medium.png
    ├── case_3_spring_strong.png
    ├── case_4_damping_weak.png
    ├── case_5_damping_medium.png
    ├── case_6_damping_strong.png
    ├── case_7_combined_weak.png
    ├── case_8_combined_medium.png
    ├── case_9_combined_strong.png
    ├── parametric_suspension_compression.png
    ├── parametric_suspension_force.png
    ├── parametric_sprung_acceleration.png
    └── parametric_energy_error.png
```

## 12. Conclusion

The nonlinear 2-DOF landing gear model successfully extends the previous linear model by introducing cubic spring stiffness and nonlinear velocity-dependent damping.

The ten-case parametric study demonstrates that increasing nonlinear stiffness and damping reduces suspension travel but can increase the force transmitted to the aircraft structure and the sprung-mass acceleration.

The linear reference case reproduces the previous 2-DOF baseline results. Energy balance validation also shows a maximum relative error below 0.002% for the two reported validation cases.

The model therefore provides a numerical framework for investigating nonlinear suspension behaviour during landing impact.

**Next development step:** CAD modelling of the landing gear shock absorber assembly using SolidWorks, followed by geometric representation of the main mechanical components.
