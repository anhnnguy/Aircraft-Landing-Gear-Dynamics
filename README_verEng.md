# Aircraft Landing Gear Dynamics

Modeling, dynamic simulation, and 3D CAD design of an aircraft landing gear shock absorber.

<p align="center">
  <img src="CAD_SolidWorks/Images/01_Assembly_Isometric.PNG" alt="Aircraft Landing Gear 3D Assembly" width="600"/>
</p>

### Modeling, dynamic simulation, and CAD design of an aircraft landing gear shock absorber

## 1. Project Overview

This project focuses on the modeling, dynamic simulation, and Computer-Aided Design (CAD) of a simplified aircraft landing gear system.

The objective is to study the dynamic behavior of a shock absorber during the landing phase, specifically analyzing displacements, transmitted forces, and accelerations of the system.

The project combines several approaches:
- 1 Degree-of-Freedom (1-DOF) dynamic modeling.
- 2 Degrees-of-Freedom (2-DOF) dynamic modeling.
- Development of a nonlinear 2-DOF model.
- Numerical validation and comparison with results from scientific literature.
- Geometric design of a simplified landing gear in SolidWorks.

## 2. Objectives

The main objectives are as follows:

- Understand the dynamic operation of a landing gear shock absorber.
- Develop mathematical models of increasing complexity.
- Simulate the system response during a landing impact.
- Study the influence of physical parameters on dynamic behavior.
- Verify the consistency of results through different validation methods.
- Design a 3D geometric representation of the landing gear.
- Link simulation results with mechanical design.

## 3. General Methodology

The project is organized into several stages:

1. Development of the 1-DOF dynamic model.
2. Extension to a 2-DOF dynamic model.
3. Development of a nonlinear 2-DOF model.
4. Numerical validations and literature comparisons.
5. CAD design of the landing gear components and assembly.
6. Documentation and organization of results.

## 4. Dynamic Modeling

### 4.1. 1-DOF Model

The first model represents the landing gear as a mass-spring-damper system.

It allows studying the dynamic response of the system upon ground contact.

The contact force is represented by a unilateral law:

$$F_c = \max(0, k_c z + c_c \dot{z})$$

where the vertical displacement $z$ is counted positively downward. The contact force is zero when the system is no longer in contact with the ground.

where:
- $k_c$: equivalent stiffness of the system.
- $c_c$: damping coefficient.
- $z$: vertical displacement.
- $\dot{z}$: vertical velocity.

**Reference Parameters:**

| Parameter | Value |
|---|---:|
| Equivalent mass $m$ | 816.5 kg |
| Stiffness $k_c$ | 46 680 N/m |
| Damping $c_c$ | 7 337 Ns/m |
| Initial velocity $v_0$ | 3.05 m/s |
| Gravitational acceleration $g$ | 9.81 m/s² |
| Simulation duration | 2 s |

**Key Results:**

| Quantity | Result |
|---|---:|
| Maximum compression | 292.619 mm |
| Time of maximum compression | 0.2245 s |
| Maximum force | 22.475 kN |
| Maximum absolute acceleration | 17.716 m/s² |
| Natural frequency | 7.5611 rad/s |
| Damping ratio | 0.5942 |

### 4.2. 2-DOF Model

The second model introduces two masses:
- A sprung mass representing part of the aircraft structure.
- An unsprung mass representing the wheel assembly and associated components.

The system includes:
- A spring and a damper representing the main shock absorber.
- A spring representing the tire stiffness.

**Reference Parameters:**

| Parameter | Value |
|---|---:|
| Sprung mass $m_s$ | 680 kg |
| Unsprung mass $m_u$ | 18 kg |
| Shock absorber stiffness $k_s$ | 46 680 N/m |
| Shock absorber damping $c_s$ | 7 337 Ns/m |
| Tire stiffness $k_t$ | 412 000 N/m |
| Tire damping $c_t$ | 0 Ns/m |
| Initial velocity $v_0$ | 3.05 m/s |

**Key Results:**

| Quantity | Result |
|---|---:|
| Maximum shock absorber compression | 263.268 mm |
| Maximum tire compression | 53.701 mm |
| Maximum shock absorber force | 21.799 kN |
| Maximum tire force | 22.125 kN |
| Maximum sprung mass acceleration | 22.251 m/s² |
| Maximum unsprung mass acceleration | 131.185 m/s² |
| Simulation duration | 2 s |
| Number of calculation points | 4001 |

### 4.3. Nonlinear 2-DOF Model

A nonlinear extension of the 2-DOF model was developed to study the behavior of the system under more complex simulation conditions.

This section allows studying the influence of different parameter configurations on:
- Shock absorber compression.
- Transmitted force.
- Dynamic response of the masses.
- Energy balance of the system.

Among the ten studied configurations, two representative cases are presented below: the reference case (Case 0) and a configuration combining several reinforced parameters (Case 9).

| Case | Description | Maximum Compression | Maximum Force |
|---|---|---:|---:|
| Case 0 | Reference configuration | 263.268 mm | 21.799 kN |
| Case 9 | Combined reinforced configuration | 216.809 mm | 25.618 kN |

The simulations are performed using `solve_ivp` from SciPy.

