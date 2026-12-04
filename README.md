# XOPT : génération de contraintes pour les contrefactuels temporels en planification mixte en nombres entiers

Ce dépôt contient le code, les données et les enregistrements de calcul de l'article « Constraint generation for temporal counterfactuals in mixed-integer planning » de Madani Bezoui. C'est la version 1.0.4 de l'artefact de recherche, archivée sur Zenodo sous le DOI concept [10.5281/zenodo.23458561](https://doi.org/10.5281/zenodo.23458561). English version: [README.en.md](README.en.md).

XOPT cherche les modifications bornées de coûts et de capacités les moins chères qui rendent optimale une propriété préférée d'un plan, dans des modèles de planification à activations binaires et recours continu. Des budgets limitent le nombre de paramètres et le nombre de périodes qu'une explication peut modifier.

## Contenu

| Emplacement | Contenu |
|---|---|
| `experiments/src/` | Modèles, oracles et méthodes en Julia : génération de contraintes avec coupes duales et coupes de trajectoire, menus de capacités, rayon de stabilité, leviers de recours, engagement de centrales et références par énumération |
| `experiments/scripts/` | Pilotes des études, lanceurs parallèles, scripts d'analyse, script des figures et validateurs |
| `experiments/test/` | Huit suites de tests Julia et les tests Python |
| `experiments/results/` | Les enregistrements de toutes les études (43 fichiers JSONL, 2 668 enregistrements) et les synthèses qui en découlent |
| `experiments/results/corrections_20261024/` et `corrections_20261028/` | Les vérifications ultérieures, séparées des enregistrements d'origine |
| `experiments/provenance/` | Empreintes et copies du code qui a produit les enregistrements |
| `experiments/docs/` | Protocoles datés des études et [état courant](experiments/docs/current_status.md) |
| `data/` | Entrées UCI Online Retail et NHS England, séries traitées et sommes de contrôle |
| `experiments/data/pglib_uc/` | Cas d'engagement de centrales PGLib-UC |

`uc.jl` est le code d'engagement de centrales utilisé dans l'article, et `uc2.jl` contient des variantes exploratoires que l'article n'utilise pas. `literature_cg.jl` réimplémente la méthode d'Engelhardt et al. avec les modèles et le solveur de ce dépôt. Ce n'est pas le logiciel de ses auteurs.

## Installation

Le code demande Julia 1.11 avec le fichier de verrouillage `experiments/Manifest.toml`, et Python 3.11 avec les versions fixées dans `experiments/requirements.txt`. Le solveur HiGHS est installé avec l'environnement Julia et ne demande aucune licence.

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r experiments/requirements.txt
```

Toutes les commandes se lancent depuis la racine du dépôt. `JULIA_BIN` et `PYTHON_BIN` peuvent désigner d'autres exécutables, y compris des chemins avec des espaces.

## Vérifier les résultats enregistrés

```bash
PYTHON_BIN="$PWD/.venv/bin/python" bash experiments/scripts/reproduce.sh --no-pdf
```

Cette commande compare les enregistrements et les entrées à leurs empreintes, installe l'environnement Julia et lance les suites de tests. Elle s'arrête au premier enregistrement ou à la première entrée qui ne correspond pas, et ne réécrit rien. Elle ne relance pas les études.

## Relancer les études

```bash
XOPT_RESULTS_DIR=/tmp/xopt-rerun XOPT_WORKERS=2 \
  PYTHON_BIN="$PWD/.venv/bin/python" \
  bash experiments/scripts/reproduce.sh --recompute --no-pdf
