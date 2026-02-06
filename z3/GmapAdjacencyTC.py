from z3 import *
import numpy as np


class GMapMatrix:
    """
    Représentation d'une G-Map par matrice d'adjacence étendue
    M[i][j] = k si brin i est lié à brin j par dimension k
    M[i][j] = -1 si pas de liaison
    """
    
    def __init__(self, n_dim: int, num_darts: int):
        """
        n_dim: dimension de la G-Map 
        num_darts: nombre total de brins
        """
        self.n_dim = n_dim  
        self.num_darts = num_darts
        
        # Matrice d'adjacence: M[i][j] = dimension de la liaison
        # Valeurs possibles: -1 (pas de liaison), 0..n_dim
        self.M = Function('M', IntSort(), IntSort(), IntSort())
        
        self.solver = Solver()
        
    def add_basic_axioms(self):
        """Ajoute les axiomes fondamentaux sur la matrice"""
        
        # Axiome 1: Cohérence des dimensions
        # Les valeurs doivent être dans [-1, n_dim]
        for i in range(self.num_darts):
            for j in range(self.num_darts):
                self.solver.add(And(self.M(i,j) >= -1, 
                                    self.M(i,j) <= self.n_dim))
                
        # Axiome 2: Symétrie des liaisons
        # Si M[i][j] = k, alors M[j][i] = k
        for i in range(self.num_darts):
            for j in range(self.num_darts):
                    self.solver.add(self.M(i,j) == self.M(j,i))
        
        # Axiome 3: Unicité par dimension par brin
        # Pour chaque brin i et chaque dimension k, 
        # exactement un j tel que M[i][j] = k
        for i in range(self.num_darts):
            for k in range(self.n_dim + 1):  
                conditions = [(self.M(i,j) == k,1) for j in range(self.num_darts)]
                self.solver.add(PbEq(conditions,1))
        
        # Axiome 5: Cycles kl
        #Pour chaque brin on peut construire un cycle kl
        for k in range(self.n_dim+1):
            for l in range(k):
                if abs(k-l)>=2:
                    self.cycle_constraint(l,k)

    def cycle_constraint(self,k,l):
        n0, n1, n2, n3 = Ints('n0 n1 n2 n3')
        
        # Les variables représentent des indices de brins
        domain_constraint = And(
            n0 >= 0, n0 <= self.num_darts +1,
            n1 >= 0, n1 <= self.num_darts +1,
            n2 >= 0, n2 <= self.num_darts +1,
            n3 >= 0, n3 <= self.num_darts +1,
        )
        
        # Formulation de l'axiome
        axiom = ForAll([n0,n1,n2,n3],
            Implies(
                And(
                    domain_constraint,
                    self.M(n0,n1) == k,
                    self.M(n1,n2) == l,
                    self.M(n2,n3) == k
                ),
                And(
                    self.M(n0,n3) == l
                )
            )
        )
        
        
        self.solver.add(axiom)


    def other_axioms(self):

        #On modélise des surfaces, pas de boucles 0 ou 1
        for i in range(self.num_darts):
                self.solver.add(And(self.M(i,i) != 0, self.M(i,i) != 1))

        #On veut des faces triangulaires
        self.triangles_constraint()
    

    def triangle_constraint(self):

        Mcf = Function('Mcf', IntSort(), IntSort(), BoolSort())

        for i in range(self.num_darts):
            for j in range(self.num_darts):
                self.solver.add(Implies(self.M(i,j)%3 < 2,Mcf(i,j)))
                self.solver.add(Implies(self.M(i,j)%3 == 2,Not(Mcf(i,j))))

        TC_Mcf = TransitiveClosure(Mcf)

        for n0 in range(self.num_darts):
            conditions = []
            for v in range(self.num_darts):
                # TC_Mcf(n0,v) est une expression booléenne
                # On veut que pour un n0 donné, exactement 6 v satisfont TC_Mcf(n0,v)
                conditions.append((TC_Mcf(n0, v), 1))
            self.solver.add(PbEq(conditions,6))
        



    def add_link(self, i: int, j: int, dim: int):
        """Ajoute une liaison α_dim entre brins i et j"""
        self.solver.add(self.M(i,j) == dim)
        self.solver.add(self.M(j,i) == dim)
    
    def check(self):
        """Vérifie la satisfiabilité"""
        return self.solver.check()
    
    def extract_model(self):
        """Extrait une matrice concrète du modèle"""
        if self.check() != sat:
            return None
        
        model = self.solver.model()
        concrete = np.full((self.num_darts, self.num_darts), -1, dtype=int)
        
        for i in range(self.num_darts):
            for j in range(self.num_darts):
                val = model.eval(self.M(i,j)).as_long()
                concrete[i][j] = val
        
        return concrete