"""
Benchmark de comparaison des représentations de G-Maps dans Z3.

Ce module met en place un banc d'essai pour comparer différentes représentations
d'une G-Map (matrice d'adjacence naïve, fermeture transitive, fonctions alpha, etc.)
en termes de temps de vérification de satisfiabilité et d'extraction de modèle.

Il inclut également un utilitaire de visualisation des G-Maps via Graphviz,
en encodant les dimensions des involutions par des couleurs d'arêtes.

Modules de représentation comparés:
    GmapAdjacencyNaive: Représentation par matrice d'adjacence naïve.
    GmapAdjacencyTC: Représentation par matrice d'adjacence avec fermeture transitive.
    GmapAlphaFuncNaive: Représentation par fonctions alpha naïve.
    GmapAlphaFuncReverseNaive: Représentation par fonctions alpha inversées naïve.
    GmapAlphaFuncTC: Représentation par fonctions alpha avec fermeture transitive.
"""

from z3 import *
import numpy as np
import time

from graphviz import Graph

import GmapAdjacencyNaive
import GmapAdjacencyTC
import GmapAlphaFuncNaive
import GmapAlphaFuncReverseNaive
import GmapAlphaFuncTC


# ---------------------------------------------------------------------------
# Construction et vérification d'une G-Map de référence
# La représentation GmapAlphaFuncNaive est utilisée comme point de départ
# ---------------------------------------------------------------------------

gmap = GmapAlphaFuncNaive.GMapMatrix(n_dim=2, num_darts=24)
gmap.add_basic_axioms()
gmap.other_axioms()

# Sous-graphe de départ : liaisons initiales imposées
gmap.add_link(0, 1, 0)
gmap.add_link(2, 1, 1)

# Mesure du temps de vérification de satisfiabilité
start_time = time.time()
result = gmap.check()
end_time = time.time()
elapsed = end_time - start_time
print(f"Temps pour vérifier satisfaisabilité: {elapsed:.4f} secondes")
print(f"Est satisfiable? {result}")

# Extraction du modèle si satisfiable et mesure du temps d'extraction
if result == sat:
    start_time = time.time()
    matrix = gmap.extract_model()

    if matrix is not None:
        print("\nMatrice extraite:")
        print(matrix)

    end_time = time.time()
    elapsed = end_time - start_time
    print(f"Temps pour trouver un exemple: {elapsed:.4f} secondes")


# ---------------------------------------------------------------------------
# Visualisation
# ---------------------------------------------------------------------------

def matrix_to_graphviz(adj_matrix, node_names=None):
    """Convertit une matrice d'adjacence de G-Map en graphe Graphviz non orienté.

    La matrice encode les dimensions des involutions comme poids d'arêtes :
    chaque valeur indique la dimension α correspondante, ou -1 si aucune liaison.
    Les dimensions sont représentées par des couleurs distinctes.

    Convention de couleurs:
        -1 : pas d'arête (ignorée)
         0 : arête noire  (α0)
         1 : arête rouge  (α1)
         2 : arête bleue  (α2)

    Args:
        adj_matrix (list[list[int]] ou np.ndarray): Matrice d'adjacence symétrique
            de taille (n × n), où adj_matrix[i][j] est la dimension de la liaison
            entre les brins i et j, ou -1 si absente.
        node_names (list[str], optionnel): Noms des nœuds. Si None, utilise
            les indices entiers comme noms.

    Returns:
        graphviz.Graph: Objet graphe Graphviz prêt à être rendu.

    Raises:
        ValueError: Si une valeur de poids dans la matrice n'est pas dans {-1, 0, 1, 2}.
    """
    n = len(adj_matrix)

    if node_names is None:
        node_names = [str(i) for i in range(n)]

    g = Graph(engine="neato") 
    g.attr(overlap="false", sep="1.0")

    # Ajout des sommets
    for name in node_names:
        g.node(name)

    # Ajout des arêtes en ne parcourant que le triangle supérieur
    # (matrice symétrique supposée)
    couleurs = {0: "black", 1: "red", 2: "blue"}

    for i in range(n):
        for j in range(i + 1, n):
            w = adj_matrix[i][j]

            if w == -1:
                continue

            if w not in couleurs:
                raise ValueError(f"Poids invalide : {w}. Valeurs attendues : -1, 0, 1, 2.")

            g.edge(node_names[i], node_names[j], color=couleurs[w])

    return g


# Rendu du graphe extrait au format PNG
g = matrix_to_graphviz(matrix)
g.render("graphe", format="png", view=True)