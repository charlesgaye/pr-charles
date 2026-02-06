from z3 import *
import numpy as np
from typing import List, Tuple, Optional
from itertools import permutations
import time

class GMapMatrix:
    """
    Représentation d'une G-Map par matrice d'adjacence étendue
    M[i][j] = k si brin i est lié à brin j par dimension k
    M[i][j] = -1 si pas de liaison
    """
    
    def __init__(self, n_dim: int, num_darts: int):
        """
        n_dim: dimension de la G-Map (généralement 2 ou 3)
        num_darts: nombre total de brins
        """
        self.n_dim = n_dim +1
        self.num_darts = num_darts
        
        # Matrice d'adjacence: M(dim, i) = j signifie α_dim(i) = j
        # IMPORTANT: i ∈ [0, num_darts-1], dim ∈ [0, n_dim-1]
        self.M = Function('M', IntSort(), IntSort(), IntSort())
        
        self.solver = Solver()
        
    def add_basic_axioms(self):
        """Ajoute les axiomes fondamentaux sur la matrice"""
        
        # Axiome 1: Domaine des valeurs
        # Pour chaque dimension dim et chaque brin i,
        # M(dim, i) doit être un brin valide
        for dim in range(self.n_dim):
            for i in range(self.num_darts):
                self.solver.add(And(self.M(dim, i) >= 0, 
                                    self.M(dim, i) <= self.num_darts - 1))
        
        # Axiome 2: Involutions
        # Pour chaque dimension dim, α_dim est une involution
        # ∀i, α_dim(α_dim(i)) = i
        for dim in range(self.n_dim):
            for i in range(self.num_darts):
                self.solver.add(self.M(dim, self.M(dim, i)) == i)
        
        # Axiome 3: Permutation par dimension
        # Pour chaque dimension dim, α_dim est une permutation
        for dim in range(self.n_dim):
            # On vérifie que les images sont distinctes
            images = [self.M(dim, i) for i in range(self.num_darts)]
            self.solver.add(Distinct(*images))

        for i in range(self.num_darts):
            # On vérifie que les images sont distinctes
            images = [self.M(dim, i) for dim in range(self.n_dim)]
            self.solver.add(Distinct(*images))
        
        # Axiome 4: Commutation des involutions pour |k-l| >= 2
        # ∀i, α_k(α_l(i)) = α_l(α_k(i)) pour |k-l| >= 2
        for k in range(self.n_dim):
            for l in range(k):
                if abs(k - l) >= 2:
                    self.cycle_constraint(k,l)
    
    def cycle_constraint(self, k: int, l: int):
        """
        Constraint for kl-cycle where |k-l| >= 2
        Ensures that α_k ∘ α_l is a permutation
        """
        # Pour chaque brin i, on s'assure qu'en appliquant
        # alternativement α_k et α_l, on revient à i
        n0 = Int('n0')
        
        # Définir les autres brins du triangle
        n1 = self.M(0, n0)        # α0(n0)
        n2 = self.M(2, n1)        # α1(α0(n0))
        n3 = self.M(0, n2)        # α0(α1(α0(n0)))
        
        # Condition de fermeture: α1(n5) = n0
        cycle_condition = ForAll(
            n0,
            Implies(
                And(n0 >= 0, n0 < self.num_darts),
                And(
                    # Fermeture de l'arrête
                    self.M(2, n3) == n0
                )
            )
        )
        self.solver.add(cycle_condition)
    
    def other_axioms(self):
        """Ajoute des axiomes supplémentaires pour les surfaces"""
        
        # Pas de boucles pour les dimensions 0 et 1
        # α_0(i) ≠ i et α_1(i) ≠ i
        for i in range(self.num_darts):
            self.solver.add(self.M(0, i) != i)
            self.solver.add(self.M(1, i) != i)
            
        
        # Faces triangulaires
        self.triangle_constraint()
    
    def triangle_constraint(self):
        """Contrainte pour des faces triangulaires"""
        # Pour chaque brin n0, il existe un triangle
        n0 = Int('n0')
        
        
        # Définir les autres brins du triangle
        n1 = self.M(0, n0)        # α0(n0)
        n2 = self.M(1, n1)        # α1(α0(n0))
        n3 = self.M(0, n2)        # α0(α1(α0(n0)))
        n4 = self.M(1, n3)        # α1(α0(α1(α0(n0))))
        n5 = self.M(0, n4)        # α0(α1(α0(α1(α0(n0)))))
        
        # Condition de fermeture: α1(n5) = n0
        triangle_condition = Exists(
            n0,
            And(
                And(n0 >= 0, n0 <= self.num_darts+1),
                Or(
                    # Tous les brins sont distincts
                    n1 == n5,
                    n3 == n5,
                    # Fermeture du triangle
                    self.M(1, n5) != n0
                )
            )
        )
        self.solver.add(Not(triangle_condition))
    
    def add_link(self, i: int, j: int, dim: int):
        """Ajoute une liaison α_dim entre brins i et j"""
        if dim >= self.n_dim:
            raise ValueError(f"Dimension {dim} invalide. n_dim={self.n_dim}")
        
        self.solver.add(self.M(dim, i) == j)
        # Pas besoin d'ajouter l'inverse car c'est déjà une contrainte d'involution
    
    def check(self):
        """Vérifie la satisfiabilité"""
        return self.solver.check()
    
    def extract_model(self):
        """Extrait une matrice concrète du modèle"""
        if self.check() != sat:
            return None
        
        model = self.solver.model()
        
        # Créer une matrice (dim × num_darts)
        matrice = np.zeros((self.n_dim, self.num_darts), dtype=int)
        concrete = np.zeros((self.num_darts, self.num_darts), dtype=int) - 1
        
        for dim in range(self.n_dim):
            for i in range(self.num_darts):
                val = model.eval(self.M(dim, i)).as_long()
                concrete[val, i] = dim
                matrice[dim,i] = val
        
        return concrete
