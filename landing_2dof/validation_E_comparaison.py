"""
Validation E - Comparaison des modèles 1 DDL et 2 DDL
Aircraft Landing Gear Dynamics

Deux comparaisons sont réalisées :
E1 : paramètres originaux des deux modèles.
E2 : comparaison à masse totale identique (m_1DDL = ms + mu).

Le script est autonome : il ne modifie et n'importe pas les scripts principaux.
Convention : axe vertical positif vers le bas.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp

# 1. DOSSIERS

DOSSIER_SCRIPT = Path(__file__).resolve().parent
DOSSIER_VALIDATION = (
    DOSSIER_SCRIPT / "results" / "validation_E_comparaison"
)
DOSSIER_VALIDATION.mkdir(parents=True, exist_ok=True)

# 2. PARAMETRES COMMUNS ET PARAMETRES DES MODELES

g_1ddl = 9.81
g_2ddl = 9.807
v0 = 3.05
t_fin = 2.0
nb_points = 4001
t_eval = np.linspace(0.0, t_fin, nb_points)

# Modèle 1 DDL (configuration originale)
m_1ddl_original = 816.5
k_1ddl = 46680.0
c_1ddl = 7337.0

# Modèle 2 DDL (valeurs du modèle existant)
ms = 680.0
mu = 18.0
ks = 46680.0
cs = 7337.0
kt = 412000.0
ct = 0.0

m_total_2ddl = ms + mu
m_1ddl_masse_egale = m_total_2ddl

# Réglages numériques
METHOD = "RK45"
RTOL = 1e-8
ATOL = 1e-10
MAX_STEP_1DDL = 0.001
MAX_STEP_2DDL = 0.001

# 3. MODELE 1 DDL

def force_contact_1ddl(z, vz, k, c):
    """Force unilatérale ressort-amortisseur."""
    if z <= 0.0:
        return 0.0
    return max(0.0, k * z + c * vz)


def equation_1ddl(t, y, m, k, c):
    z, vz = y
    Fc = force_contact_1ddl(z, vz, k, c)
    az = g_1ddl - Fc / m
    return [vz, az]


def evenement_perte_contact(t, y, m, k, c):
    """
    Détecte l'annulation de la force ressort-amortisseur
    pendant la phase de décompression.
    """
    z, vz = y
    return k * z + c * vz


evenement_perte_contact.terminal = True
evenement_perte_contact.direction = -1


def simuler_1ddl(m):
    sol = solve_ivp(
        equation_1ddl,
        (0.0, t_fin),
        [0.0, v0],
        args=(m, k_1ddl, c_1ddl),
        method=METHOD,
        t_eval=t_eval,
        events=evenement_perte_contact,
        max_step=MAX_STEP_1DDL,
        rtol=RTOL,
        atol=ATOL
    )

    if not sol.success:
        raise RuntimeError(
            f"Echec de la simulation 1 DDL (m={m} kg) : {sol.message}"
        )

    z = sol.y[0]
    vz = sol.y[1]
    Fc = np.array([
        force_contact_1ddl(zi, vi, k_1ddl, c_1ddl)
        for zi, vi in zip(z, vz)
    ])
    az = g_1ddl - Fc / m

    return {
        "t": sol.t,
        "z": z,
        "vz": vz,
        "az": az,
        "Fc": Fc,
        "temps_fin": sol.t[-1],
        "perte_contact": bool(len(sol.t_events[0]) > 0)
    }

# 4. MODELE 2 DDL

def forces_2ddl(zs, vs, zu, vu):
    # Force interne de l'amortisseur (signée)
    Fs = ks * (zs - zu) + cs * (vs - vu)

    # Force unilatérale pneu-sol
    if zu > 0.0:
        Ft = max(0.0, kt * zu + ct * vu)
    else:
        Ft = 0.0

    return Fs, Ft


def equations_2ddl(t, y):
    zs, vs, zu, vu = y
    Fs, Ft = forces_2ddl(zs, vs, zu, vu)

    acc_s = g_2ddl - Fs / ms
    acc_u = g_2ddl + (Fs - Ft) / mu

    return [vs, acc_s, vu, acc_u]


def simuler_2ddl():
    y0 = [0.0, v0, 0.0, v0]

    sol = solve_ivp(
        equations_2ddl,
        (0.0, t_fin),
        y0,
        method=METHOD,
        t_eval=t_eval,
        max_step=MAX_STEP_2DDL,
        rtol=RTOL,
        atol=ATOL
    )

    if not sol.success:
        raise RuntimeError(
            f"Echec de la simulation 2 DDL : {sol.message}"
        )

    t = sol.t
    zs, vs, zu, vu = sol.y

    Fs = np.zeros_like(t)
    Ft = np.zeros_like(t)
    acc_s = np.zeros_like(t)
    acc_u = np.zeros_like(t)

    for i in range(len(t)):
        Fs[i], Ft[i] = forces_2ddl(
            zs[i], vs[i], zu[i], vu[i]
        )
        acc_s[i] = g_2ddl - Fs[i] / ms
        acc_u[i] = g_2ddl + (Fs[i] - Ft[i]) / mu

    return {
        "t": t,
        "zs": zs,
        "vs": vs,
        "zu": zu,
        "vu": vu,
        "acc_s": acc_s,
        "acc_u": acc_u,
        "Fs": Fs,
        "Ft": Ft,
        "compression_amortisseur": np.maximum(zs - zu, 0.0),
        "compression_pneu": np.maximum(zu, 0.0)
    }

# 5. OUTILS DE COMPARAISON

def maximum_absolu(x):
    return float(np.max(np.abs(x)))


def maximum_positif(x):
    return float(np.max(x))


def comparer_configuration(nom, masse_1ddl, resultat_2ddl):
    r1 = simuler_1ddl(masse_1ddl)
    r2 = resultat_2ddl

    # Intervalle temporel commun : le 1 DDL s'arrête à la perte de contact.
    t_commun = r1["t"]
    t2 = r2["t"]

    # Interpolation du 2 DDL sur les instants du 1 DDL
    zs = np.interp(t_commun, t2, r2["zs"])
    zu = np.interp(t_commun, t2, r2["zu"])
    acc_s = np.interp(t_commun, t2, r2["acc_s"])
    Fs = np.interp(t_commun, t2, r2["Fs"])
    Ft = np.interp(t_commun, t2, r2["Ft"])
    compression_amortisseur = np.interp(
        t_commun, t2, r2["compression_amortisseur"]
    )

    # Tableau temporel comparatif
    df = pd.DataFrame({
        "temps_s": t_commun,
        "deplacement_1ddl_m": r1["z"],
        "vitesse_1ddl_m_s": r1["vz"],
        "acceleration_1ddl_m_s2": r1["az"],
        "force_contact_1ddl_N": r1["Fc"],
        "position_masse_suspendue_2ddl_m": zs,
        "position_masse_non_suspendue_2ddl_m": zu,
        "compression_amortisseur_2ddl_m": compression_amortisseur,
        "force_amortisseur_2ddl_N": Fs,
        "force_pneu_2ddl_N": Ft,
        "acceleration_masse_suspendue_2ddl_m_s2": acc_s
    })

    fichier_csv = (
        DOSSIER_VALIDATION / f"validation_E_{nom}_series_temporelles.csv"
    )
    df.to_csv(fichier_csv, index=False)

    # Indicateurs : les grandeurs sont nommées séparément pour éviter
    # de présenter comme identiques des grandeurs physiquement différentes.
    indicateurs = {
        "comparaison": nom,
        "masse_1ddl_kg": masse_1ddl,
        "masse_totale_2ddl_kg": m_total_2ddl,
        "duree_commune_s": float(t_commun[-1]),
        "perte_contact_1ddl": r1["perte_contact"],
        "deplacement_max_1ddl_m": maximum_positif(r1["z"]),
        "position_max_masse_suspendue_2ddl_m": maximum_positif(zs),
        "position_max_masse_non_suspendue_2ddl_m": maximum_positif(zu),
        "compression_max_amortisseur_2ddl_m": maximum_positif(
            compression_amortisseur
        ),
        "force_contact_max_1ddl_N": maximum_positif(r1["Fc"]),
        "force_pneu_max_2ddl_N": maximum_positif(Ft),
        "force_amortisseur_max_abs_2ddl_N": maximum_absolu(Fs),
        "acceleration_max_abs_1ddl_m_s2": maximum_absolu(r1["az"]),
        "acceleration_max_abs_masse_suspendue_2ddl_m_s2": maximum_absolu(
            acc_s
        )
    }

    # --------------------------------------------------------
    # Graphique 1 : déplacements / compressions
    # --------------------------------------------------------
    plt.figure(figsize=(10, 6))
    plt.plot(t_commun, r1["z"], label="Déplacement 1 DDL")
    plt.plot(t_commun, zs, label="Position masse suspendue 2 DDL")
    plt.plot(t_commun, zu, label="Position masse non suspendue 2 DDL")
    plt.plot(
        t_commun,
        compression_amortisseur,
        label="Compression relative amortisseur 2 DDL"
    )
    plt.xlabel("Temps (s)")
    plt.ylabel("Déplacement / compression (m)")
    plt.title(f"Validation E - Déplacements - {nom}")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(
        DOSSIER_VALIDATION / f"validation_E_{nom}_deplacements.png",
        dpi=300
    )
    plt.close()

    # --------------------------------------------------------
    # Graphique 2 : forces
    # --------------------------------------------------------
    plt.figure(figsize=(10, 6))
    plt.plot(t_commun, r1["Fc"], label="Force de contact 1 DDL")
    plt.plot(t_commun, Ft, label="Force pneu-sol 2 DDL")
    plt.plot(t_commun, Fs, label="Force interne amortisseur 2 DDL")
    plt.xlabel("Temps (s)")
    plt.ylabel("Force (N)")
    plt.title(f"Validation E - Forces - {nom}")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(
        DOSSIER_VALIDATION / f"validation_E_{nom}_forces.png",
        dpi=300
    )
    plt.close()

    # --------------------------------------------------------
    # Graphique 3 : accélérations
    # --------------------------------------------------------
    plt.figure(figsize=(10, 6))
    plt.plot(t_commun, r1["az"], label="Accélération 1 DDL")
    plt.plot(t_commun, acc_s, label="Accélération masse suspendue 2 DDL")
    plt.xlabel("Temps (s)")
    plt.ylabel("Accélération (m/s²)")
    plt.title(f"Validation E - Accélérations - {nom}")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(
        DOSSIER_VALIDATION / f"validation_E_{nom}_accelerations.png",
        dpi=300
    )
    plt.close()

    print(f"\n--- {nom.upper()} ---")
    for cle, valeur in indicateurs.items():
        print(f"{cle} : {valeur}")

    print(f"CSV enregistré : {fichier_csv}")
    return indicateurs

# 6. EXECUTION DES DEUX COMPARAISONS

print("=" * 72)
print("VALIDATION E - COMPARAISON DES MODELES 1 DDL ET 2 DDL")
print("=" * 72)

print("\nSimulation de référence du modèle 2 DDL...")
resultat_2ddl = simuler_2ddl()

print("\nE1 - Comparaison des configurations originales...")
resultat_original = comparer_configuration(
    "configuration_originale",
    m_1ddl_original,
    resultat_2ddl
)

print("\nE2 - Comparaison à masse totale identique...")
resultat_masse_egale = comparer_configuration(
    "masse_totale_identique",
    m_1ddl_masse_egale,
    resultat_2ddl
)

# Tableau récapitulatif des indicateurs
df_resume = pd.DataFrame([
    resultat_original,
    resultat_masse_egale
])

fichier_resume = (
    DOSSIER_VALIDATION / "validation_E_tableau_recapitulatif.csv"
)
df_resume.to_csv(fichier_resume, index=False)

print("\n" + "=" * 72)
print("VALIDATION E TERMINEE")
print("=" * 72)
print(f"Résultats enregistrés dans : {DOSSIER_VALIDATION}")
print(f"Tableau récapitulatif : {fichier_resume}")
print("Graphiques générés : déplacements, forces et accélérations")
