
# Modélisation dynamique du train d'atterrissage d'un avion
## Modèle à 2 degrés de liberté (2 DDL)

## 1. Objectif du projet

L'objectif de ce projet est de développer un modèle dynamique simplifié d'un train d'atterrissage d'avion afin d'étudier son comportement vertical lors de l'impact avec le sol.

Après avoir développé et validé un premier modèle à 1 degré de liberté (1 DDL), cette deuxième étape consiste à construire un modèle à 2 degrés de liberté (2 DDL).

Ce modèle permet de représenter séparément :

- Le mouvement de la masse suspendue (fuselage et structure associée).
- Le mouvement de la masse non suspendue (roue et éléments associés).
- Le comportement de l'amortisseur entre les deux masses.
- La déformation du pneu au contact du sol.

L'objectif est également d'étudier les forces transmises, les accélérations et la dissipation d'énergie pendant l'atterrissage.

## 2. Modèle physique

Le système est représenté par deux masses reliées par un amortisseur linéaire et un ressort.

- **Masse suspendue** : représente une partie de la structure de l'avion.
- **Masse non suspendue** : représente la roue et les éléments associés.
- **Amortisseur** : modélisé par un ressort de raideur $k_s$ et un amortissement visqueux $c_s$.
- **Pneu** : modélisé par un ressort de raideur $k_t$ et un amortissement visqueux $c_t$.

Le système possède deux degrés de liberté :

- $z_s(t)$ : déplacement vertical de la masse suspendue.
- $z_u(t)$ : déplacement vertical de la masse non suspendue.

## 3. Paramètres du modèle

Les paramètres utilisés sont les suivants :

| Paramètre | Description | Valeur | Unité |
|---|---|---:|---|
| $m_s$ | Masse suspendue | 680 | kg |
| $m_u$ | Masse non suspendue | 18 | kg |
| $k_s$ | Raideur de l'amortisseur | 46 680 | N/m |
| $c_s$ | Coefficient d'amortissement de l'amortisseur | 7 337 | N·s/m |
| $k_t$ | Raideur du pneu | 412 000 | N/m |
| $c_t$ | Coefficient d'amortissement du pneu | 0 | N·s/m |
| $g$ | Accélération de la pesanteur | 9.807 | m/s² |
| $v_0$ | Vitesse verticale initiale | 3.05 | m/s |

**Remarque sur les paramètres :**

Les valeurs de masse, de raideur du pneu et de vitesse initiale sont issues du Tableau 1 de l'article de Kang et al. (2023).

Les valeurs de raideur et d'amortissement de l'amortisseur sont reprises du Tableau 3 du même article, correspondant à un autre modèle de train d'atterrissage.

Ces paramètres sont donc regroupés pour construire un modèle simplifié à 2 DDL. Ils ne constituent pas un jeu de paramètres expérimental directement fourni pour un même essai.

L'amortisseur réel étant non linéaire, son comportement est ici approximé par un ressort linéaire et un amortisseur visqueux.

## 4. Références bibliographiques

Le modèle s'appuie principalement sur la référence suivante :

Kang et al. (2023), *Linear and Nonlinear Models for Drop Simulation of an Aircraft Landing Gear System with MR Dampers*, Actuators, 12(7), 287.

DOI : https://doi.org/10.3390/act12070287

Cet article fournit des paramètres mécaniques et des conditions initiales utilisés comme références pour construire le modèle simplifié.

## 5. Hypothèses et conventions

Les hypothèses suivantes sont retenues :

- Le mouvement est uniquement vertical.
- Les deux masses sont considérées comme rigides.
- L'amortisseur est représenté par un ressort linéaire et un amortissement visqueux.
- Le pneu est représenté par un ressort linéaire.
- Le contact entre le pneu et le sol est un contact unilatéral.
- Les frottements et les mouvements horizontaux sont négligés.
- Les coefficients mécaniques sont considérés comme constants.
- La gravité est prise en compte explicitement dans les équations du mouvement.

### 5.1. Convention des déplacements

L'axe vertical est orienté vers le bas.

Les déplacements $z_s$ et $z_u$ sont mesurés à partir de la position correspondant au premier contact du pneu avec le sol.

Ainsi :

