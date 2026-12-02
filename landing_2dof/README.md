# Modélisation dynamique du train d'atterrissage — Modèle à 2 DDL

## 1. Objectif

L'objectif de cette deuxième phase est de développer un modèle dynamique
à deux degrés de liberté (2 DDL) représentant le comportement vertical
d'un train d'atterrissage d'avion lors de l'atterrissage.

Ce modèle constitue une extension du modèle simplifié à un degré de liberté
(1 DDL), développé et validé précédemment.

Il permet de représenter séparément le mouvement de la masse suspendue
et celui de la masse non suspendue.

## 2. Description du modèle physique

Le système est représenté par deux masses concentrées :

- $m_s$ : masse suspendue (partie supérieure), représentant la masse
  de l'avion équivalente supportée par le train d'atterrissage.
- $m_u$ : masse non suspendue (partie inférieure), représentant
  l'ensemble roue-axe et les éléments mobiles associés.

Les deux masses sont reliées par un système ressort-amortisseur
représentant l'amortisseur du train d'atterrissage.

La masse non suspendue est reliée au sol par un système équivalent
ressort-amortisseur représentant le pneumatique.

### 2.1. Paramètres physiques

| Symbole | Description | Unité |
|---|---|---|
| $m_s$ | Masse suspendue | $kg$ |
| $m_u$ | Masse non suspendue | $kg$ |
| $k_s$ | Raideur équivalente de l'amortisseur | $N/m$ |
| $c_s$ | Coefficient d'amortissement de l'amortisseur | $N·s/m$ |
| $k_t$ | Raideur équivalente du pneumatique | $N/m$ |
| $c_t$ | Coefficient d'amortissement du pneumatique | $N·s/m$ |

Les valeurs numériques de ces paramètres seront déterminées lors
de la tâche 2.2.

### 2.2. Recherche bibliographique et identification des paramètres

Les paramètres physiques du modèle à 2 degrés de liberté sont
identifiés à partir de l'étude de Kang et al. (2023).

L'étude présente un modèle d'avion de référence (*benchmarked
aircraft model*) comprenant les paramètres de masse, de raideur
et d'amortissement du train d'atterrissage.

Pour représenter une seule jambe du train principal, la masse
suspendue est estimée en répartissant la masse du fuselage entre
les deux trains principaux, en supposant une répartition
symétrique.

#### Paramètres retenus

| Paramètre | Valeur | Unité | Origine |
|---|---:|---|---|
| $m_s$ | 816.5 | $kg$ | $m_0 /2$ |
| $m_u$ | 18 | $kg$ | Kang et al. (2023) |
| $k_s$ | 46680 | $N/m$ | Kang et al. (2023) |
| $c_s$ | 7337 | $N.s/m$ | Kang et al. (2023) |
| $k_t$ | 412000 | $N/m$ | Kang et al. (2023) |
| $c_t$ | 0 | $N.s/m$ | Hypothèse de simplification |

#### Hypothèses complémentaires

- La masse suspendue est répartie équitablement entre les deux
  trains principaux.
- Le comportement de l'amortisseur est représenté par un modèle
  linéaire équivalent.
- L'amortissement du pneumatique est négligé dans cette première
  version du modèle.
- Les paramètres retenus correspondent au modèle d'avion de
  référence présenté dans le Tableau 3 de l'article.

#### Référence bibliographique

Kang, B.-H., et al. (2023). *Linear and Nonlinear Models for
Drop Simulation of an Aircraft Landing Gear System with MR
Dampers*. Actuators, 12(7), 287.

https://doi.org/10.3390/act12070287

## 3. Repère et degrés de liberté

Le mouvement est étudié uniquement suivant l'axe vertical Oz.

La convention adoptée est la suivante :

- L'axe Oz est vertical.
- Le sens positif est orienté vers le bas.
- Le sol constitue le repère de référence.

Les deux degrés de liberté sont définis par :

