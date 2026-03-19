from z3 import *
import numpy as np
import time

from graphviz import Graph

import GmapAdjacencyNaive
import GmapAdjacencyTC
import GmapAlphaFuncNaive
import GmapAlphaFuncReverseNaive
import GmapAlphaFuncTC
    
# Utilisation
gmap = GmapAlphaFuncNaive.GMapMatrix(n_dim=2, num_darts=24)
gmap.add_basic_axioms()


gmap.other_axioms()


# Imposer un sous graphe de départ
gmap.add_link(0, 1, 0)  
gmap.add_link(2, 1, 1)
#gmap.add_link(2, 2, 2)   

# 1. Vérifier d'abord la satisfiabilité
start_time = time.time()
result = gmap.check()
end_time = time.time()
elapsed = end_time - start_time
print(f"Temps pour vérifier satisfaisabilité: {elapsed:.4f} secondes")

print(f"Est satisfiable? {result}")

# 2. Si SAT, extraire le modèle
if result == sat:
    start_time = time.time()
    matrix = gmap.extract_model()
    
    if matrix is not None:
        print("\nMatrice extraite:")
        print(matrix)
    end_time = time.time()
    elapsed = end_time - start_time
    print(f"Temps pour trouver un exemple: {elapsed:.4f} secondes")


def matrix_to_graphviz(adj_matrix, node_names=None):
    """
    Convertit une matrice d'adjacence pondérée (-1,0,1,2)
    en graphe Graphviz non orienté.

    -1 : pas d'arête
     0 : arête noire
     1 : arête rouge
     2 : arête bleue
    """

    n = len(adj_matrix)

    if node_names is None:
        node_names = [str(i) for i in range(n)]

    g = Graph(engine="neato")

    # ajouter les sommets
    for name in node_names:
        g.node(name)

    # ajouter les arêtes (matrice symétrique supposée)
    for i in range(n):
        for j in range(i + 1, n):
            w = adj_matrix[i][j]

            if w == -1:
                continue

            if w == 0:
                color = "black"
            elif w == 1:
                color = "red"
            elif w == 2:
                color = "blue"
            else:
                raise ValueError(f"Poids invalide: {w}")

            g.edge(node_names[i], node_names[j], color=color)

    return g

g = matrix_to_graphviz(matrix)
g.render("graphe", format="png", view=True)