
"""
Modele dynamique du train d'atterrissage - 2 DDL
Aircraft Landing Gear Dynamics

Deux masses :
- ms : masse suspendue (fuselage equivalent)
- mu : masse non suspendue (roue et essieu)

Convention :
- Axe vertical Oz positif vers le bas.
- zs et zu sont mesures par rapport a l'equilibre statique.
- Le contact pneu-sol est unilateral.
"""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from scipy.integrate import solve_ivp

# 1. PARAMETRES DU MODELE

# Masses (kg)
ms = 680.0
mu = 18.0

# Amortisseur (valeurs provisoires pour tester le programme)
# A remplacer par les valeurs definitives de ks et cs.
ks = 46680.0       # N/m
cs = 7337.0        # N.s/m

# Pneu
kt = 412000.0      # N/m
ct = 0.0           # N.s/m

# Conditions initiales
v0 = 3.05          # m/s, vitesse verticale descendante

# Temps de simulation
t_fin = 2.0        # s
nb_points = 4001
t_eval = np.linspace(0.0, t_fin, nb_points)

# 2. CONDITIONS INITIALES

# Etat initial :
# y = [zs, vs, zu, vu]

y0 = [
    0.0,    # zs initial (m)
    v0,     # vitesse initiale de la masse suspendue (m/s)
    0.0,    # zu initial (m)
    v0      # vitesse initiale de la masse non suspendue (m/s)
]

# 3. EQUATIONS DIFFERENTIELLES

def equations_2dof(t, y):

    # Variables d'etat
    zs, vs, zu, vu = y

    # Force de l'amortisseur
    Fs = ks * (zs - zu) + cs * (vs - vu)

    # Force du pneu avec contact unilateral
    if zu > 0.0:
        Ft = max(0.0, kt * zu + ct * vu)
    else:
        Ft = 0.0

    # Accelerations
    acc_s = -Fs / ms
    acc_u = (Fs - Ft) / mu

    return [vs, acc_s, vu, acc_u]

# 4. RESOLUTION NUMERIQUE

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
    raise RuntimeError("Echec de la resolution numerique : " + solution.message)

# 5. EXTRACTION DES RESULTATS

t = solution.t

zs = solution.y[0]
vs = solution.y[1]

zu = solution.y[2]
vu = solution.y[3]

# Calcul des forces et des accelerations
Fs = np.zeros_like(t)
Ft = np.zeros_like(t)

acc_s = np.zeros_like(t)
acc_u = np.zeros_like(t)

for i in range(len(t)):

    Fs[i] = ks * (zs[i] - zu[i]) + cs * (vs[i] - vu[i])

    if zu[i] > 0.0:
        Ft[i] = max(0.0, kt * zu[i] + ct * vu[i])
    else:
        Ft[i] = 0.0

    acc_s[i] = -Fs[i] / ms
    acc_u[i] = (Fs[i] - Ft[i]) / mu

# 6. INDICATEURS PRINCIPAUX

compression_s_max = np.max(np.abs(zs))
compression_u_max = np.max(zu)

force_amortisseur_max = np.max(np.abs(Fs))
force_pneu_max = np.max(Ft)

acceleration_s_max = np.max(np.abs(acc_s))
acceleration_u_max = np.max(np.abs(acc_u))

print("=" * 60)
print("RESULTATS DU MODELE DYNAMIQUE 2 DDL")
print("=" * 60)

print(f"Compression maximale de la masse suspendue : {compression_s_max:.6f} m")
print(f"Compression maximale de la masse non suspendue : {compression_u_max:.6f} m")
print(f"Force maximale de l'amortisseur : {force_amortisseur_max:.2f} N")
print(f"Force maximale du pneu : {force_pneu_max:.2f} N")
print(f"Acceleration maximale de la masse suspendue : {acceleration_s_max:.4f} m/s2")
print(f"Acceleration maximale de la masse non suspendue : {acceleration_u_max:.4f} m/s2")

# 7. ENREGISTREMENT DES RESULTATS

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
    "force_amortisseur_N": Fs,
    "force_pneu_N": Ft
})

donnees.to_csv(
    dossier_resultats / "resultats_2dof.csv",
    index=False
)

# 8. GRAPHIQUES
# Positions
plt.figure(figsize=(10, 5))
plt.plot(t, zs, label="Masse suspendue")
plt.plot(t, zu, label="Masse non suspendue")
plt.xlabel("Temps (s)")
plt.ylabel("Deplacement (m)")
plt.title("Deplacements des deux masses")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig(dossier_resultats / "positions_2dof.png", dpi=300)
plt.show()

# Vitesses
plt.figure(figsize=(10, 5))
plt.plot(t, vs, label="Vitesse de la masse suspendue")
plt.plot(t, vu, label="Vitesse de la masse non suspendue")
plt.xlabel("Temps (s)")
plt.ylabel("Vitesse (m/s)")
plt.title("Vitesses des deux masses")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig(dossier_resultats / "vitesses_2dof.png", dpi=300)
plt.show()

# Accelerations
plt.figure(figsize=(10, 5))
plt.plot(t, acc_s, label="Masse suspendue")
plt.plot(t, acc_u, label="Masse non suspendue")
plt.xlabel("Temps (s)")
plt.ylabel("Acceleration (m/s2)")
plt.title("Accelerations des deux masses")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig(dossier_resultats / "accelerations_2dof.png", dpi=300)
plt.show()

# Forces
plt.figure(figsize=(10, 5))
plt.plot(t, Fs, label="Force de l'amortisseur")
plt.plot(t, Ft, label="Force du pneu")
plt.xlabel("Temps (s)")
plt.ylabel("Force (N)")
plt.title("Forces dans le train d'atterrissage")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig(dossier_resultats / "forces_2dof.png", dpi=300)
plt.show()

print("\nLes resultats ont ete enregistres dans le dossier results.")
