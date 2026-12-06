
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
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp

# ============================================================
# ORGANISATION DES DOSSIERS DE RESULTATS
# ============================================================

DOSSIER_SCRIPT = Path(__file__).resolve().parent

dossier_resultats = DOSSIER_SCRIPT / "results"

dossier_validation_A = dossier_resultats / "validation_A_convergence"
dossier_validation_B = dossier_resultats / "validation_B_equilibre_statique"
dossier_validation_C = dossier_resultats / "validation_C_bilan_energetique"
dossier_validation_D = dossier_resultats / "validation_D_sensibilite"

# Creation automatique des dossiers
for dossier in (
    dossier_resultats,
    dossier_validation_A,
    dossier_validation_B,
    dossier_validation_C,
    dossier_validation_D
):
    dossier.mkdir(parents=True, exist_ok=True)

print("Dossiers de resultats initialises.")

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

# 9. GRAPHIQUES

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

# ============================================================
# VALIDATION A - CONVERGENCE NUMERIQUE
# Aircraft Landing Gear Dynamics - 2 DDL
# ============================================================

print("\n" + "=" * 70)
print("VALIDATION A - CONVERGENCE NUMERIQUE")
print("=" * 70)

# 1. PARAMETRES DE CONVERGENCE

max_step_values = [
    0.002,
    0.001,
    0.0005,
    0.00025,
    0.000125,
    0.0000625
]

# Le dernier pas est utilise comme reference
max_step_reference = max_step_values[-1]

# Tolerances identiques pour toutes les simulations
rtol_validation = 1e-8
atol_validation = 1e-10


# 2. FONCTION DE CALCUL DES INDICATEURS

def calcul_indicateurs_convergence(max_step_test):

    sol = solve_ivp(
        equations_2dof,
        (0.0, t_fin),
        y0,
        method="RK45",
        t_eval=t_eval,
        max_step=max_step_test,
        rtol=rtol_validation,
        atol=atol_validation
    )

    if not sol.success:
        raise RuntimeError(
            "Echec de la simulation pour max_step = "
            + str(max_step_test)
        )

    # Extraction des variables
    zs_test = sol.y[0]
    vs_test = sol.y[1]

    zu_test = sol.y[2]
    vu_test = sol.y[3]

    # Calcul des forces et accelerations
    Fs_test = np.zeros_like(sol.t)
    Ft_test = np.zeros_like(sol.t)

    acc_s_test = np.zeros_like(sol.t)
    acc_u_test = np.zeros_like(sol.t)

    for i in range(len(sol.t)):

        Fs_test[i], Ft_test[i] = calcul_forces(
            zs_test[i],
            vs_test[i],
            zu_test[i],
            vu_test[i]
        )

        acc_s_test[i] = g - Fs_test[i] / ms

        acc_u_test[i] = (
            g + (Fs_test[i] - Ft_test[i]) / mu
        )

    # Compressions
    compression_s_test = np.maximum(
        zs_test - zu_test,
        0.0
    )

    compression_t_test = np.maximum(
        zu_test,
        0.0
    )

    # Indicateurs principaux
    indicateurs = {

        "max_step_s": max_step_test,

        "compression_amortisseur_m": np.max(
            compression_s_test
        ),

        "compression_pneu_m": np.max(
            compression_t_test
        ),

        "force_amortisseur_N": np.max(
            np.abs(Fs_test)
        ),

        "force_pneu_N": np.max(
            Ft_test
        ),

        "acceleration_s_m_s2": np.max(
            np.abs(acc_s_test)
        ),

        "acceleration_u_m_s2": np.max(
            np.abs(acc_u_test)
        )
    }

    return indicateurs


# 3. EXECUTION DES SIMULATIONS

resultats_convergence = []