- $z_s(t)$ : déplacement vertical de la masse suspendue.
- $z_u(t)$ : déplacement vertical de la masse non suspendue.

Le vecteur des coordonnées généralisées est :

$$
q(t)=
\begin{bmatrix}
z_s(t)\\
z_u(t)
\end{bmatrix}
$$

Les deux déplacements sont mesurés suivant le même axe et avec
la même convention de signe.

## 4. Hypothèses simplificatrices

Pour établir le modèle initial, les hypothèses suivantes sont retenues :

1. Le mouvement est limité à la direction verticale.
2. Les deux masses sont considérées comme des masses ponctuelles
   concentrées.
3. L'amortisseur du train est représenté par un ressort linéaire
   de raideur $k_s$ et un amortisseur visqueux de coefficient $c_s$.
4. Le pneumatique est représenté par un ressort linéaire
   de raideur $k_t$ et un amortisseur visqueux de coefficient $c_t$.
5. Les mouvements de rotation de la roue et les déplacements
   horizontaux sont négligés.
6. Le sol est supposé horizontal, rigide et immobile.
7. Les caractéristiques mécaniques sont considérées comme constantes.
8. Les non-linéarités de l'amortisseur et du pneumatique ne sont
   pas prises en compte dans cette première formulation.

**Remarque :** Le contact entre le pneumatique et le sol est un contact
unilatéral. Le pneumatique peut exercer une force de compression sur
le sol, mais ne peut pas exercer une force de traction. Cette condition
devra être intégrée dans le modèle numérique.

## 5. Forces mécaniques

### 5.1. Force de l'amortisseur

La force transmise entre les deux masses est définie par :

$$
F_s=k_s(z_s-z_u)+c_s(\dot z_s-\dot z_u)
$$

Cette force dépend du déplacement relatif et de la vitesse relative
entre les deux masses.

### 5.2. Force du pneumatique

Dans la phase de contact, la force exercée par le pneumatique
est représentée par :

$$
F_t=k_tz_u+c_t\dot z_u
$$

Cette formulation constitue une première approximation linéaire.
La condition de contact avec le sol sera précisée lors du développement
du modèle numérique.

## 6. Équations du mouvement

En considérant les déplacements mesurés autour de la position
d'équilibre statique, les équations dynamiques s'écrivent :

Pour la masse suspendue :

$$
m_s\ddot z_s=-F_s
$$

Pour la masse non suspendue :

$$
m_u\ddot z_u=F_s-F_t
$$

En substituant les expressions des forces, on obtient :

$$
m_s\ddot z_s+
c_s(\dot z_s-\dot z_u)+
k_s(z_s-z_u)=0
$$

$$
m_u\ddot z_u-
c_s(\dot z_s-\dot z_u)-
k_s(z_s-z_u)+
c_t\dot z_u+k_tz_u=0
$$

Ces deux équations constituent la base mathématique du modèle
dynamique à deux degrés de liberté.

## 7. Organisation du développement

Le développement du modèle 2 DDL est organisé en plusieurs étapes :

| Tâche | Description |
|---|---|
| 2.1 | Définition du modèle physique et des hypothèses |
| 2.2 | Recherche et identification des paramètres physiques |
| 2.3 | Établissement du système d'équations différentielles |
| 2.4 | Développement du programme Python |
| 2.5 | Simulation de l'atterrissage |
| 2.6 | Analyse des résultats numériques |
| 2.7 | Validation et comparaison avec le modèle 1 DDL |

## 8. État d'avancement

- [x] Définition de la structure physique à deux masses.
- [x] Définition des deux degrés de liberté.
- [x] Choix du repère et de la convention de signe.
- [x] Définition des hypothèses simplificatrices.
- [x] Première formulation des forces mécaniques.
- [x] Établissement des équations dynamiques initiales.
- [ ] Identification des paramètres physiques.
- [ ] Développement et simulation numérique.
- [ ] Validation du modèle.