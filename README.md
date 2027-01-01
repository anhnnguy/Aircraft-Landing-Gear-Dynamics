# Aircraft Landing Gear Dynamics
Modélisation, simulation dynamique et conception CAO 3D d'un amortisseur de train d'atterrissage d'avion.

<p align="center">
  <img src="CAD_SolidWorks/Images/01_Assembly_Isometric.PNG" alt="Aircraft Landing Gear 3D Assembly" width="600"/>
</p>

### Modélisation, simulation dynamique et conception CAO d'un amortisseur de train d'atterrissage d'avion

## 1. Présentation du projet

Ce projet porte sur la modélisation, la simulation dynamique et la conception assistée par ordinateur (CAO) d'un système simplifié de train d'atterrissage d'avion.

L'objectif est d'étudier le comportement dynamique d'un amortisseur lors de la phase d'atterrissage, en analysant notamment les déplacements, les forces transmises et les accélérations du système.

Le projet combine plusieurs approches :
- Modélisation dynamique à 1 degré de liberté (1 DDL).
- Modélisation dynamique à 2 degrés de liberté (2 DDL).
- Développement d'un modèle non linéaire à 2 DDL.
- Validation numérique et comparaison avec des résultats issus de la littérature scientifique.
- Conception géométrique d'un train d'atterrissage simplifié sous SolidWorks.

## 2. Objectifs

Les principaux objectifs sont les suivants :

- Comprendre le fonctionnement dynamique d'un amortisseur de train d'atterrissage.
- Développer des modèles mathématiques de complexité croissante.
- Simuler la réponse du système lors d'un impact à l'atterrissage.
- Étudier l'influence des paramètres physiques sur le comportement dynamique.
- Vérifier la cohérence des résultats à travers différentes méthodes de validation.
- Concevoir une représentation géométrique 3D du train d'atterrissage.
- Mettre en relation les résultats de simulation avec la conception mécanique.

## 3. Méthodologie générale

Le projet est organisé en plusieurs étapes :

1. Développement du modèle dynamique à 1 DDL.
2. Extension vers un modèle dynamique à 2 DDL.
3. Développement d'un modèle non linéaire à 2 DDL.
4. Réalisation des validations numériques et des comparaisons bibliographiques.
5. Conception CAO des composants et de l'assemblage du train d'atterrissage.
6. Documentation et organisation des résultats.

## 4. Modélisation dynamique

### 4.1. Modèle à 1 DDL

Le premier modèle représente le train d'atterrissage par un système masse-ressort-amortisseur.

Il permet d'étudier la réponse dynamique du système lors du contact avec le sol.

La force de contact est représentée par une loi unilatérale :

La force de contact est représentée par une loi unilatérale :

$$
F_c = \max(0, k_c z + c_c \dot{z})
$$

où le déplacement vertical $z$ est compté positivement vers le bas.
La force de contact est nulle lorsque le système n'est plus en contact
avec le sol.

où :
- $k_c$ : raideur équivalente du système.
- $c_c$ : coefficient d'amortissement.
- $z$ : déplacement vertical.
- $\dot{z}$ : vitesse verticale.

**Paramètres de référence :**

| Paramètre | Valeur |
|---|---:|
| Masse équivalente $$m$$ | 816.5 kg |
| Raideur $k_c$ | 46 680 N/m |
| Amortissement $c_c$ | 7 337 Ns/m |
| Vitesse initiale $v_0$ | 3.05 m/s |
| Accélération gravitationnelle $g$ | 9.81 m/s² |
| Durée de simulation | 2 s |

**Résultats principaux :**

| Grandeur | Résultat |
|---|---:|
| Compression maximale | 292.619 mm |
| Temps de compression maximale | 0.2245 s |
| Force maximale | 22.475 kN |
| Accélération maximale absolue | 17.716 m/s² |
| Fréquence propre | 7.5611 rad/s |
| Taux d'amortissement | 0.5942 |

### 4.2. Modèle à 2 DDL