for pas in max_step_values:

    print(
        f"\nSimulation avec max_step = {pas:.7f} s"
    )

    resultat = calcul_indicateurs_convergence(pas)

    resultats_convergence.append(resultat)

    print(
        f"Compression amortisseur : "
        f"{resultat['compression_amortisseur_m']:.8f} m"
    )

    print(
        f"Compression pneu : "
        f"{resultat['compression_pneu_m']:.8f} m"
    )

    print(
        f"Force amortisseur : "
        f"{resultat['force_amortisseur_N']:.4f} N"
    )

    print(
        f"Force pneu : "
        f"{resultat['force_pneu_N']:.4f} N"
    )

    print(
        f"Acceleration masse suspendue : "
        f"{resultat['acceleration_s_m_s2']:.6f} m/s2"
    )

    print(
        f"Acceleration masse non suspendue : "
        f"{resultat['acceleration_u_m_s2']:.6f} m/s2"
    )


# 4. CREATION DU TABLEAU DES RESULTATS

df_convergence = pd.DataFrame(
    resultats_convergence
)

# Recuperation de la simulation de reference
reference = df_convergence.iloc[-1]


# 5. CALCUL DES ECARTS RELATIFS

colonnes_indicateurs = [
    "compression_amortisseur_m",
    "compression_pneu_m",
    "force_amortisseur_N",
    "force_pneu_N",
    "acceleration_s_m_s2",
    "acceleration_u_m_s2"
]

for colonne in colonnes_indicateurs:

    nom_erreur = "erreur_" + colonne + "_pourcent"

    df_convergence[nom_erreur] = (
        np.abs(
            df_convergence[colonne] - reference[colonne]
        )
        / abs(reference[colonne])
        * 100.0
    )


# 6. AFFICHAGE DES RESULTATS

print("\n")
print("=" * 70)
print("TABLEAU DES RESULTATS DE CONVERGENCE")
print("=" * 70)

print(
    df_convergence[
        ["max_step_s"] + colonnes_indicateurs
    ].to_string(index=False)
)

print("\n")
print("=" * 70)
print("ERREURS RELATIVES PAR RAPPORT A LA REFERENCE")
print("=" * 70)

colonnes_erreurs = [
    "erreur_" + colonne + "_pourcent"
    for colonne in colonnes_indicateurs
]

print(
    df_convergence[
        ["max_step_s"] + colonnes_erreurs
    ].to_string(index=False)
)


# 7. EXPORTATION CSV

df_convergence.to_csv(
    dossier_validation_A / "validation_A_convergence_results.csv",
    index=False
)

print(
    f"\nFichier CSV enregistre : "
    f"{dossier_validation_A / 'validation_A_convergence_results.csv'}"
)


# 8. GRAPHIQUE DE CONVERGENCE DES COMPRESSIONS

plt.figure(figsize=(10, 6))

plt.plot(
    df_convergence["max_step_s"],
    df_convergence["compression_amortisseur_m"],
    marker="o",
    label="Compression amortisseur"
)

plt.plot(
    df_convergence["max_step_s"],
    df_convergence["compression_pneu_m"],
    marker="s",
    label="Compression pneu"
)

plt.axhline(
    reference["compression_amortisseur_m"],
    linestyle="--",
    label="Reference amortisseur"
)

plt.axhline(
    reference["compression_pneu_m"],
    linestyle=":",
    label="Reference pneu"
)

plt.xlabel("Pas d'integration maximal (s)")
plt.ylabel("Compression maximale (m)")
plt.title("Validation A - Convergence des compressions")
plt.xscale("log")
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    dossier_validation_A / "validation_A_convergence_compressions.png",
    dpi=300
)


# 9. GRAPHIQUE DE CONVERGENCE DES FORCES

plt.figure(figsize=(10, 6))

plt.plot(
    df_convergence["max_step_s"],
    df_convergence["force_amortisseur_N"],
    marker="o",
    label="Force amortisseur"
)

plt.plot(
    df_convergence["max_step_s"],
    df_convergence["force_pneu_N"],
    marker="s",
    label="Force pneu"
)

plt.axhline(
    reference["force_amortisseur_N"],
    linestyle="--",
    label="Reference amortisseur"
)

