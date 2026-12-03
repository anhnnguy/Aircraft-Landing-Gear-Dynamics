
"""
Modele dynamique du train d'atterrissage - 2 DDL
Aircraft Landing Gear Dynamics

Deux masses :
- ms : masse suspendue (fuselage equivalent)
- mu : masse non suspendue (roue et essieu)

Convention :
- Axe vertical Oz positif vers le bas.
- zs et zu sont mesures depuis le premier contact pneu-sol.
- zu > 0 : compression du pneu.
- La gravite est incluse explicitement.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp

# 1. PARAMETRES DU MODELE

# Masses (kg)
ms = 680.0
mu = 18.0

# Amortisseur (valeurs provisoires)
ks = 46680.0       # N/m
cs = 7337.0        # N.s/m

# Pneu
kt = 412000.0      # N/m
ct = 0.0           # N.s/m

# Gravite
g = 9.807          # m/s2

# Vitesse verticale initiale (m/s)
v0 = 3.05

# Temps de simulation
t_fin = 2.0
nb_points = 4001

t_eval = np.linspace(0.0, t_fin, nb_points)

# 2. CONDITIONS INITIALES

# Vecteur d'etat :
# y = [zs, vs, zu, vu]

y0 = [
    0.0,    # Position initiale de la masse suspendue (m)
    v0,     # Vitesse initiale de la masse suspendue (m/s)
    0.0,    # Position initiale de la masse non suspendue (m)
    v0      # Vitesse initiale de la masse non suspendue (m/s)
]

# 3. CALCUL DES FORCES

def calcul_forces(zs, vs, zu, vu):

    # Force de l'amortisseur
    Fs = ks * (zs - zu) + cs * (vs - vu)

    # Force de contact pneu-sol
    if zu > 0.0:
        Ft = max(0.0, kt * zu + ct * vu)
    else:
        Ft = 0.0

    return Fs, Ft

# 4. EQUATIONS DIFFERENTIELLES

def equations_2dof(t, y):

    # Variables d'etat
    zs, vs, zu, vu = y

    # Forces
    Fs, Ft = calcul_forces(zs, vs, zu, vu)

    # Accelerations avec gravite
    acc_s = g - Fs / ms
    acc_u = g + (Fs - Ft) / mu

    return [vs, acc_s, vu, acc_u]

# 5. RESOLUTION NUMERIQUE

solution = solve_ivp(
    equations_2dof,
    (0.0, t_fin),
    y0,
    method="RK45",
    t_eval=t_eval,
    max_step=0.001,
    rtol=1e-8,
    atol=1e-10
)

if not solution.success:
    raise RuntimeError(
        "Echec de la resolution numerique : " + solution.message
    )

# 6. EXTRACTION DES RESULTATS

t = solution.t

zs = solution.y[0]
vs = solution.y[1]

zu = solution.y[2]
vu = solution.y[3]

# Calcul des forces et accelerations
Fs = np.zeros_like(t)
Ft = np.zeros_like(t)

acc_s = np.zeros_like(t)
acc_u = np.zeros_like(t)

for i in range(len(t)):

    Fs[i], Ft[i] = calcul_forces(
        zs[i], vs[i], zu[i], vu[i]
    )

    acc_s[i] = g - Fs[i] / ms
    acc_u[i] = g + (Fs[i] - Ft[i]) / mu

# 7. INDICATEURS PRINCIPAUX

# Compression relative de l'amortisseur
compression_amortisseur = np.maximum(zs - zu, 0.0)

# Compression du pneu
compression_pneu = np.maximum(zu, 0.0)

compression_amortisseur_max = np.max(compression_amortisseur)
compression_pneu_max = np.max(compression_pneu)

force_amortisseur_max = np.max(np.abs(Fs))
force_pneu_max = np.max(Ft)

acceleration_s_max = np.max(np.abs(acc_s))
acceleration_u_max = np.max(np.abs(acc_u))

# Instant des maxima
temps_compression_amortisseur = t[
    np.argmax(compression_amortisseur)
]

temps_compression_pneu = t[
    np.argmax(compression_pneu)
]

print("=" * 60)
print("RESULTATS DU MODELE DYNAMIQUE 2 DDL")
print("=" * 60)

print(
    f"Compression maximale de l'amortisseur : "
    f"{compression_amortisseur_max:.6f} m"
)

print(
    f"Compression maximale du pneu : "
    f"{compression_pneu_max:.6f} m"
)

print(
    f"Force maximale de l'amortisseur : "
    f"{force_amortisseur_max:.2f} N"
)

print(
    f"Force maximale du pneu : "
    f"{force_pneu_max:.2f} N"
)

print(
    f"Acceleration maximale de la masse suspendue : "
    f"{acceleration_s_max:.4f} m/s2"
)

print(
    f"Acceleration maximale de la masse non suspendue : "
    f"{acceleration_u_max:.4f} m/s2"
)

print(
    f"Temps de compression maximale de l'amortisseur : "
    f"{temps_compression_amortisseur:.4f} s"
)

print(
    f"Temps de compression maximale du pneu : "
    f"{temps_compression_pneu:.4f} s"
)

# 8. ENREGISTREMENT DES RESULTATS

dossier_resultats = Path(__file__).parent / "results"
dossier_resultats.mkdir(exist_ok=True)

donnees = pd.DataFrame({
    "temps_s": t,

    "position_s_m": zs,
    "vitesse_s_m_s": vs,
    "acceleration_s_m_s2": acc_s,

    "position_u_m": zu,
    "vitesse_u_m_s": vu,
    "acceleration_u_m_s2": acc_u,

    "compression_amortisseur_m": compression_amortisseur,
    "compression_pneu_m": compression_pneu,

    "force_amortisseur_N": Fs,
    "force_pneu_N": Ft
})

donnees.to_csv(
    dossier_resultats / "resultats_2dof.csv",
    index=False
)


# ============================================================
# 9. GRAPHIQUES
# ============================================================

# 9.1 Positions
plt.figure(figsize=(10, 5))

plt.plot(t, zs, label="Masse suspendue")
plt.plot(t, zu, label="Masse non suspendue")

plt.xlabel("Temps (s)")
plt.ylabel("Deplacement (m)")
plt.title("Deplacements des deux masses")
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    dossier_resultats / "positions_2dof.png",
    dpi=300
)


# 9.2 Vitesses
plt.figure(figsize=(10, 5))

plt.plot(t, vs, label="Masse suspendue")
plt.plot(t, vu, label="Masse non suspendue")

plt.xlabel("Temps (s)")
plt.ylabel("Vitesse (m/s)")
plt.title("Vitesses des deux masses")
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    dossier_resultats / "vitesses_2dof.png",
    dpi=300
)


# 9.3 Accelerations
plt.figure(figsize=(10, 5))

plt.plot(t, acc_s, label="Masse suspendue")
plt.plot(t, acc_u, label="Masse non suspendue")

plt.xlabel("Temps (s)")
plt.ylabel("Acceleration (m/s2)")
plt.title("Accelerations des deux masses")
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    dossier_resultats / "accelerations_2dof.png",
    dpi=300
)


# 9.4 Forces
plt.figure(figsize=(10, 5))

plt.plot(t, Fs, label="Force de l'amortisseur")
plt.plot(t, Ft, label="Force du pneu")

plt.xlabel("Temps (s)")
plt.ylabel("Force (N)")
plt.title("Forces dans le train d'atterrissage")
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    dossier_resultats / "forces_2dof.png",
    dpi=300
)


# 9.5 Compressions
plt.figure(figsize=(10, 5))

plt.plot(
    t,
    compression_amortisseur,
    label="Compression de l'amortisseur"
)

plt.plot(
    t,
    compression_pneu,
    label="Compression du pneu"
)

plt.xlabel("Temps (s)")
plt.ylabel("Compression (m)")
plt.title("Compressions de l'amortisseur et du pneu")
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    dossier_resultats / "compressions_2dof.png",
    dpi=300
)

plt.show()

print("\nLes resultats ont ete enregistres dans le dossier results.")