Le deuxième modèle introduit deux masses :
- Une masse suspendue représentant une partie de la structure de l'avion.
- Une masse non suspendue représentant l'ensemble roue et éléments associés.

Le système comprend :
- Un ressort et un amortisseur représentant l'amortisseur principal.
- Un ressort représentant la raideur du pneumatique.

**Paramètres de référence :**

| Paramètre | Valeur |
|---|---:|
| Masse suspendue $m_s$ | 680 kg |
| Masse non suspendue $m_u$ | 18 kg |
| Raideur de l'amortisseur $k_s$ | 46 680 N/m |
| Amortissement de l'amortisseur $c_s$| 7 337 Ns/m |
| Raideur du pneumatique $k_t$ | 412 000 N/m |
| Amortissement du pneumatique $c_t$ | 0 Ns/m |
| Vitesse initiale $v_0$ | 3.05 m/s |

**Résultats principaux :**

| Grandeur | Résultat |
|---|---:|
| Compression maximale de l'amortisseur | 263.268 mm |
| Compression maximale du pneumatique | 53.701 mm |
| Force maximale de l'amortisseur | 21.799 kN |
| Force maximale du pneumatique | 22.125 kN |
| Accélération maximale de la masse suspendue | 22.251 m/s² |
| Accélération maximale de la masse non suspendue | 131.185 m/s² |
| Durée de simulation | 2 s |
| Nombre de points de calcul | 4001 |

### 4.3. Modèle non linéaire à 2 DDL

Une extension non linéaire du modèle à 2 DDL a été développée afin d'étudier le comportement du système dans des conditions de simulation plus complexes.

Cette partie permet notamment d'étudier l'influence de différentes configurations de paramètres sur :
- La compression de l'amortisseur.
- La force transmise.
- La réponse dynamique des masses.
- Le bilan énergétique du système.

Parmi les dix configurations étudiées, deux cas représentatifs sont présentés ci-dessous : le cas de référence (Case 0) et une configuration combinant plusieurs paramètres renforcés (Case 9).

| Cas | Description | Compression maximale | Force maximale |
|---|---|---:|---:|
| Case 0 | Configuration de référence | 263.268 mm | 21.799 kN |
| Case 9 | Configuration combinée renforcée | 216.809 mm | 25.618 kN |

Les simulations sont réalisées à l'aide de `solve_ivp` de SciPy.

## 5. Validation des modèles

Plusieurs méthodes de validation ont été utilisées pour vérifier la cohérence des résultats numériques.

### 5.1. Validation analytique

Les résultats numériques sont comparés aux solutions analytiques disponibles pour certaines configurations simplifiées.

Cette comparaison permet de vérifier la précision de l'intégration numérique.

### 5.2. Validation énergétique

Le bilan énergétique est étudié afin de vérifier la cohérence entre :
- L'énergie cinétique initiale.
- L'énergie potentielle élastique.
- L'énergie dissipée par amortissement.
- Le résidu énergétique numérique.

Pour le modèle à 2 DDL, le résidu énergétique obtenu est de l'ordre de 0.045 J, soit environ 0.001387 % de l'énergie cinétique initiale.

### 5.3. Comparaison avec la littérature scientifique

Une comparaison avec des résultats publiés dans la littérature scientifique a également été réalisée.

Les données extraites de la Figure 10 de Liu et al. (2023) sont utilisées pour comparer les historiques de charges et évaluer la cohérence des tendances obtenues.

Cette étape permet de confronter les résultats de simulation à des données de référence externes.

## 6. Conception CAO 3D & Mise en plan (SolidWorks)

Un modèle CAO simplifié du train d'atterrissage (10 pièces, alliage d'acier aéronautique **AISI 4340** et aluminium **7075-T6**) a été réalisé sous **SolidWorks**, accompagné des plans techniques 2D (`.SLDDRW` / `.PDF`) et d'un export universel **STEP AP214**.