plt.axhline(
    reference["force_pneu_N"],
    linestyle=":",
    label="Reference pneu"
)

plt.xlabel("Pas d'integration maximal (s)")
plt.ylabel("Force maximale (N)")
plt.title("Validation A - Convergence des forces")
plt.xscale("log")
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    dossier_validation_A / "validation_A_convergence_forces.png",
    dpi=300
)


# 10. GRAPHIQUE DES ERREURS RELATIVES

plt.figure(figsize=(11, 6))

for colonne in colonnes_erreurs:

    nom = colonne.replace(
        "erreur_", ""
    ).replace(
        "_pourcent", ""
    )

    plt.plot(
        df_convergence["max_step_s"][:-1],
        df_convergence[colonne][:-1],
        marker="o",
        label=nom
    )

plt.xlabel("Pas d'integration maximal (s)")
plt.ylabel("Erreur relative (%)")
plt.title("Validation A - Erreurs relatives de convergence")
plt.xscale("log")
plt.yscale("log")
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    dossier_validation_A / "validation_A_convergence_errors.png",
    dpi=300
)

plt.show()

print("\n" + "=" * 70)
print("VALIDATION A TERMINEE")
print("=" * 70)

print(
    "Les resultats et les graphiques ont ete "
    f"enregistres dans le dossier {dossier_validation_A}."
)


# ============================================================
# VALIDATION B - VERIFICATION DE L'EQUILIBRE STATIQUE
# ============================================================

print("\n")
print("=" * 65)
print("VALIDATION B - VERIFICATION DE L'EQUILIBRE STATIQUE")
print("=" * 65)


# 1. SOLUTIONS THEORIQUES A L'EQUILIBRE STATIQUE

# Compression theorique de l'amortisseur
compression_amortisseur_theorique = ms * g / ks

# Compression theorique du pneu
compression_pneu_theorique = (ms + mu) * g / kt

# Positions theoriques des deux masses
position_s_theorique = (
    compression_pneu_theorique
    + compression_amortisseur_theorique
)
position_u_theorique = compression_pneu_theorique


# 2. ESTIMATION NUMERIQUE SUR LES 10 DERNIERS POURCENTS

n_fin = max(10, int(0.10 * len(t)))

# Positions moyennes finales
zs_fin = np.mean(zs[-n_fin:])
zu_fin = np.mean(zu[-n_fin:])

# Compressions moyennes finales
compression_amortisseur_num = np.mean(
    (zs - zu)[-n_fin:]
)

compression_pneu_num = np.mean(
    zu[-n_fin:]
)


# 3. CALCUL DES ERREURS RELATIVES

def erreur_relative(valeur_num, valeur_theo):

    return (
        abs(valeur_num - valeur_theo)
        / abs(valeur_theo)
        * 100.0
    )


erreur_amortisseur = erreur_relative(
    compression_amortisseur_num,
    compression_amortisseur_theorique
)

erreur_pneu = erreur_relative(
    compression_pneu_num,
    compression_pneu_theorique
)

erreur_position_s = erreur_relative(
    zs_fin,
    position_s_theorique
)

erreur_position_u = erreur_relative(
    zu_fin,
    position_u_theorique
)


# 4. VERIFICATION DES VITESSES ET ACCELERATIONS FINALES

vitesse_s_fin = np.mean(np.abs(vs[-n_fin:]))
vitesse_u_fin = np.mean(np.abs(vu[-n_fin:]))

acceleration_s_fin = np.mean(np.abs(acc_s[-n_fin:]))
acceleration_u_fin = np.mean(np.abs(acc_u[-n_fin:]))


# 5. AFFICHAGE DES RESULTATS

print("\n--- COMPRESSION DE L'AMORTISSEUR ---")

print(
    f"Valeur theorique : "
    f"{compression_amortisseur_theorique:.8f} m"
)

print(
    f"Valeur numerique : "
    f"{compression_amortisseur_num:.8f} m"
)

print(f"Erreur relative : {erreur_amortisseur:.6e} %")