- $z_s > 0$ : déplacement de la masse suspendue vers le bas.
- $z_u > 0$ : compression du pneu.
- $z_u \leq 0$ : absence de compression du pneu et perte de contact avec le sol.

Les conditions initiales sont :

$$
z_s(0)=0
$$

$$
z_u(0)=0
$$

$$
\dot z_s(0)=v_0
$$

$$
\dot z_u(0)=v_0
$$

avec :

$$
v_0=3.05\ \text{m/s}
$$

## 6. Modélisation mathématique

### 6.1. Force dans l'amortisseur

La force exercée par l'amortisseur dépend de la différence de déplacement et de vitesse entre les deux masses.

$$
F_s=k_s(z_s-z_u)+c_s(\dot z_s-\dot z_u)
$$

Où :

- $k_s$ : raideur de l'amortisseur.
- $c_s$ : coefficient d'amortissement.
- $z_s-z_u$ : déformation de l'amortisseur.
- $\dot z_s-\dot z_u$ : vitesse relative entre les deux masses.

### 6.2. Force dans le pneu

Le pneu ne peut pas exercer une force de traction sur le sol. La force de contact est donc définie par une loi unilatérale.

$$
F_t =
\begin{cases}
0 & \text{si } z_u \leq 0 \\
\max(0,k_tz_u+c_t\dot z_u) & \text{si } z_u > 0
\end{cases}
$$

Où :

- $k_t$ : raideur du pneu.
- $c_t$ : coefficient d'amortissement du pneu.
- $z_u$ : compression du pneu.

### 6.3. Équations du mouvement

En appliquant la deuxième loi de Newton à chaque masse, on obtient les équations suivantes.

**Pour la masse suspendue :**

$$
m_s\ddot z_s=m_sg-F_s
$$

**Pour la masse non suspendue :**

$$
m_u\ddot z_u=m_ug+F_s-F_t
$$

En remplaçant les forces par leurs expressions :

$$
\ddot z_s=g-\frac{k_s(z_s-z_u)+c_s(\dot z_s-\dot z_u)}{m_s}
$$

$$
\ddot z_u=g+\frac{k_s(z_s-z_u)+c_s(\dot z_s-\dot z_u)-F_t}{m_u}
$$

Ces deux équations différentielles couplées constituent le modèle dynamique à 2 degrés de liberté.

## 7. Position d'équilibre statique

À l'équilibre statique, les vitesses et les accélérations sont nulles.

On a donc :

$$
\dot z_s=\dot z_u=0
$$

$$
\ddot z_s=\ddot z_u=0
$$

Pour la masse suspendue :

$$
F_{s,eq}=m_sg
$$

La compression statique de l'amortisseur est alors :

$$
\Delta z_{s,eq}=\frac{m_sg}{k_s}
$$

Pour la masse non suspendue :

$$
F_{t,eq}=(m_s+m_u)g
$$

La compression statique du pneu est :

$$
z_{u,eq}=\frac{(m_s+m_u)g}{k_t}
$$

La position d'équilibre de la masse suspendue est :

$$
z_{s,eq}=z_{u,eq}+\Delta z_{s,eq}
$$

Ces expressions permettent de vérifier la cohérence du modèle numérique.

## 8. Implémentation numérique

Le modèle est implémenté en Python.

Les bibliothèques utilisées sont :

| Bibliothèque | Utilisation |
|---|---|
| NumPy | Calcul numérique et manipulation des tableaux |
| SciPy | Résolution des équations différentielles |
| Matplotlib | Tracé des courbes et visualisation des résultats |
| Pandas | Exportation et analyse des résultats sous forme de tableaux CSV |

Le système différentiel est résolu avec la fonction `solve_ivp` de SciPy.

Les résultats sont ensuite exploités pour calculer :

- Les déplacements des deux masses.
- Les vitesses et les accélérations.
- La compression maximale de l'amortisseur.
- La compression maximale du pneu.
- Les forces maximales dans l'amortisseur et le pneu.
- Les temps correspondant aux compressions maximales.

## 9. Résultats de la simulation

Pour les paramètres définis précédemment, les principaux résultats numériques obtenus sont :

