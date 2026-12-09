
# Validation F – Comparaison bibliographique

## 1. Objectif

L'objectif de cette validation est d'évaluer la cohérence des modèles
dynamiques de train d'atterrissage développés dans ce projet avec les
résultats publiés dans la littérature scientifique.

Cette étude constitue une **comparaison bibliographique** et non une
validation expérimentale directe, car les systèmes de train
d'atterrissage étudiés dans les publications présentent des masses,
des configurations et des caractéristiques mécaniques différentes
de celles des modèles développés dans ce projet.

Deux publications scientifiques sont utilisées comme références :

- Pecora (2021), *A Rational Numerical Method for Simulation of
  Drop-Impact Dynamics of Oleo-Pneumatic Landing Gear*,
  Applied Sciences, 11(9), 4136.
- Liu et al. (2023), *Landing Impact Load Analysis and Validation
  of a Civil Aircraft Nose Landing Gear*,
  Aerospace, 10(11), 953.

## 2. Références bibliographiques

### 2.1. Pecora (2021)

Cette étude présente une méthode numérique de simulation de
l'impact à l'atterrissage d'un train d'atterrissage
oléopneumatique.

Le modèle prend notamment en compte :

- Les caractéristiques non linéaires du pneumatique.
- Le comportement de l'amortisseur oléopneumatique.
- L'absorption d'énergie pendant l'impact.
- La réponse dynamique du train d'atterrissage.

Cette publication constitue une référence pour l'étude des
caractéristiques non linéaires des pneumatiques et des amortisseurs.

**Référence :**

Pecora, R. (2021). A Rational Numerical Method for Simulation of
Drop-Impact Dynamics of Oleo-Pneumatic Landing Gear.
*Applied Sciences*, 11(9), 4136.

https://doi.org/10.3390/app11094136

### 2.2. Liu et al. (2023)

Cette étude porte sur l'analyse des charges d'impact d'un train
d'atterrissage avant d'un avion civil.

Le modèle numérique prend en compte plusieurs phénomènes physiques,
notamment le comportement oléopneumatique de l'amortisseur,
les caractéristiques du pneumatique et les interactions
mécaniques pendant l'atterrissage.

Les résultats numériques sont comparés à des mesures issues
d'essais de chute (*drop tests*).

Trois cas de calcul sont étudiés :

| Cas | Vitesse verticale $(m/s)$ | Vitesse longitudinale $(m/s)$ |
|---|---:|---:|
| Case 1 | 3.05 | 0 |
| Case 2 | 3.05 | 58 |
| Case 3 | 3.05 | 96 |

La publication distingue deux points de mesure :

- **WA (Wheel Axle)** : charges mesurées au niveau de l'axe de la roue.
- **GC (Ground Contact)** : charges au point de contact entre le pneumatique et le sol.

Les composantes étudiées sont :

- **V (Vertical)** : composante verticale de la charge.
- **L (Longitudinal)** : composante longitudinale de la charge.

**Référence :**

Liu, W., Wang, Y., & Ji, Y. (2023). Landing Impact Load Analysis
and Validation of a Civil Aircraft Nose Landing Gear.
*Aerospace*, 10(11), 953.

https://doi.org/10.3390/aerospace10110953

## 3. Figure 5 – Caractéristiques force-déplacement

La Figure 5 de Liu et al. (2023) présente l'évolution de la charge
verticale en fonction du déplacement de la masse suspendue
(*sprung-mass travel*).

La relation force-déplacement présente un comportement non linéaire.
Les branches de compression et de détente sont différentes,
ce qui traduit un phénomène d'hystérésis associé à l'absorption
d'énergie du train d'atterrissage.

Les données de référence utilisées pour cette reconstruction
sont enregistrées dans :

`literature_data/liu_2023_figure5_A1.csv`

Le script de reconstruction est disponible dans :

`scripts/plot_liu_figure5.py`

La figure générée est enregistrée dans :

`results/liu_2023_figure5_A1.png`

**Remarque :** les valeurs extraites de la figure publiée sont des
valeurs approximatives obtenues par numérisation graphique.
Elles ne constituent pas les données numériques originales
fournies par les auteurs.

## 4. Figure 10 – Comparaison entre simulation et essais de chute

### 4.1. Données et méthodologie

La Figure 10 de Liu et al. (2023) compare les résultats de simulation
(S) aux mesures expérimentales issues des essais de chute (T).

Les trois cas étudiés sont reconstruits à partir des fichiers CSV
contenant les historiques temporels des charges.

Les six sous-figures sont organisées de la manière suivante :

| Sous-figure | Cas | Point de mesure |
|---|---|---|
| (a) | Case 1 | WA |
| (b) | Case 1 | GC |
| (c) | Case 2 | WA |
| (d) | Case 2 | GC |
| (e) | Case 3 | WA |
| (f) | Case 3 | GC |

