"""
Proof of concept : vérification de la possibilité d'appliquer une règle donnée,
en laissant la possibilité au solveur d'ajouter de l'information sur la règle.

Ce script instancie le système de vérification défini dans le module Gmap,
résout la satisfiabilité d'une règle définie dans le module Gmap, puis visualise
les G-Maps source (G), cible (H), membre gauche (L) et membre droit (R)
de la règle sous forme de graphes Graphviz colorés par dimension d'involution.

Utilisation typique :
    Lancer directement le script. Les graphes sont rendus au format PNG
    et ouverts automatiquement si le système Z3 trouve une solution.
"""

from z3 import *
import numpy as np

from graphviz import Graph
from networkx.drawing.nx_agraph import graphviz_layout

import Gmap as Gmap


# ---------------------------------------------------------------------------
# Construction et résolution du système de contraintes
# ---------------------------------------------------------------------------

test = Gmap.Main(2, 12, 18, 12, 18)
test.rule_exception()
is_sat = test.check()

if is_sat == sat:
    matrixG, matrixH, matrixL, matrixR = test.extract_model()
else:
    matrixG, matrixH, matrixL, matrixR = None, None, None, None
    print("Problème non satisfiable.")


# ---------------------------------------------------------------------------
# Visualisation
# ---------------------------------------------------------------------------

def matrix_to_graphviz(adj_matrix, node_names=None):
    """Convertit une matrice d'adjacence de G-Map en graphe Graphviz non orienté.

    La matrice encode les dimensions des involutions comme poids d'arêtes.
    Les dimensions sont représentées par des couleurs distinctes, et -1 indique
    l'absence de liaison entre deux brins.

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


# ---------------------------------------------------------------------------
# Rendu des graphes si le système est satisfiable
# G et H : G-Maps source et cible de la transformation
# L et R : membres gauche et droit de la règle
# ---------------------------------------------------------------------------

if matrixG is not None:
    g = matrix_to_graphviz(matrixG)
    g.render("grapheG", format="png", view=True)

    h = matrix_to_graphviz(matrixH)
    h.render("grapheH", format="png", view=True)

if matrixR is not None:
    r = matrix_to_graphviz(matrixR)
    r.render("grapheR", format="png", view=True)

    l = matrix_to_graphviz(matrixL)
    l.render("grapheL", format="png", view=True)