| Grandeur | Résultat | Unité |
|---|---:|---|
| Compression maximale de l'amortisseur | 0.263268 | m |
| Compression maximale du pneu | 0.053701 | m |
| Force maximale de l'amortisseur | 21 799.32 | N |
| Force maximale du pneu | 22 124.81 | N |
| Accélération maximale de la masse suspendue (valeur absolue) | 22.2508 | m/s² |
| Accélération maximale de la masse non suspendue (valeur absolue) | 131.1851 | m/s² |
| Temps de compression maximale de l'amortisseur | 0.2095 | s |
| Temps de compression maximale du pneu | 0.0565 | s |

Ces résultats montrent que la masse non suspendue présente des accélérations plus importantes que la masse suspendue, en raison de sa faible masse et de la raideur élevée du pneu.

Les forces maximales dans l'amortisseur et le pneu sont proches, mais elles ne sont pas nécessairement atteintes au même instant.

## 10. Validation du modèle

Plusieurs validations sont réalisées afin de vérifier la cohérence physique et numérique du modèle.

### 10.1. Validation A – Convergence numérique
#### Objectif

Cette validation permet de vérifier que les résultats du modèle dynamique à 2 degrés de liberté ne dépendent pas significativement du pas d'intégration numérique.

La convergence est étudiée en faisant varier le paramètre `max_step` du solveur `solve_ivp`, tout en conservant les mêmes conditions initiales, les mêmes paramètres physiques et les mêmes tolérances numériques.

Les paramètres du solveur sont :

- Méthode : RK45
- `rtol = 1e-8`
- `atol = 1e-10`
- Pas d'intégration maximal étudié : de 0.002 s à 0.0000625 s.

La simulation utilisant `max_step = 0.0000625 s` est choisie comme référence numérique.

#### Résultats de convergence

| max_step (s) | Compression amortisseur (m) | Compression pneu (m) | Force amortisseur (N) | Force pneu (N) |
|---:|---:|---:|---:|---:|
| 0.002000 | 0.26326771 | 0.05370100 | 21799.320336 | 22124.812217 |
| 0.001000 | 0.26326771 | 0.05370100 | 21799.320343 | 22124.812223 |
| 0.000500 | 0.26326771 | 0.05370100 | 21799.320343 | 22124.812224 |
| 0.000250 | 0.26326771 | 0.05370100 | 21799.320343 | 22124.812224 |
| 0.000125 | 0.26326771 | 0.05370100 | 21799.320343 | 22124.812224 |
| 0.0000625 | 0.26326771 | 0.05370100 | 21799.320343 | 22124.812224 |

Les accélérations maximales obtenues sont également très stables :

| max_step (s) | Accélération masse suspendue (m/s²) | Accélération masse non suspendue (m/s²) |
|---:|---:|---:|
| 0.002000 | 22.250824 | 131.185076 |
| 0.001000 | 22.250824 | 131.185076 |
| 0.000500 | 22.250824 | 131.185076 |
| 0.000250 | 22.250824 | 131.185077 |
| 0.000125 | 22.250824 | 131.185078 |
| 0.0000625 | 22.250824 | 131.185078 |

#### Analyse des erreurs relatives

Les erreurs relatives sont calculées par rapport à la simulation de référence :

$$
\varepsilon_r =
\frac{|X-X_{\mathrm{ref}}|}
{|X_{\mathrm{ref}}|}\times 100
$$

Pour le pas d'intégration le plus grand, `max_step = 0.002 s`, les erreurs relatives restent extrêmement faibles :

- Compression maximale de l'amortisseur : $3.68\times10^{-11}\%$.
- Compression maximale du pneu : $2.92\times10^{-8}\%$.
- Force maximale de l'amortisseur : $3.42\times10^{-8}\%$.
- Force maximale du pneu : $2.92\times10^{-8}\%$.
- Accélération maximale de la masse suspendue : $4.93\times10^{-8}\%$.
- Accélération maximale de la masse non suspendue : $1.36\times10^{-6}\%$.

Ces erreurs sont négligeables à l'échelle des grandeurs étudiées.

#### Conclusion

Les résultats montrent une excellente stabilité numérique lorsque le pas d'intégration maximal est progressivement réduit.

Les compressions, les forces et les accélérations maximales restent pratiquement identiques pour les six simulations.

On peut donc considérer que le pas d'intégration `max_step = 0.001 s`, utilisé dans la simulation principale, fournit une précision numérique largement suffisante pour l'étude du modèle à 2 degrés de liberté.