Chaque sous-figure contient quatre courbes :

- Charge verticale issue de la simulation (S-V).
- Charge longitudinale issue de la simulation (S-L).
- Charge verticale mesurée expérimentalement (T-V).
- Charge longitudinale mesurée expérimentalement (T-L).

Les indicateurs suivants sont calculés pour comparer les résultats.

**Écart entre les charges maximales :**

$$
\Delta F_{\max}=S_{\max}-T_{\max}
$$

**Écart relatif entre les charges maximales :**

$$
\varepsilon_{\text{peak}}=
\frac{S_{\max}-T_{\max}}{T_{\max}}\times100
$$

**Écart absolu maximal entre les historiques temporels :**

$$
E_{\max}=\max_t |S(t)-T(t)|
$$

**Écart entre les instants des pics :**

$$
\Delta t_{\text{peak}}=
t_{S,\max}-t_{T,\max}
$$

### 4.2. Comparaison des charges maximales

Les écarts relatifs entre les charges maximales simulées et
expérimentales sont présentés dans le tableau suivant.

| Cas | WA-V | GC-V | WA-L | GC-L |
|---|---:|---:|---:|---:|
| Case 1 | +4.85 % | +3.21 % | +35.32 % | -12.54 % |
| Case 2 | +3.65 % | +2.49 % | +16.38 % | +11.71 % |
| Case 3 | +4.45 % | +4.00 % | -3.62 % | +6.38 % |

Les écarts relatifs des charges verticales sont compris entre
environ 2.49 % et 4.85 %.

Pour les charges longitudinales, les écarts sont plus importants
et varient selon le cas étudié et le point de mesure.

### 4.3. Analyse des résultats

La comparaison montre une bonne concordance entre les charges
verticales maximales obtenues par simulation et celles mesurées
lors des essais de chute.

Dans les trois cas étudiés, les charges verticales maximales
simulées sont légèrement supérieures aux valeurs expérimentales.

Les écarts relatifs restent inférieurs à 5 % pour les composantes
verticales WA-V et GC-V.

En revanche, les composantes longitudinales présentent des écarts
plus importants. Ces différences peuvent être liées à la complexité
des interactions entre le pneumatique, le sol, les frottements
et la structure du train d'atterrissage.

Il est également important de distinguer les charges mesurées
au niveau de l'axe de la roue (WA) de celles mesurées au point
de contact avec le sol (GC), car elles correspondent à des
grandeurs physiques différentes.

### 4.4. Résultats générés

Les résultats de la reconstruction et de l'analyse sont enregistrés
dans le dossier `results/`.

Les principaux fichiers générés sont :

- `results/reconstructed_figure10.png` : reconstruction des six
  sous-figures de la Figure 10.
- `results/figure10_error_analysis.csv` : tableau récapitulatif
  des indicateurs de comparaison entre simulation et essais.

Les données temporelles originales utilisées pour cette analyse
sont stockées dans :

`literature_data/liu_2023_figure10_data/`

## 5. Limites de la comparaison

Le train d'atterrissage étudié par Liu et al. (2023) présente
une masse équivalente et une configuration mécanique beaucoup
plus importantes et complexes que celles des modèles simplifiés
développés dans ce projet.

Par conséquent, les résultats de cette publication ne peuvent
pas être utilisés comme une validation quantitative directe
des modèles 1-DOF et 2-DOF développés dans ce travail.

Cette comparaison bibliographique permet néanmoins de :

- Vérifier la cohérence physique des comportements dynamiques
  observés lors de l'impact.
- Étudier l'importance relative des charges verticales
  et longitudinales.
- Identifier les phénomènes non linéaires absents des modèles
  linéaires actuels.
- Définir des références pour les améliorations futures du modèle.

## 6. Conclusion

Cette comparaison bibliographique permet de confronter les
résultats publiés sur la dynamique des trains d'atterrissage
aux phénomènes étudiés dans ce projet.

L'analyse de la Figure 10 de Liu et al. (2023) met en évidence
une bonne concordance entre les charges verticales maximales
simulées et mesurées expérimentalement, avec des écarts relatifs
inférieurs à 5 % pour les trois cas étudiés.

Les charges longitudinales présentent des écarts plus importants,
ce qui souligne l'intérêt de prendre en compte les phénomènes
de frottement et le couplage entre les mouvements verticaux
et longitudinaux.

Par ailleurs, les caractéristiques force-déplacement non linéaires
présentées dans la littérature mettent en évidence les limites
d'une représentation reposant uniquement sur un ressort et
un amortisseur linéaires.

Ces observations constituent une base pour le développement
ultérieur d'un modèle non linéaire d'amortisseur oléopneumatique.