```

`XOPT_RESULTS_DIR` doit être un dossier nouveau ou vide, hors de `experiments/results/`, pour que les nouveaux enregistrements n'écrasent jamais ceux qui sont publiés. `XOPT_WORKERS` fixe le nombre de calculs simultanés, deux par défaut. Une relance complète prend de nombreuses heures. Les temps dépendent de la machine et de sa charge, si bien que les calculs arrêtés par une limite de temps peuvent finir autrement. Cette commande ne calcule pas les rayons de stabilité et ne refait pas les six réparations de chronométrage de l'étude 1.

| Étude de l'article | Pilote | Enregistrements dans `experiments/results/` | Analyse |
|---|---|---|---|
| Étude principale, 320 calculs | `run_experiments.jl` avec les profils `correctness`, `main`, `sensitivity`, `scale`, `long`, `multifoil` et `capacity` | fichiers au nom des profils | `analyze.py` |
| Comparaison externe, 168 calculs | `run_external_reference.jl` | `external_reference` | `analyze_external.py` |
| Référence à une coordonnée, 108 calculs | `run_single_lever.jl` | `single_lever` | `analyze.py` et `analyze_audit.py` |
| Étude 1, 256 calculs | `run_revision.jl` avec `extended`, `compound` et `capacity_stress`, puis `run_timing_repairs.jl` | `revision_*` | `analyze_revision.py` |
| Étude 2, 1 216 calculs | `launch_workers.py audit`, qui lance `run_audit.jl` | `audit_*` | `analyze_audit.py` |
| Étude 3, 40 + 210 calculs | `launch_workers.py levers`, qui lance `run_levers.jl` | `levers_enum_*` et `levers_bench_*` | `analyze_levers.py` |
| Étude 4, 140 + 160 calculs | `launch_workers.py uc`, qui lance `run_uc.jl` | `uc_enum_*` et `uc_bench_*` | `analyze_uc.py` |
| Rayons de stabilité, 50 témoins | `run_robustness.jl` | `robustness` et `corrections_20261028/` | `analyze.py` |

Les scripts d'analyse calculent les nombres donnés dans le texte et les tableaux, et écrivent les tableaux dans `article/tables/`. `experiments/scripts/paper_figures.py` dessine ensuite les figures de l'article à partir des mêmes enregistrements, dans `article/figures/paper/`. Il utilise Arial si la police est installée, et sinon la police par défaut de matplotlib.

## Lire les résultats

Les demandes des modèles de commerce et d'hôpital sont observées, mais leurs coûts, capacités et foils sont construits. Les séries NHS sont des profils de charge, pas des dossiers de patients. Le modèle d'engagement de centrales est un sous-système à dix unités et un seul nœud d'un réseau de test, et les leviers de coût marginal supposent un dispatch sans rampes.

Un enregistrement `SOLVER_VALIDATED` a passé la règle d'acceptation numérique de l'article, avec des tolérances en virgule flottante. `FEASIBLE_*` garde une explication admissible dont l'optimalité n'est pas établie. `TIME_LIMIT` marque un calcul arrêté par sa limite de temps, qui peut garder une solution rapportée et ne prouve jamais l'infaisabilité. `SOLVER_INFEASIBLE` est la conclusion du solveur qu'aucune explication n'existe dans les modifications permises. Aucun certificat rationnel exact n'est produit.

Dans les études 3 et 4, l'énumération sert seulement de référence pour vérifier l'exactitude. Dans les calculs enregistrés, elle est toujours allée à son terme, car la limite de 300 secondes qui lui était passée n'était pas appliquée à l'intérieur de l'énumération à l'époque. Quarante et une des 140 références d'engagement de centrales ont duré plus de 300 secondes, jusqu'à 6 581 secondes. Le code actuel applique cette limite, donc une relance arrête ces références à 300 secondes et les enregistre comme non résolues. Leurs temps ne sont jamais comparés à ceux de la génération de contraintes.

Un calcul d'engagement de centrales avec coupes duales a annoncé le coût 0,2529 alors que l'optimum vaut 0,2044. Son enregistrement est conservé tel quel, et le calcul corrigé est rangé à part dans `corrections_20261028/`. L'article rapporte les deux.

## Versions, citation et licence

La version 1.0.4 ajoute le script des figures et réécrit la documentation. Les enregistrements, les entrées, les tests et les scripts existants sont ceux de la version 1.0.3. Chaque version garde son propre DOI sur Zenodo : [1.0.3](https://doi.org/10.5281/zenodo.24294154), [1.0.2](https://doi.org/10.5281/zenodo.23627564) et [1.0.1](https://doi.org/10.5281/zenodo.23472314). Le DOI concept mène toujours à la dernière version. Pour citer l'artefact, utiliser [CITATION.cff](CITATION.cff).

Le code est sous [licence MIT](experiments/LICENSE). Les données et les dépendances gardent leurs propres licences, listées dans [LICENSING.md](experiments/LICENSING.md). Les sources du manuscrit ne font pas partie de l'artefact.