print("\n--- COMPRESSION DU PNEU ---")

print(
    f"Valeur theorique : "
    f"{compression_pneu_theorique:.8f} m"
)

print(
    f"Valeur numerique : "
    f"{compression_pneu_num:.8f} m"
)

print(f"Erreur relative : {erreur_pneu:.6e} %")


print("\n--- POSITIONS A L'EQUILIBRE ---")

print(
    f"Position theorique masse suspendue : "
    f"{position_s_theorique:.8f} m"
)

print(
    f"Position numerique masse suspendue : "
    f"{zs_fin:.8f} m"
)

print(f"Erreur relative : {erreur_position_s:.6e} %")


print(
    f"\nPosition theorique masse non suspendue : "
    f"{position_u_theorique:.8f} m"
)

print(
    f"Position numerique masse non suspendue : "
    f"{zu_fin:.8f} m"
)

print(f"Erreur relative : {erreur_position_u:.6e} %")


print("\n--- VERIFICATION DE LA STABILISATION ---")

print(
    f"Vitesse moyenne finale masse suspendue : "
    f"{vitesse_s_fin:.8e} m/s"
)

print(
    f"Vitesse moyenne finale masse non suspendue : "
    f"{vitesse_u_fin:.8e} m/s"
)

print(
    f"Acceleration moyenne finale masse suspendue : "
    f"{acceleration_s_fin:.8e} m/s2"
)

print(
    f"Acceleration moyenne finale masse non suspendue : "
    f"{acceleration_u_fin:.8e} m/s2"
)


# 6. EXPORTATION DES RESULTATS

resultats_validation = pd.DataFrame({

    "Grandeur": [
        "Compression amortisseur",
        "Compression pneu",
        "Position masse suspendue",
        "Position masse non suspendue"
    ],

    "Valeur_theorique_m": [
        compression_amortisseur_theorique,
        compression_pneu_theorique,
        position_s_theorique,
        position_u_theorique
    ],

    "Valeur_numerique_m": [
        compression_amortisseur_num,
        compression_pneu_num,
        zs_fin,
        zu_fin
    ],

    "Erreur_relative_pourcent": [
        erreur_amortisseur,
        erreur_pneu,
        erreur_position_s,
        erreur_position_u
    ]
})


resultats_validation.to_csv(
    dossier_validation_B / "validation_B_equilibre_statique.csv",
    index=False
)


# 7. GRAPHIQUE DE COMPARAISON THEORIE / SIMULATION

plt.figure(figsize=(10, 6))

plt.plot(
    t,
    zs - zu,
    label="Compression numerique de l'amortisseur"
)

plt.axhline(
    compression_amortisseur_theorique,
    linestyle="--",
    label="Compression theorique de l'amortisseur"
)

plt.plot(
    t,
    zu,
    label="Compression numerique du pneu"
)

plt.axhline(
    compression_pneu_theorique,
    linestyle="--",
    label="Compression theorique du pneu"
)

plt.xlabel("Temps (s)")
plt.ylabel("Compression (m)")
plt.title("Validation B - Equilibre statique")
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    dossier_validation_B / "validation_B_equilibre_statique.png",
    dpi=300
)

plt.show()

print("\nValidation B terminee.")
print(f"Les fichiers de validation ont ete enregistres dans {dossier_validation_B}.")


# ============================================================
# VALIDATION C - VERIFICATION DU BILAN ENERGETIQUE
# ============================================================

print("\n" + "=" * 65)
print("VALIDATION C - VERIFICATION DU BILAN ENERGETIQUE")
print("=" * 65)

# 1. Energies cinetiques
Ec_s = 0.5 * ms * vs**2
Ec_u = 0.5 * mu * vu**2
Ec = Ec_s + Ec_u

# 2. Energies elastiques
Ee_amortisseur = 0.5 * ks * (zs - zu)**2
Ee_pneu = 0.5 * kt * np.maximum(zu, 0)**2
Ee = Ee_amortisseur + Ee_pneu