La convergence numérique du modèle est ainsi validée.

#### Fichiers générés

Les résultats de cette validation sont enregistrés dans le dossier `results/validation_A_convergence` :

- `validation_A_convergence_results.csv`
- `validation_A_convergence_compressions.png`
- `validation_A_convergence_forces.png`
- `validation_A_convergence_errors.png`

### 10.2. Validation B – Vérification de l'équilibre statique

**Objectif :**

Vérifier que les positions finales obtenues numériquement sont cohérentes avec les positions théoriques d'équilibre statique.

Les compressions théoriques sont calculées à partir des relations suivantes :

$$
\Delta z_{s,eq}=\frac{m_sg}{k_s}
$$

$$
z_{u,eq}=\frac{(m_s+m_u)g}{k_t}
$$

$$
z_{s,eq}=z_{u,eq}+\Delta z_{s,eq}
$$

**Résultats obtenus :**

| Grandeur | Théorique (m) | Numérique (m) | Erreur relative (%) |
|---|---:|---:|---:|
| Compression de l'amortisseur | 0.14286118 | 0.14285967 | 0.001056 |
| Compression du pneu | 0.01661477 | 0.01661802 | 0.019555 |
| Position de la masse suspendue | 0.15947595 | 0.15947769 | 0.001091 |
| Position de la masse non suspendue | 0.01661477 | 0.01661802 | 0.019555 |

Les vitesses et accélérations moyennes sur la dernière partie de la simulation sont également proches de zéro.

| Grandeur | Valeur moyenne finale |
|---|---:|
| Vitesse de la masse suspendue | $1.80617\times10^{-4}$ m/s |
| Vitesse de la masse non suspendue | $1.21567\times10^{-5}$ m/s |
| Accélération de la masse suspendue | $1.96516\times10^{-3}$ m/s² |
| Accélération de la masse non suspendue | $1.35032\times10^{-4}$ m/s² |

**Conclusion :**

Les erreurs relatives sont inférieures à 0.02 %. Les résultats numériques sont donc cohérents avec les positions théoriques d'équilibre statique.

### 10.3. Validation C – Bilan énergétique

**Objectif :**

Vérifier la conservation de l'énergie en tenant compte du travail de la gravité et de la dissipation visqueuse.

L'énergie cinétique totale du système est :

$$
E_c=\frac{1}{2}m_s\dot z_s^2+\frac{1}{2}m_u\dot z_u^2
$$

L'énergie potentielle élastique totale est :

$$
E_e=\frac{1}{2}k_s(z_s-z_u)^2+\frac{1}{2}k_t\max(z_u,0)^2
$$

Le travail de la gravité est calculé par intégration :

$$
W_g(t)=\int_0^t
\left(m_sg\dot z_s+m_ug\dot z_u\right)dt
$$

L'énergie dissipée par les amortissements visqueux est :

$$
E_d(t)=\int_0^t
\left[
c_s(\dot z_s-\dot z_u)^2+
c_t\dot z_u^2\,\mathbf{1}_{z_u>0}
\right]dt
$$

où $\mathbf{1}_{z_u>0}$ représente une fonction indicatrice qui vaut 1 lorsque le pneu est en contact avec le sol et 0 dans le cas contraire.

Le bilan énergétique s'écrit :

$$
E(t)-E(0)=W_g(t)-E_d(t)
$$

avec :

$$
E(t)=E_c(t)+E_e(t)
$$

Le résidu énergétique est défini par :

$$
R(t)=E(t)-E(0)-W_g(t)+E_d(t)
$$

**Résultats obtenus :**

| Grandeur | Résultat | Unité |
|---|---:|---|
| Énergie cinétique initiale | 3246.572500 | J |
| Énergie élastique initiale | 0 | J |
| Énergie cinétique finale | 0 | J |
| Énergie élastique finale | 533.307544 | J |
| Travail final de la gravité | 1066.526044 | J |
| Énergie totale dissipée | 3779.792400 | J |
| Résidu énergétique maximal | 0.0450322 | J |
| Erreur relative maximale | 0.00138707 | % |

**Conclusion :**

L'erreur relative maximale est d'environ 0.0014 %. Le bilan énergétique est donc très bien respecté.