## 5. Model Validation

Several validation methods were used to verify the consistency of the numerical results.

### 5.1. Analytical Validation

The numerical results are compared with analytical solutions available for certain simplified configurations.

This comparison allows verifying the accuracy of the numerical integration.

### 5.2. Energy Validation

The energy balance is studied to verify consistency between:
- Initial kinetic energy.
- Elastic potential energy.
- Energy dissipated by damping.
- Numerical energy residual.

For the 2-DOF model, the energy residual obtained is on the order of 0.045 J, or approximately 0.001387% of the initial kinetic energy.

### 5.3. Comparison with Scientific Literature

A comparison with results published in scientific literature was also conducted.

Data extracted from Figure 10 of Liu et al. (2023) are used to compare load histories and evaluate the consistency of the trends obtained.

This step allows confronting the simulation results with external reference data.

## 6. 3D CAD Design & Technical Drawings (SolidWorks)

A simplified CAD model of the landing gear (10 parts, aerospace alloy steel **AISI 4340** and aluminum **7075-T6**) was created in **SolidWorks**, accompanied by 2D technical drawings (`.SLDDRW` / `.PDF`) and a universal **STEP AP214** export.

| Complete Assembly | Exploded View & Bill of Materials (BOM) |
| :---: | :---: |
| <img src="CAD_SolidWorks/Images/01_Assembly_Isometric.PNG" alt="Complete Assembly" width="400"/> | <img src="CAD_SolidWorks/Images/04_Exploded_View.PNG" alt="Exploded View" width="400"/> |

For more details on the mechanical architecture and technical drawings, see [`CAD_SolidWorks/README_verFrance.md`](CAD_SolidWorks/README_verFrance.md).

A simplified geometric design of the landing gear was created in **SolidWorks**.

The assembly notably includes:
- A wheel and its tire.
- A wheel axle.
- A main shock absorber body.
- A shock absorber piston.
- Torque links / connecting rods.
- Pins, bushings, and fasteners.

The design includes:
- 3D modeling of the components.
- Assembly of the different parts.
- Geometric verification of the assembly.
- Creation of technical views.
- Export of files in STEP and PDF formats.

The CAD files are organized in the `CAD/` folder.

> **Note:** This is a simplified academic design intended to illustrate the operation and architecture of a landing gear. It does not constitute a certified design for a real aeronautical application.

## 7. Tools and Technologies

| Tool / Technology | Usage |
|---|---|
| Python | Modeling and numerical simulation |
| NumPy | Numerical computation |
| SciPy | Solving differential equations |
| Matplotlib | Visualization of results |
| Pandas | Data processing and export |
| SolidWorks | 3D design and assembly |
| Git / GitHub | Version control and documentation |

## 8. Repository Structure

```text
Aircraft-Landing-Gear-Dynamics/
│
├── landing_1dof/
│   ├── ...
│   └── README.md
│
├── landing_2dof/
│   ├── ...
│   └── README.md
│
├── nonlinear_2dof/
│   ├── ...
│   └── README.md
│
├── validation_F_literature_comparison/
│   ├── literature_data/
│   └── ...
│
├── CAD/
│   ├── Parts/
│   ├── Assembly/
│   ├── STEP/
│   ├── Drawings/
│   └── README.md
│
├── MATLAB/
│
├── README.md
└── .gitignore
````
## 9. Installation and Execution

### Prerequisites

- Python 3.x
- NumPy
- SciPy
- Matplotlib
- Pandas

### Installing Libraries

```bash
pip install numpy scipy matplotlib pandas
```

The simulation scripts can then be executed from their respective folders.

Example:
```bash
python nonlinear_2dof_simulation.py
```

Numerical results, CSV files, and figures are saved in the output folders defined in the scripts.

## 10. Limitations and Perspectives

Despite the various validations carried out, several improvements can be considered:
- Develop a more detailed representation of tire behavior.
- Introduce more realistic damping laws.
- Study the influence of additional parameters.
- Improve the geometric representation of components.
- Study mechanical stresses in the parts.
- Perform a finite element analysis (FEA).
- Study the behavior of the system under different landing conditions.

## 11. Bibliographical References

1. Kang, B.-H., Jo, B.-H., Kim, B.-G., Hwang, J.-H., & Choi, S.-B. (2023).
   *Linear and Nonlinear Models for Drop Simulation of an Aircraft Landing Gear System with MR Dampers.*
   Actuators, 12(7), 287.
   https://doi.org/10.3390/act12070287

2. Liu, W., Wang, Y., & Ji, Y. (2023).
   *Landing Impact Load Analysis and Validation of a Civil Aircraft Nose Landing Gear.*
   Aerospace, 10(11), 953.
   https://doi.org/10.3390/aerospace10110953

## 12. Conclusion

This project made it possible to develop a progressive approach to the dynamic study of an aircraft landing gear, from a simplified 1-DOF model to a nonlinear 2-DOF model.

Numerical simulations, validations, and literature comparisons make it possible to evaluate the consistency of the developed models.

The CAD design completes this study by providing a geometric representation of the main components of the system.

This work thus constitutes a first approach combining mechanics, dynamics, numerical simulation, and computer-aided design in the aeronautical field.