# 3. Energie mecanique totale
E = Ec + Ee

# 4. Puissance du travail des forces de gravite
P_gravite = ms * g * vs + mu * g * vu

# Integration numerique par la methode des trapezes
W_gravite = np.concatenate((
    [0],
    np.cumsum(
        0.5 * (P_gravite[1:] + P_gravite[:-1]) * np.diff(t)
    )
))

# 5. Puissance dissipee par les amortisseurs
P_dissipation = cs * (vs - vu)**2

# Ajouter la dissipation du pneu si ct est non nul
P_dissipation += np.where(zu > 0, ct * vu**2, 0)

E_dissipee = np.concatenate((
    [0],
    np.cumsum(
        0.5 * (
            P_dissipation[1:] + P_dissipation[:-1]
        ) * np.diff(t)
    )
))

# 6. Verification du bilan energetique
E_initiale = E[0]

residu = E - E_initiale - W_gravite + E_dissipee

erreur_max = np.max(np.abs(residu))
erreur_relative = erreur_max / E_initiale * 100

print("\n--- ENERGIES INITIALES ---")
print(f"Energie cinetique initiale : {Ec[0]:.6f} J")
print(f"Energie elastique initiale : {Ee[0]:.6f} J")
print(f"Energie mecanique initiale : {E_initiale:.6f} J")

print("\n--- ENERGIES FINALES ---")
print(f"Energie cinetique finale : {Ec[-1]:.6f} J")
print(f"Energie elastique finale : {Ee[-1]:.6f} J")
print(f"Travail final de la gravite : {W_gravite[-1]:.6f} J")
print(f"Energie totale dissipee : {E_dissipee[-1]:.6f} J")

print("\n--- VERIFICATION DU BILAN ENERGETIQUE ---")
print(f"Residuel maximal : {erreur_max:.10e} J")
print(f"Erreur relative maximale : {erreur_relative:.10e} %")

# 7. Exportation des resultats
df_energy = pd.DataFrame({
    "Time (s)": t,
    "Kinetic energy (J)": Ec,
    "Elastic energy (J)": Ee,
    "Mechanical energy (J)": E,
    "Gravity work (J)": W_gravite,
    "Dissipated energy (J)": E_dissipee,
    "Energy residual (J)": residu
})

df_energy.to_csv(
    dossier_validation_C / "validation_C_energy_balance.csv",
    index=False
)

# 8. Graphique des energies
plt.figure(figsize=(10, 6))

plt.plot(t, Ec, label="Energie cinetique")
plt.plot(t, Ee, label="Energie elastique")
plt.plot(t, E, label="Energie mecanique totale")
plt.plot(t, W_gravite, label="Travail de la gravite")
plt.plot(t, E_dissipee, label="Energie dissipee")

plt.xlabel("Temps (s)")
plt.ylabel("Energie (J)")
plt.title("Validation C - Evolution des energies")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig(dossier_validation_C / "validation_C_energy_evolution.png", dpi=300)

# 9. Graphique du residu energetique
plt.figure(figsize=(10, 5))

plt.plot(t, residu, label="Residuel energetique")

plt.xlabel("Temps (s)")
plt.ylabel("Residuel (J)")
plt.title("Validation C - Residuel du bilan energetique")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig(dossier_validation_C / "validation_C_energy_residual.png", dpi=300)

plt.show()

print("\nValidation C terminee.")
print(f"Les fichiers de validation ont ete enregistres dans {dossier_validation_C}.")
# ============================================================
# VALIDATION D - ETUDE DE SENSIBILITE PARAMETRIQUE
# Aircraft Landing Gear Dynamics - 2 DDL
# ============================================================

print("\n" + "=" * 70)
print("VALIDATION D - ETUDE DE SENSIBILITE PARAMETRIQUE")
print("=" * 70)

# ------------------------------------------------------------
# 1. PARAMETRES DE REFERENCE
# ------------------------------------------------------------

parametres_base = {
    "ms": ms,
    "mu": mu,
    "ks": ks,
    "cs": cs,
    "kt": kt,
    "v0": v0
}