Le faible résidu observé provient des erreurs numériques liées à la résolution des équations différentielles et à l'intégration temporelle.

### 10.4. Validation D – Analyse de sensibilité paramétrique

#### Objectif

L'objectif de cette étude est d'analyser l'influence des principaux paramètres physiques sur le comportement dynamique du système d'atterrissage à 2 degrés de liberté.

Une étude de sensibilité univariée est réalisée : un seul paramètre est modifié à la fois, tandis que les autres paramètres sont maintenus à leurs valeurs de référence.

Six paramètres sont étudiés :

- Masse suspendue $m_s$.
- Masse non suspendue $m_u$.
- Raideur de l'amortisseur $k_s$.
- Coefficient d'amortissement $c_s$.
- Raideur du pneu $k_t$.
- Vitesse initiale $v_0$.

Pour chaque paramètre, cinq valeurs sont considérées : 70 %, 85 %, 100 %, 115 % et 130 % de sa valeur nominale.

#### Indicateurs étudiés

Les grandeurs suivantes sont analysées :

- Compression maximale de l'amortisseur.
- Compression maximale du pneu.
- Force maximale de l'amortisseur.
- Force maximale du pneu.
- Accélération maximale de la masse suspendue.
- Accélération maximale de la masse non suspendue.

La variation relative de chaque indicateur est calculée par rapport au cas de référence :

$$
\Delta X(\%) =
\frac{X-X_{\mathrm{ref}}}
{|X_{\mathrm{ref}}|}\times 100
$$

#### Résultats et analyse

**1. Influence de la masse suspendue $m_s$**

L'augmentation de la masse suspendue entraîne une augmentation de la compression maximale de l'amortisseur et des forces transmises dans le système.

Pour une augmentation de 30 % de $m_s$ :

- La compression de l'amortisseur augmente de 27,69 %.
- La force maximale de l'amortisseur augmente de 8,46 %.
- L'accélération maximale de la masse suspendue diminue de 23,87 %.

Ces résultats montrent que la masse suspendue influence fortement la réponse dynamique du système.

**2. Influence de la masse non suspendue $m_u$**

La variation de la masse non suspendue produit des effets relativement faibles sur les compressions et les forces.

Pour une augmentation de 30 % :

- La compression de l'amortisseur augmente d'environ 0,06 %.
- La compression du pneu augmente de 1,05 %.
- L'accélération maximale de la masse non suspendue diminue de 3,31 %.

Dans la plage étudiée, son influence sur les indicateurs globaux reste limitée.

**3. Influence de la raideur de l'amortisseur $k_s$**

Lorsque la raideur de l'amortisseur augmente de 30 % :

- La compression maximale de l'amortisseur diminue de 8,85 %.
- La force maximale de l'amortisseur augmente de 4,08 %.
- L'accélération maximale de la masse suspendue augmente de 5,88 %.

Un amortisseur plus rigide limite donc son déplacement relatif, mais transmet des efforts plus importants.

**4. Influence du coefficient d'amortissement $c_s$**

Le coefficient d'amortissement présente une influence importante sur la réponse dynamique.

Pour une augmentation de 30 % :

- La compression maximale de l'amortisseur diminue de 13,21 %.
- La force maximale de l'amortisseur augmente de 14,98 %.
- L'accélération maximale de la masse suspendue augmente de 21,59 %.
- L'accélération maximale de la masse non suspendue diminue de 18,69 %.

Une augmentation de l'amortissement limite le mouvement relatif entre les deux masses, mais peut entraîner une transmission plus importante des efforts.

**5. Influence de la raideur du pneu $k_t$**

Lorsque la raideur du pneu augmente de 30 % :

- La compression maximale du pneu diminue de 22,36 %.
- L'accélération maximale de la masse non suspendue augmente de 26,94 %.
- La compression maximale de l'amortisseur diminue de 1,62 %.

Un pneu plus rigide réduit sa déformation, mais transmet davantage les sollicitations dynamiques à la masse non suspendue.

**6. Influence de la vitesse initiale $v_0$**

La vitesse initiale constitue un paramètre particulièrement important pour le comportement à l'impact.

Pour une augmentation de 30 % :

