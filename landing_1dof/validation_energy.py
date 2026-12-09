"""
Validation B - Vérification du bilan énergétique
Dynamique du train d'atterrissage - Modèle à 1 DDL

Objectif :
Vérifier le bilan énergétique du modèle d'impact
avec un ressort-amortisseur unilatéral.

L'énergie dissipée est intégrée comme une variable
d'état supplémentaire à l'aide de solve_ivp.
"""
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp
# 1. PARAMETRES DU MODELE
m0 = 1633.0
m = m0 / 2

k_c = 46680.0
c_c = 7337.0

v0 = 3.05
z0 = 0.0
g = 9.81

tfin = 2.0
n_points = 4001

DOSSIER_RESULTATS = Path(__file__).resolve().parent / "results"
DOSSIER_RESULTATS.mkdir(parents=True, exist_ok=True)

# 2. FORCE DE CONTACT

def force_contact(z, vz):
    """Calcule la force de contact unilatérale."""

    if z <= 0.0:
        return 0.0

    return max(0.0, k_c * z + c_c * vz)

# 3. EQUATIONS D'ETAT

def equations_etat(t, etat):
    """
    Variables d'état :
        z  : déplacement vertical (m)
        vz : vitesse verticale (m/s)
        D  : énergie dissipée (J)
    """

    z, vz, D = etat

    Fc = force_contact(z, vz)

    az = g - Fc / m

    # Puissance dissipée par l'amortisseur
    if Fc > 0.0:
        puissance_dissipee = c_c * vz**2
    else:
        puissance_dissipee = 0.0

    return [vz, az, puissance_dissipee]

# 4. DETECTION DU DECOLLAGE

def quitter_contact(t, etat):
    """Détecte la fin du contact avec le sol."""

    z, vz, D = etat

    if z <= 0.0:
        return -1.0

    return k_c * z + c_c * vz


quitter_contact.terminal = True
quitter_contact.direction = -1

# 5. SIMULATION NUMERIQUE

temps = np.linspace(0.0, tfin, n_points)

solution = solve_ivp(
    equations_etat,
    (temps[0], temps[-1]),
    [z0, v0, 0.0],
    t_eval=temps,
    events=quitter_contact,
    max_step=0.001,
    rtol=1e-8,
    atol=1e-10
)

temps = solution.t

z = solution.y[0]
vz = solution.y[1]
energie_dissipee = solution.y[2]

# 6. CALCUL DES ENERGIES

# Energie cinétique
energie_cinetique = 0.5 * m * vz**2

# Energie potentielle élastique
energie_elastique = 0.5 * k_c * z**2

# Travail de la pesanteur
travail_pesanteur = m * g * (z - z0)

# Energie cinétique initiale
energie_initiale = 0.5 * m * v0**2

# Résidu du bilan énergétique
residu_energetique = (
    energie_cinetique - energie_initiale
    + energie_elastique
    - travail_pesanteur
    + energie_dissipee
)

# Erreurs absolue et relative
erreur_absolue = np.abs(residu_energetique)

erreur_absolue_max = float(np.max(erreur_absolue))

erreur_relative_max = (
    erreur_absolue_max / energie_initiale * 100.0
)

# Instant du résidu maximal
indice_erreur = int(np.argmax(erreur_absolue))

temps_erreur_max = float(temps[indice_erreur])

# 7. VALEURS FINALES DES ENERGIES

energie_cinetique_finale = float(energie_cinetique[-1])
energie_elastique_finale = float(energie_elastique[-1])
travail_pesanteur_final = float(travail_pesanteur[-1])
energie_dissipee_finale = float(energie_dissipee[-1])

residu_final = float(residu_energetique[-1])

# 8. AFFICHAGE DES RESULTATS

print("\n" + "=" * 70)
print("VALIDATION DU BILAN ENERGETIQUE - MODELE A 1 DDL")
print("=" * 70)

print(f"Energie cinétique initiale       : {energie_initiale:.8f} J")
print(f"Energie cinétique finale         : {energie_cinetique_finale:.8f} J")
print(f"Energie élastique finale         : {energie_elastique_finale:.8f} J")
print(f"Travail de la pesanteur final    : {travail_pesanteur_final:.8f} J")
print(f"Energie dissipée finale          : {energie_dissipee_finale:.8f} J")

print("-" * 70)

print(f"Résidu absolu maximal            : {erreur_absolue_max:.8e} J")
print(f"Erreur relative maximale         : {erreur_relative_max:.8e} %")
print(f"Instant du résidu maximal        : {temps_erreur_max:.6f} s")
print(f"Résidu énergétique final         : {residu_final:.8e} J")

print("=" * 70)


# ============================================================
# 9. GRAPHIQUE DE L'EVOLUTION DES ENERGIES
# ============================================================

fig, ax = plt.subplots(figsize=(10, 6))

ax.plot(temps, energie_cinetique, label="Energie cinétique")
ax.plot(temps, energie_elastique, label="Energie élastique")
ax.plot(temps, travail_pesanteur, label="Travail de la pesanteur")
ax.plot(temps, energie_dissipee, label="Energie dissipée")

ax.set_title("Evolution des énergies pendant l'impact")
ax.set_xlabel("Temps [s]")
ax.set_ylabel("Energie [J]")

ax.grid(True, alpha=0.35)
ax.legend()
fig.tight_layout()

fig.savefig(
    DOSSIER_RESULTATS / "energy_evolution.png",
    dpi=200
)

plt.close(fig)

# 10. GRAPHIQUE DU RESIDU ENERGETIQUE

fig, ax = plt.subplots(figsize=(10, 5))

ax.plot(
    temps,
    residu_energetique,
    label="Résidu énergétique"
)

ax.axhline(
    0.0,
    linestyle="--",
    linewidth=1.2
)

ax.set_title("Résidu du bilan énergétique")
ax.set_xlabel("Temps [s]")
ax.set_ylabel("Résidu [J]")

ax.grid(True, alpha=0.35)
ax.legend()
fig.tight_layout()

fig.savefig(
    DOSSIER_RESULTATS / "energy_residual.png",
    dpi=200
)

plt.close(fig)

# 11. EXPORTATION DES RESULTATS AU FORMAT CSV

donnees = np.column_stack((
    temps,
    z,
    vz,
    energie_cinetique,
    energie_elastique,
    travail_pesanteur,
    energie_dissipee,
    residu_energetique
))

np.savetxt(
    DOSSIER_RESULTATS / "energy_balance_results.csv",
    donnees,
    delimiter=",",
    header=(
        "temps_s,"
        "deplacement_m,"
        "vitesse_m_s,"
        "energie_cinetique_J,"
        "energie_elastique_J,"
        "travail_pesanteur_J,"
        "energie_dissipee_J,"
        "residu_energetique_J"
    ),
    comments=""
)


print("\nFichiers générés :")
print("- energy_evolution.png")
print("- energy_residual.png")
print("- energy_balance_results.csv")

print(f"\nDossier des résultats : {DOSSIER_RESULTATS}")