# Facteurs de variation par rapport aux valeurs de reference
facteurs_variation = [0.70, 0.85, 1.00, 1.15, 1.30]

# ------------------------------------------------------------
# 2. FONCTION DE SIMULATION POUR UN JEU DE PARAMETRES
# ------------------------------------------------------------

def simuler_sensibilite(parametres):

    ms_test = parametres["ms"]
    mu_test = parametres["mu"]
    ks_test = parametres["ks"]
    cs_test = parametres["cs"]
    kt_test = parametres["kt"]
    v0_test = parametres["v0"]

    # Conditions initiales
    y0_test = [0.0, v0_test, 0.0, v0_test]

    # Equations differentielles du modele 2 DDL
    def equations_test(t, y):

        zs, vs, zu, vu = y

        Fs = ks_test * (zs - zu) + cs_test * (vs - vu)

        if zu > 0:
            Ft = max(0.0, kt_test * zu + ct * vu)
        else:
            Ft = 0.0

        azs = g - Fs / ms_test
        azu = g + (Fs - Ft) / mu_test

        return [vs, azs, vu, azu]

    # Resolution numerique
    solution = solve_ivp(
        equations_test,
        [0, t_fin],
        y0_test,
        method="RK45",
        t_eval=t_eval,
        max_step=0.001,
        rtol=1e-8,
        atol=1e-10
    )

    if not solution.success:
        raise RuntimeError(
            "Echec de la simulation : " + solution.message
        )

    # Recuperation des variables
    zs = solution.y[0]
    vs = solution.y[1]
    zu = solution.y[2]
    vu = solution.y[3]

    # Calcul des forces
    Fs = ks_test * (zs - zu) + cs_test * (vs - vu)

    Ft = np.where(
        zu > 0,
        np.maximum(0.0, kt_test * zu + ct * vu),
        0.0
    )

    # Calcul des accelerations
    azs = g - Fs / ms_test
    azu = g + (Fs - Ft) / mu_test

    # Indicateurs de performance
    resultats = {
        "compression_amortisseur_m": np.max(zs - zu),
        "compression_pneu_m": np.max(zu),
        "force_amortisseur_N": np.max(np.abs(Fs)),
        "force_pneu_N": np.max(Ft),
        "acceleration_s_m_s2": np.max(np.abs(azs)),
        "acceleration_u_m_s2": np.max(np.abs(azu))
    }

    return resultats


# ------------------------------------------------------------
# 3. SIMULATION DE REFERENCE
# ------------------------------------------------------------

print("\nCalcul de la simulation de reference...")

resultats_reference = simuler_sensibilite(parametres_base)

print("\nResultats de reference :")

for nom, valeur in resultats_reference.items():
    print(f"{nom} : {valeur:.8f}")


# ------------------------------------------------------------
# 4. ETUDE DE SENSIBILITE PARAMETRE PAR PARAMETRE
# ------------------------------------------------------------

noms_parametres = {
    "ks": "Raideur de l'amortisseur",
    "cs": "Coefficient d'amortissement",
    "kt": "Raideur du pneu",
    "ms": "Masse suspendue",
    "mu": "Masse non suspendue",
    "v0": "Vitesse initiale"
}

noms_indicateurs = {
    "compression_amortisseur_m": "Compression amortisseur",
    "compression_pneu_m": "Compression pneu",
    "force_amortisseur_N": "Force amortisseur",
    "force_pneu_N": "Force pneu",
    "acceleration_s_m_s2": "Acceleration masse suspendue",
    "acceleration_u_m_s2": "Acceleration masse non suspendue"
}

resultats_sensibilite = []