- La compression maximale de l'amortisseur augmente de 20,16 %.
- La compression maximale du pneu augmente de 26,29 %.
- La force maximale de l'amortisseur augmente de 26,30 %.
- L'accélération maximale de la masse suspendue augmente de 37,89 %.
- L'accélération maximale de la masse non suspendue augmente de 31,79 %.

Une vitesse d'impact plus élevée entraîne donc des sollicitations mécaniques plus importantes.

#### Conclusion

L'étude de sensibilité met en évidence l'influence significative de plusieurs paramètres sur le comportement dynamique du train d'atterrissage.

La vitesse initiale et le coefficient d'amortissement ont notamment un effet important sur les forces et les accélérations. La raideur du pneu influence fortement sa compression et l'accélération de la masse non suspendue.

Ces résultats montrent l'importance du choix des paramètres de conception pour obtenir un compromis entre la limitation des déplacements, l'absorption de l'énergie d'impact et la réduction des accélérations transmises à la structure de l'avion.

Cette étude constitue une première analyse paramétrique. Les interactions entre plusieurs paramètres simultanément modifiés ne sont pas prises en compte.

#### Fichiers générés

Les résultats sont enregistrés dans le dossier `results/validation_D_sensiblite` :

- `validation_D_sensibilite_results.csv`
- `validation_D_sensibilite_ms.png`
- `validation_D_sensibilite_mu.png`
- `validation_D_sensibilite_ks.png`
- `validation_D_sensibilite_cs.png`
- `validation_D_sensibilite_kt.png`
- `validation_D_sensibilite_v0.png`

### 10.5 Validation E — Comparaison des modèles à 1 DDL et à 2 DDL

#### 1. Objectif

Cette deuxième comparaison consiste à étudier les réponses dynamiques des modèles à 1 DDL et à 2 DDL en imposant une masse totale identique.

La masse du modèle à 1 DDL est fixée à :

$$
m_{1DDL}=698\ \text{kg}
$$

Pour le modèle à 2 DDL, la masse totale est :

$$
m_{\text{total}}=m_s+m_u=680+18=698\ \text{kg}
$$

Les deux modèles ont donc la même masse totale. Cette configuration permet d'étudier l'influence de la répartition des masses et de la prise en compte du pneumatique sur la réponse dynamique.

#### 2. Résultats de simulation

| Grandeur physique | Modèle à 1 DDL | Modèle à 2 DDL |
|:---|---:|---:|
| Masse totale (kg) | 698 | 698 |
| Déplacement maximal (m) | 0.251452 | 0.294914* |
| Force de contact maximale (N) | 22367.33 | 22124.81 |
| Accélération maximale absolue (m/s²) | 22.2349 | 22.2508 |

*Pour le modèle à 2 DDL, cette valeur correspond à la position maximale de la masse suspendue et non à la compression relative de l'amortisseur.*

Autres résultats du modèle à 2 DDL :

| Grandeur physique | Valeur |
|:---|---:|
| Position maximale de la masse non suspendue (m) | 0.053701 |
| Compression maximale de l'amortisseur (m) | 0.263268 |
| Force maximale absolue de l'amortisseur (N) | 21799.32 |
| Force maximale du pneumatique (N) | 22124.81 |

#### 3. Analyse comparative

**a) Accélération maximale**

L'accélération maximale absolue du modèle à 1 DDL est de 22.2349 m/s², tandis que celle de la masse suspendue du modèle à 2 DDL est de 22.2508 m/s².

L'écart relatif est calculé par :

$$
\Delta_a=
\frac{|22.2508-22.2349|}{22.2349}
\times100
\approx0.072\%
$$

Les deux modèles présentent donc des accélérations maximales très proches pour cette configuration.

**b) Force de contact au sol**

La force de contact maximale du modèle à 1 DDL est de 22367.33 N, tandis que la force maximale du pneumatique dans le modèle à 2 DDL est de 22124.81 N.

L'écart relatif est :

$$
\Delta_F=
\frac{|22124.81-22367.33|}{22367.33}
\times100
\approx1.084\%
$$

Les forces maximales de contact au sol présentent donc un écart limité.

**c) Déplacements et compression de l'amortisseur**

Le déplacement maximal du modèle à 1 DDL est de 0.251452 m, tandis que la position maximale de la masse suspendue du modèle à 2 DDL atteint 0.294914 m.

