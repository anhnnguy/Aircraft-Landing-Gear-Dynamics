
"""
Validation C - Comparaison avec une solution analytique de référence
Modèle dynamique d'impact du train d'atterrissage à 1 DDL.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp

# 1. PARAMETRES DU MODELE

m = 816.5                  # Masse équivalente (kg)
k_c = 46680.0              # Raideur du ressort (N/m)
c_c = 7337.0               # Coefficient d'amortissement (N.s/m)
v_0 = 3.05                 # Vitesse initiale vers le bas (m/s)
g = 9.81                   # Accélération gravitationnelle (m/s²)

z_0 = 0.0                  # Position initiale (m)
t_fin = 2.0                # Durée de simulation (s)
nb_points = 4001           # Nombre de points de calcul

max_step = 0.001
rtol = 1e-8
atol = 1e-10

temps = np.linspace(0.0, t_fin, nb_points)

# 2. PARAMETRES DE LA SOLUTION ANALYTIQUE

omega_n = np.sqrt(k_c / m)
zeta = c_c / (2.0 * np.sqrt(m * k_c))

if zeta >= 1.0:
    raise ValueError(
        "La solution analytique utilisée nécessite un régime sous-amorti (zeta < 1)."
    )

omega_d = omega_n * np.sqrt(1.0 - zeta**2)
z_eq = m * g / k_c

A = z_0 - z_eq
B = (v_0 + zeta * omega_n * A) / omega_d

# 3. FONCTION DE LA SOLUTION ANALYTIQUE

def solution_analytique(t):
    """
    Calcule la position et la vitesse analytiques
    pendant la phase de contact.
    """

    exponentielle = np.exp(-zeta * omega_n * t)

    cosinus = np.cos(omega_d * t)
    sinus = np.sin(omega_d * t)

    z = z_eq + exponentielle * (A * cosinus + B * sinus)

    vz = exponentielle * (
        (-zeta * omega_n * A + omega_d * B) * cosinus
        + (-zeta * omega_n * B - omega_d * A) * sinus
    )

    return z, vz

# 4. MODELE NUMERIQUE
def equations_mouvement(t, etat):
    """
    Equations du mouvement avec contact unilatéral.

    z > 0 : compression du train d'atterrissage.
    z <= 0 : absence de contact.
    """

    z, vz = etat

    if z > 0:
        force_contact = max(0.0, k_c * z + c_c * vz)
    else:
        force_contact = 0.0

    acceleration = g - force_contact / m

    return [vz, acceleration]


solution_numerique = solve_ivp(
    equations_mouvement,
    (0.0, t_fin),
    [z_0, v_0],
    t_eval=temps,
    max_step=max_step,
    rtol=rtol,
    atol=atol
)

if not solution_numerique.success:
    raise RuntimeError(solution_numerique.message)

z_numerique = solution_numerique.y[0]
vz_numerique = solution_numerique.y[1]

# 5. CALCUL DE LA SOLUTION ANALYTIQUE

z_analytique, vz_analytique = solution_analytique(temps)

# 6. VERIFICATION DE LA PHASE DE CONTACT

force_lineaire = k_c * z_numerique + c_c * vz_numerique

contact_actif = (
    (z_numerique > 0.0)
    & (force_lineaire > 0.0)
)

indices_contact = np.flatnonzero(contact_actif)

if len(indices_contact) == 0:
    raise RuntimeError("Aucune phase de contact détectée.")

indice_debut = indices_contact[0]

indices_invalides = np.flatnonzero(
    ~contact_actif[indice_debut:]
)

if len(indices_invalides) > 0:
    indice_fin = indice_debut + indices_invalides[0] - 1
else:
    indice_fin = len(temps) - 1

if indice_fin < indice_debut:
    raise RuntimeError("Intervalle de contact valide insuffisant.")

selection = slice(indice_debut, indice_fin + 1)

temps_comparaison = temps[selection]

z_num = z_numerique[selection]
vz_num = vz_numerique[selection]

z_ref = z_analytique[selection]
vz_ref = vz_analytique[selection]

# 7. CALCUL DES ERREURS

erreur_position = z_num - z_ref
erreur_vitesse = vz_num - vz_ref

erreur_position_absolue = np.abs(erreur_position)
erreur_vitesse_absolue = np.abs(erreur_vitesse)

erreur_position_max = np.max(erreur_position_absolue)
erreur_vitesse_max = np.max(erreur_vitesse_absolue)

erreur_position_rms = np.sqrt(np.mean(erreur_position**2))
erreur_vitesse_rms = np.sqrt(np.mean(erreur_vitesse**2))

# 8. EXPORT DES RESULTATS

dossier_resultats = Path(__file__).resolve().parent / "results"
dossier_resultats.mkdir(parents=True, exist_ok=True)

tableau_resultats = pd.DataFrame({
    "temps_s": temps_comparaison,
    "position_numerique_m": z_num,
    "position_analytique_m": z_ref,
    "erreur_position_m": erreur_position,
    "vitesse_numerique_m_s": vz_num,
    "vitesse_analytique_m_s": vz_ref,
    "erreur_vitesse_m_s": erreur_vitesse
})

tableau_resultats.to_csv(
    dossier_resultats / "reference_comparison.csv",
    index=False
)

# 9. AFFICHAGE DES RESULTATS

print("\n" + "=" * 70)
print("VALIDATION C - COMPARAISON AVEC UNE SOLUTION ANALYTIQUE")
print("=" * 70)

print(f"Fréquence propre non amortie       : {omega_n:.6f} rad/s")
print(f"Taux d'amortissement               : {zeta:.6f}")
print(f"Fréquence propre amortie           : {omega_d:.6f} rad/s")
print(f"Position d'équilibre statique      : {z_eq:.6f} m")

print("-" * 70)

print(f"Début de comparaison               : {temps_comparaison[0]:.6f} s")
print(f"Fin de comparaison                 : {temps_comparaison[-1]:.6f} s")

print("-" * 70)

print(f"Erreur maximale de position        : {erreur_position_max:.12e} m")
print(f"Erreur RMS de position              : {erreur_position_rms:.12e} m")

print(f"Erreur maximale de vitesse         : {erreur_vitesse_max:.12e} m/s")
print(f"Erreur RMS de vitesse               : {erreur_vitesse_rms:.12e} m/s")

print("=" * 70)

if indice_fin == len(temps) - 1:
    print("La phase de contact est maintenue sur toute la simulation.")
else:
    print("Une perte de contact a été détectée.")
    print("La comparaison est limitée à la phase de contact valide.")

print("\nFichier généré : reference_comparison.csv")

# 10. GRAPHIQUE DE COMPARAISON DES POSITIONS

plt.figure(figsize=(10, 6))

plt.plot(
    temps_comparaison,
    z_num * 1000,
    label="Solution numérique",
    linewidth=2
)

plt.plot(
    temps_comparaison,
    z_ref * 1000,
    "--",
    label="Solution analytique",
    linewidth=2
)

plt.xlabel("Temps (s)")
plt.ylabel("Compression (mm)")
plt.title("Comparaison des positions : numérique et analytique")
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(
    dossier_resultats / "reference_position.png",
    dpi=300
)

# 11. GRAPHIQUE DE COMPARAISON DES VITESSES

plt.figure(figsize=(10, 6))

plt.plot(
    temps_comparaison,
    vz_num,
    label="Solution numérique",
    linewidth=2
)

plt.plot(
    temps_comparaison,
    vz_ref,
    "--",
    label="Solution analytique",
    linewidth=2
)

plt.xlabel("Temps (s)")
plt.ylabel("Vitesse (m/s)")
plt.title("Comparaison des vitesses : numérique et analytique")
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(
    dossier_resultats / "reference_velocity.png",
    dpi=300
)

# 12. GRAPHIQUE DES ERREURS

fig, axes = plt.subplots(2, 1, figsize=(10, 8))

axes[0].plot(
    temps_comparaison,
    erreur_position_absolue * 1000,
    linewidth=1.5
)

axes[0].set_ylabel("Erreur de position (mm)")
axes[0].set_title("Erreur absolue sur la position")
axes[0].grid(True)

axes[1].plot(
    temps_comparaison,
    erreur_vitesse_absolue,
    linewidth=1.5
)

axes[1].set_xlabel("Temps (s)")
axes[1].set_ylabel("Erreur de vitesse (m/s)")
axes[1].set_title("Erreur absolue sur la vitesse")
axes[1].grid(True)

plt.tight_layout()

plt.savefig(
    dossier_resultats / "reference_errors.png",
    dpi=300
)

plt.show()

print("\nGraphiques générés :")
print("- reference_position.png")
print("- reference_velocity.png")
print("- reference_errors.png")

print(f"\nDossier des résultats : {dossier_resultats}")