for nom_parametre, valeur_base in parametres_base.items():

    print("\n" + "-" * 65)
    print("Parametre etudie :", noms_parametres[nom_parametre])
    print("-" * 65)

    for facteur in facteurs_variation:

        valeur_test = valeur_base * facteur

        # Copie des parametres de reference
        parametres_test = parametres_base.copy()

        # Modification d'un seul parametre
        parametres_test[nom_parametre] = valeur_test

        # Simulation
        resultats = simuler_sensibilite(parametres_test)

        ligne = {
            "parametre": nom_parametre,
            "nom_parametre": noms_parametres[nom_parametre],
            "facteur_variation": facteur,
            "variation_parametre_pourcent": (facteur - 1) * 100,
            "valeur_parametre": valeur_test
        }

        # Calcul de la variation des indicateurs
        for nom_indicateur, valeur in resultats.items():

            valeur_reference = resultats_reference[nom_indicateur]

            variation = (
                (valeur - valeur_reference)
                / abs(valeur_reference)
                * 100
            )

            ligne[nom_indicateur] = valeur
            ligne["variation_" + nom_indicateur] = variation

        resultats_sensibilite.append(ligne)

        print(
            f"Variation : {(facteur - 1) * 100:+.0f}% | "
            f"Valeur : {valeur_test:.4f}"
        )


# ------------------------------------------------------------
# 5. EXPORTATION DES RESULTATS CSV
# ------------------------------------------------------------

df_sensibilite = pd.DataFrame(resultats_sensibilite)

fichier_csv = dossier_validation_D / "validation_D_sensibilite_results.csv"

df_sensibilite.to_csv(
    fichier_csv,
    index=False,
    sep=";",
    decimal=","
)

print("\nFichier CSV enregistre :", fichier_csv)


# ------------------------------------------------------------
# 6. AFFICHAGE DES RESULTATS
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("TABLEAU DES RESULTATS DE SENSIBILITE")
print("=" * 70)

colonnes_affichage = [
    "parametre",
    "variation_parametre_pourcent",
    "compression_amortisseur_m",
    "compression_pneu_m",
    "force_amortisseur_N",
    "force_pneu_N",
    "acceleration_s_m_s2",
    "acceleration_u_m_s2"
]

print(
    df_sensibilite[colonnes_affichage].to_string(
        index=False,
        float_format=lambda x: f"{x:.6f}"
    )
)


# ------------------------------------------------------------
# 7. GRAPHIQUES DE SENSIBILITE
# ------------------------------------------------------------

indicateurs_variation = [
    "variation_compression_amortisseur_m",
    "variation_compression_pneu_m",
    "variation_force_amortisseur_N",
    "variation_force_pneu_N",
    "variation_acceleration_s_m_s2",
    "variation_acceleration_u_m_s2"
]

couleurs_legendes = [
    "Compression amortisseur",
    "Compression pneu",
    "Force amortisseur",
    "Force pneu",
    "Acceleration masse suspendue",
    "Acceleration masse non suspendue"
]

for nom_parametre in parametres_base.keys():

    donnees = df_sensibilite[
        df_sensibilite["parametre"] == nom_parametre
    ]

    plt.figure(figsize=(10, 6))

    for colonne, legende in zip(
        indicateurs_variation,
        couleurs_legendes
    ):

        plt.plot(
            donnees["variation_parametre_pourcent"],
            donnees[colonne],
            marker="o",
            linewidth=1.8,
            label=legende
        )

    plt.axhline(0, linestyle="--", linewidth=1)

    plt.xlabel("Variation du parametre (%)")
    plt.ylabel("Variation de l'indicateur (%)")

    plt.title(
        "Sensibilite du modele au parametre : "
        + noms_parametres[nom_parametre]
    )

    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()

    nom_fichier = (
        "validation_D_sensibilite_" + nom_parametre + ".png"
    )

    plt.savefig(
        dossier_validation_D / nom_fichier,
        dpi=300
    )

    plt.close()


# ------------------------------------------------------------
# 8. CONCLUSION
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("VALIDATION D TERMINEE")
print("=" * 70)

print(f"Les resultats ont ete enregistres dans le dossier {dossier_validation_D}.")
print("Six etudes de sensibilite ont ete realisees.")
print("Six graphiques ont ete generes.")