| Assemblage complet | Vue éclatée & Nomenclature (BOM) |
| :---: | :---: |
| <img src="CAD_SolidWorks/Images/01_Assembly_Isometric.PNG" alt="Assemblage complet" width="400"/> | <img src="CAD_SolidWorks/Images/04_Exploded_View.PNG" alt="Vue éclatée" width="400"/> |

Pour plus de détails sur l'architecture mécanique et les plans techniques, consultez [`CAD_SolidWorks/README_verFrance.md`](CAD_SolidWorks/README_verFrance.md).

Une conception géométrique simplifiée du train d'atterrissage a été réalisée sous **SolidWorks**.

L'assemblage comprend notamment :
- Une roue et son pneumatique.
- Un axe de roue.
- Un corps principal d'amortisseur.
- Un piston d'amortisseur.
- Des biellettes de liaison.
- Des axes, bagues et éléments de fixation.

La conception comprend :
- La modélisation 3D des composants.
- L'assemblage des différentes pièces.
- La vérification géométrique de l'ensemble.
- La réalisation de vues techniques.
- L'exportation des fichiers au format STEP et PDF.

Les fichiers CAO sont organisés dans le dossier `CAD/`.

> **Remarque :** Il s'agit d'une conception académique simplifiée destinée à illustrer le fonctionnement et l'architecture d'un train d'atterrissage. Elle ne constitue pas une conception certifiée pour une application aéronautique réelle.

## 7. Outils et technologies

| Outil / Technologie | Utilisation |
|---|---|
| Python | Modélisation et simulation numérique |
| NumPy | Calcul numérique |
| SciPy | Résolution des équations différentielles |
| Matplotlib | Visualisation des résultats |
| Pandas | Traitement et exportation des données |
| SolidWorks | Conception et assemblage 3D |
| Git / GitHub | Gestion de versions et documentation |

## 8. Structure du dépôt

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
```

## 9. Installation et exécution

### Prérequis

- Python 3.x
- NumPy
- SciPy
- Matplotlib
- Pandas

### Installation des bibliothèques

```bash
pip install numpy scipy matplotlib pandas
```

Les scripts de simulation peuvent ensuite être exécutés depuis leurs dossiers respectifs.

Exemple :
```bash
python nonlinear_2dof_simulation.py
```

Les résultats numériques, les fichiers CSV et les figures sont enregistrés dans les dossiers de sortie définis dans les scripts.

## 10. Limites et perspectives
Malgré les différentes validations réalisées, plusieurs améliorations peuvent être envisagées :
- Développer une représentation plus détaillée du comportement pneumatique.
- Introduire des lois d'amortissement plus réalistes.
- Étudier l'influence de paramètres supplémentaires.
- Améliorer la représentation géométrique des composants.
- Étudier les contraintes mécaniques dans les pièces.
- Réaliser une analyse par éléments finis.
- Étudier le comportement du système dans différentes conditions d'atterrissage.

## 11. Références bibliographiques

1. Kang, B.-H., Jo, B.-H., Kim, B.-G., Hwang, J.-H., & Choi, S.-B. (2023).
   *Linear and Nonlinear Models for Drop Simulation of an Aircraft Landing Gear System with MR Dampers.*
   Actuators, 12(7), 287.
   https://doi.org/10.3390/act12070287

2. Liu, W., Wang, Y., & Ji, Y. (2023).
   *Landing Impact Load Analysis and Validation of a Civil Aircraft Nose Landing Gear.*
   Aerospace, 10(11), 953.
   https://doi.org/10.3390/aerospace10110953

## 12. Conclusion
Ce projet a permis de développer une approche progressive de l'étude dynamique d'un train d'atterrissage d'avion, depuis un modèle simplifié à 1 DDL jusqu'à un modèle non linéaire à 2 DDL.

Les simulations numériques, les validations et les comparaisons bibliographiques permettent d'évaluer la cohérence des modèles développés.

La conception CAO complète cette étude en apportant une représentation géométrique des principaux composants du système.

Ce travail constitue ainsi une première approche combinant mécanique, dynamique, simulation numérique et conception assistée par ordinateur dans le domaine aéronautique.