L'écart relatif entre ces deux valeurs est d'environ :

$$
\Delta_z=
\frac{|0.294914-0.251452|}{0.251452}
\times100
\approx17.284\%
$$

Cependant, ces deux grandeurs ne représentent pas exactement le même déplacement physique. Dans le modèle à 2 DDL, le déplacement de la masse suspendue est noté $z_s$, tandis que la compression relative de l'amortisseur est définie par :

$$
z_{\text{amortisseur}}=z_s-z_u
$$

La compression maximale de l'amortisseur obtenue est de 0.263268 m.

Le modèle à 2 DDL permet ainsi de distinguer le mouvement de la masse suspendue, celui de la masse non suspendue et la déformation relative de l'amortisseur.

#### 4. Conclusion

Cette comparaison à masse totale identique montre que les deux modèles présentent des résultats très proches concernant l'accélération maximale absolue et la force maximale de contact au sol. Les écarts relatifs sont respectivement d'environ 0.072 % et 1.084 %.

En revanche, les déplacements présentent des différences plus importantes. Cette différence s'explique notamment par la structure des modèles : le modèle à 1 DDL représente le système par une seule masse équivalente, tandis que le modèle à 2 DDL distingue la masse suspendue et la masse non suspendue.

Ainsi, même lorsque la masse totale est identique, la répartition des masses et la prise en compte de la raideur du pneumatique influencent la réponse dynamique du système.

Le modèle à 1 DDL fournit une approximation pertinente de certaines grandeurs globales, notamment l'accélération maximale et la force de contact dans cette configuration. Le modèle à 2 DDL apporte toutefois une description plus détaillée du comportement mécanique du train d'atterrissage.

**Bilan :** cette comparaison met en évidence l'intérêt du modèle à 2 DDL pour étudier séparément les mouvements des deux masses et la compression de l'amortisseur.

## 11. Limites du modèle

Le modèle à 2 DDL permet de représenter plus précisément le comportement vertical du train d'atterrissage qu'un modèle à 1 DDL.

Cependant, certaines simplifications restent présentes :

- L'amortisseur réel est remplacé par un modèle linéaire.
- Le comportement du gaz et du fluide hydraulique n'est pas modélisé explicitement.
- Les mouvements horizontaux et latéraux sont négligés.
- La géométrie réelle du train d'atterrissage n'est pas prise en compte.
- Les effets de la structure flexible de l'avion sont ignorés.
- Le comportement du pneu est représenté par une loi linéaire simplifiée.

Ces hypothèses permettent de limiter la complexité du modèle tout en conservant les principaux phénomènes physiques du système.

## 12. Améliorations possibles

Les améliorations envisagées pour la suite du projet sont :

- Réaliser une analyse de sensibilité paramétrique complète.
- Comparer les résultats du modèle à 1 DDL et du modèle à 2 DDL.
- Introduire un amortisseur non linéaire.
- Étudier l'influence de différents profils de vitesse d'impact.
- Comparer les résultats à des données expérimentales ou à des simulations de référence.
- Développer un modèle plus détaillé du train d'atterrissage.

## 13. Organisation du projet

```text
Aircraft-Landing-Gear-Dynamics/
│
├── landing_impact_model/
│   ├── landing_gear_1dof.py
│   ├── README.md
│   └── results/
│
├── landing_2dof/
│   ├── landing_gear_2dof.py
│   ├── README.md
│   └── results/
│
└── README.md
```

## 14. État d'avancement

| Étape | Description | État |
|---|---|---|
| 1 | Développement du modèle à 1 DDL | Terminé |
| 2 | Validation du modèle à 1 DDL | Terminé |
| 3 | Développement du modèle à 2 DDL | Terminé |
| 4 | Validation A – Convergence numérique | Terminé |
| 5 | Validation B – Équilibre statique | Terminé |
| 6 | Validation C – Bilan énergétique | Terminé |
| 7 | Validation D – Analyse de sensibilité | À réaliser |
| 8 | Comparaison entre les modèles 1 DDL et 2 DDL | À réaliser |

---

**Projet réalisé dans le cadre d'une étude de modélisation et de simulation dynamique d'un train d'atterrissage d'avion.**
