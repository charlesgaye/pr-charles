# PR Charles

Ce dépôt regroupe un ensemble de fichiers Python utilisant la bibliothèque Z3 (solveur SMT) pour répondre à des problèmes de contraintes issus de la vérification et de la construction de règles de transformation sur des G-Maps (cartes généralisées).

## Problème scientifique

Étant donnée une règle de transformation `r` définie par ses membres `L`, `K` et `R`, le système cherche à reconstruire des G-Maps `G` et `H` telles que `H = r(G)`.

Les questions principales adressées sont :

- Existe-t-il des G-Maps `G` et `H` satisfaisant la règle, et peut-on en exhiber des exemples concrets ?
- Parmi ces G-Maps, lesquelles correspondent à des objets non dégénérés, et lesquelles à des objets dégénérés ?
- Étant donné un membre partiel d'une règle, existe-t-il un contexte dans lequel cette règle est applicable ? Le solveur peut alors compléter automatiquement la règle pour la rendre licite.

Cette dernière piste — demander au solveur de compléter ou valider une règle partielle — n'est pas encore pleinement implémentée mais constitue une ouverture naturelle du projet, rendue facilement réalisable par l'architecture mise en place.

## Architecture

| Fichier | Rôle |
|---|---|
| `GmapAdjacencyNaive.py` | Représentation par matrice d'adjacence naïve |
| `GmapAdjacencyTC.py` | Représentation par matrice d'adjacence avec fermeture transitive |
| `GmapAlphaFuncNaive.py` | Représentation par fonctions alpha naïve — **meilleure représentation identifiée** |
| `GmapAlphaFuncReverseNaive.py` | Représentation par fonctions alpha avec "méthodes inversées" mais naïve |
| `GmapAlphaFuncTC.py` | Représentation par fonctions alpha avec fermeture transitive |
| `Gmap.py` | Implémentation principale du problème, construite sur `GmapAlphaFuncNaive` |
| `z3-method-comparison.py` | Benchmark de comparaison des représentations (temps d'exécution) |
| `z3-proof-of-concept.py` | Proof of concept : paramétrage et exécution du problème principal |

## Utilisation

Toutes les classes de représentation partagent le même nom `GMapMatrix`, ce qui permet de les substituer facilement pour comparer leurs performances.

Chaque classe expose deux méthodes principales :

- `check()` — vérifie la satisfiabilité du problème de contraintes encodé.
- `extract_model()` — retourne une instance concrète (matrice d'adjacence) si le problème est satisfiable.

Le fichier `z3-method-comparison.py` illustre leur utilisation et mesure les temps d'exécution pour chaque représentation.

Le fichier `z3-proof-of-concept.py` contient un exemple complet : construction du problème via `Gmap.Main`, résolution, et visualisation des G-Maps résultantes avec Graphviz.

## Installation

### Dépendances Python

```bash
pip install z3-solver numpy graphviz
```

### Graphviz (binaires système)

Le package Python `graphviz` requiert également l'installation des binaires Graphviz sur le système :

- **Linux** : `sudo apt install graphviz`
- **macOS** : `brew install graphviz`
- **Windows** : télécharger l'installateur sur [graphviz.org](https://graphviz.org/download/)

Pour vérifier l'installation : `dot -V`

Documentation complète : https://pypi.org/project/graphviz/