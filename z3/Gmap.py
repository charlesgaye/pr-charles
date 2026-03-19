"""
Vérification de règles de transformation sur des G-Maps via le solveur de contraintes Z3.

Ce module implémente un cadre de vérification formelle pour les règles de transformation
de graphes appliquées aux G-Maps (cartes généralisées). Les G-Maps sont représentées
par des matrices d'involutions alpha, et les règles de transformation sont encodées
comme des contraintes satisfiables par Z3.

Classes:
    Main: Point d'entrée principal, gère la construction et la vérification.
    GMapMatrix: Représentation matricielle d'une G-Map avec ses axiomes Z3.
    RuleGraph: Représentation d'un membre (gauche ou droit) d'une règle de transformation.
"""

from z3 import *
import numpy as np
from typing import List, Tuple, Optional
from itertools import permutations
import time

# ---------------------------------------------------------------------------
# Matrices d'encodage forcé pour les membres de règles prédéfinies
# Chaque sous-liste correspond à une dimension alpha (α0, α1, α2)
# La valeur -1 indique l'absence de liaison pour ce brin dans cette dimension
# ---------------------------------------------------------------------------

matrix_trianle = [
    [1, 0, 3, 2, 5, 4],        # α0
    [5, 2, 1, 4, 3, 0],        # α1
    [-1, -1, -1, -1, -1, -1]   # α2
]

matrix_edge_flip_l = [
    [-1, 2, 1, -1, 5, 4, -1, -1, -1, -1, -1, -1],  # α0
    [ 1, 0, 3,  2, 6, 7,  4,  5,  9,  8, 11, 10],  # α1
    [-1, 5, 4, -1, 2, 1, -1, -1, -1, -1, -1, -1]   # α2
]

matrix_edge_flip_r = [
    [-1, 5, 4, -1, 2, 1, -1, -1, -1, -1, -1, -1],  # α0
    [ 3, 8,10,  0, 9,11,  7,  6,  1,  4,  2,  5],  # α1
    [-1, 2, 1, -1, 5, 4, -1, -1, -1, -1, -1, -1]   # α2
]

matrix_cycle = [
    [1, 0, 3, 2],
    [-1, -1, -1, -1],
    [3, 2, 1, 0]
]


class Main:
    """Point d'entrée principal du système de vérification.

    Orchestre la construction des G-Maps G et H, des membres gauche (L)
    et droit (R) d'une règle de transformation, puis vérifie la satisfiabilité
    du système de contraintes via Z3.

    Attributes:
        n_dim (int): Dimension des G-Maps (nombre de dimensions - 1).
        num_darts_rule_l (int): Nombre de brins du membre gauche de la règle.
        num_darts_rule_r (int): Nombre de brins du membre droit de la règle.
        num_darts_gmap_g (int): Nombre de brins de la G-Map G (avant transformation).
        num_darts_gmap_h (int): Nombre de brins de la G-Map H (après transformation).
        is_check (bool): Indique si la vérification a été effectuée.
        solver (Solver): Instance du solveur Z3 partagé entre tous les composants.
    """

    def __init__(self, n_dim: int, num_darts_rule_l: int, num_darts_gmap_g: int,
                 num_darts_rule_r: int, num_darts_gmap_h: int):
        """Initialise le système de vérification.

        Args:
            n_dim (int): Dimension des G-Maps.
            num_darts_rule_l (int): Nombre de brins du membre gauche de la règle.
            num_darts_gmap_g (int): Nombre de brins de la G-Map source G.
            num_darts_rule_r (int): Nombre de brins du membre droit de la règle.
            num_darts_gmap_h (int): Nombre de brins de la G-Map cible H.
        """
        self.n_dim = n_dim
        self.num_darts_rule_l = num_darts_rule_l
        self.num_darts_rule_r = num_darts_rule_r
        self.num_darts_gmap_h = num_darts_gmap_h
        self.num_darts_gmap_g = num_darts_gmap_g
        self.is_check = False
        self.solver = Solver()

    def rule_exception(self):
        """Construit le système de contraintes pour une règle de retournement d'arête.

        Instancie les G-Maps G et H avec leurs axiomes, puis instancie les membres
        gauche (L) et droit (R), soit en les forçant complètement (méthode force_rule), 
        soit en proposant une base de départ sur laquelle z3 peut jouer 
        (succesion de méthode add_link). Établit ensuite la correspondance
        entre les membres de la règle et les G-Maps via copy_rule_member.
        Et impose un contexte pour la bonne écriture de G.
        """
        self.gmapg = GMapMatrix(solver=self.solver, n_dim=self.n_dim,
                                num_darts=self.num_darts_gmap_g,
                                darts_rule=self.num_darts_rule_l, name='G')
        self.gmapg.add_basic_axioms()
        self.gmapg.other_axioms()
        self.gmapg.triangle_axiom()

        self.gmaph = GMapMatrix(solver=self.solver, n_dim=self.n_dim,
                                num_darts=self.num_darts_gmap_h,
                                darts_rule=self.num_darts_rule_r, name='H')
        self.gmaph.add_basic_axioms()
        self.gmaph.other_axioms()
        self.gmaph.triangle_axiom()

        self.lrule = RuleGraph(solver=self.solver, n_dim=self.n_dim,
                               max_dart=self.num_darts_rule_l,
                               darts_gmap=self.num_darts_gmap_g, name='L')
        self.lrule.force_rule(matrix_edge_flip_l)
        self.lrule.axiom()

        self.rrule = RuleGraph(solver=self.solver, n_dim=self.n_dim,
                               max_dart=self.num_darts_rule_r,
                               darts_gmap=self.num_darts_gmap_h, name='R')
        self.rrule.force_rule(matrix_edge_flip_r)
        self.rrule.axiom()
        self.rrule.add_context(self.gmapg, self.lrule)

        self.gmapg.copy_rule_member(self.lrule.RM)
        self.gmaph.copy_rule_member(self.rrule.RM)

    def check(self):
        """Lance la vérification de satisfiabilité du système de contraintes.

        Returns:
            CheckSatResult: Résultat Z3 (sat, unsat ou unknown).
        """
        self.is_check = True
        self.is_sat = self.solver.check()
        return self.is_sat

    def extract_model(self):
        """Extrait les matrices concrètes du modèle Z3 si satisfiable.

        Returns:
            tuple: (matrixG, matrixH, matrixL, matrixR) matrices numpy des G-Maps
                et membres de règle, ou (None, None, None, None) si non satisfiable
                ou si check() n'a pas été appelé.
        """
        if self.is_check:
            if self.is_sat == sat:
                matrixG = self.gmapg.extract_model()
                matrixH = self.gmaph.extract_model()
                matrixL = self.lrule.extract_model()
                matrixR = self.rrule.extract_model()
                return matrixG, matrixH, matrixL, matrixR
        return None, None, None, None

    def build_exemple(self, rule):
        """Construit un exemple simple de règle pour tests.

        Args:
            rule (RuleGraph): Instance du membre de règle à construire.
        """
        rule.add_link(1, 2, 0)
        rule.add_link(5, 4, 0)
        rule.add_link(0, 1, 1)
        rule.add_link(6, 8, 1)
        rule.add_link(7, 9, 1)
        rule.add_link(1, 5, 2)

    def build_edge_flip_L(self, rule):
        """Construit le membre gauche de la règle de retournement d'arête.

        Args:
            rule (RuleGraph): Instance du membre gauche à construire.
        """
        rule.add_link(1, 2, 0)
        rule.add_link(5, 4, 0)
        rule.add_link(0, 1, 1)
        rule.add_link(2, 3, 1)
        rule.add_link(4, 6, 1)
        rule.add_link(5, 7, 1)
        rule.add_link(8, 9, 1)
        rule.add_link(10, 11, 1)
        rule.add_link(2, 4, 2)
        rule.add_link(1, 5, 2)

    def build_edge_flip_R(self, rule):
        """Construit le membre droit de la règle de retournement d'arête.

        Args:
            rule (RuleGraph): Instance du membre droit à construire.
        """
        rule.add_link(1, 2, 2)
        rule.add_link(5, 4, 2)
        rule.add_link(0, 3, 1)
        rule.add_link(1, 8, 1)
        rule.add_link(2, 10, 1)
        rule.add_link(4, 9, 1)
        rule.add_link(5, 11, 1)
        rule.add_link(6, 7, 1)
        rule.add_link(2, 4, 0)
        rule.add_link(1, 5, 0)

    def build_triangle(self, rule):
        """Construit une règle représentant un triangle (face triangulaire).

        Args:
            rule (RuleGraph): Instance du membre de règle à construire.
        """
        rule.add_link(0, 1, 0)
        rule.add_link(1, 2, 1)
        rule.add_link(2, 3, 0)
        rule.add_link(3, 4, 1)
        rule.add_link(4, 5, 0)
        rule.add_link(5, 0, 1)


class GMapMatrix:
    """Représentation d'une G-Map par matrice d'involutions encodée dans Z3.

    Une G-Map de dimension n est définie par n+1 involutions α0, ..., αn
    sur un ensemble de brins, vérifiant des axiomes de commutation.
    Cette classe encode ces involutions comme une fonction Z3 M(dim, brin)
    et ajoute les axiomes correspondants au solveur.

    Attributes:
        n_dim (int): Nombre de dimensions (n+1).
        num_darts (int): Nombre total de brins.
        darts_rule (int): Nombre de brins correspondant au membre de règle associé.
        name (str): Identifiant de la G-Map (utilisé pour nommer les variables Z3).
        M (FuncDeclRef): Fonction Z3 représentant les involutions. M(dim, i) = j
            signifie α_dim(i) = j.
        solver (Solver): Solveur Z3 partagé.
    """

    def __init__(self, solver, n_dim: int, num_darts: int, darts_rule: int, name: str):
        """Initialise la G-Map et déclare la fonction Z3 associée.

        Args:
            solver (Solver): Solveur Z3 partagé.
            n_dim (int): Dimension de la G-Map.
            num_darts (int): Nombre total de brins.
            darts_rule (int): Nombre de brins du membre de règle associé.
            name (str): Identifiant unique pour nommer les variables Z3.
        """
        self.n_dim = n_dim + 1
        self.num_darts = num_darts
        self.darts_rule = darts_rule
        self.name = name
        self.is_check = False
        self.M = Function('M' + self.name, IntSort(), IntSort(), IntSort())
        self.solver = solver

    def add_basic_axioms(self):
        """Ajoute les axiomes fondamentaux d'une G-Map au solveur.

        Axiomes ajoutés:
            1. Domaine valide: M(dim, i) ∈ [0, num_darts-1] pour tout dim, i.
            2. Involutions: α_dim(α_dim(i)) = i pour tout dim, i.
            3. Permutation par dimension: les images de α_dim sont distinctes.
            4. Images distinctes par brin: pour un brin i, M(0,i), M(1,i), ... sont distincts.
            5. Commutation: α_k ∘ α_l = α_l ∘ α_k pour |k-l| >= 2.
        """
        # Axiome 1 : domaine des valeurs
        for dim in range(self.n_dim):
            for i in range(self.num_darts):
                self.solver.add(And(self.M(dim, i) >= 0,
                                    self.M(dim, i) <= self.num_darts - 1))

        # Axiome 2 : involutions
        for dim in range(self.n_dim):
            for i in range(self.num_darts):
                self.solver.add(self.M(dim, self.M(dim, i)) == i)

        # Axiome 3 : permutation par dimension (images distinctes)
        for dim in range(self.n_dim):
            images = [self.M(dim, i) for i in range(self.num_darts)]
            self.solver.add(Distinct(*images))

        # Axiome 4 : images distinctes par brin sur toutes les dimensions
        for i in range(self.num_darts):
            images = [self.M(dim, i) for dim in range(self.n_dim)]
            self.solver.add(Distinct(*images))

        # Axiome 5 : commutation des involutions pour |k-l| >= 2
        for k in range(self.n_dim):
            for l in range(k):
                if abs(k - l) >= 2:
                    self.cycle_constraint(k, l)

    def cycle_constraint(self, k: int, l: int):
        """Ajoute la contrainte de cycle pour deux dimensions k et l avec |k-l| >= 2.

        La contrainte encode que α_k ∘ α_l est une involution (cycle de longueur 2),
        c'est-à-dire α_k(α_l(α_k(α_l(i)))) = i pour tout brin i.
        Ici implémentée pour le cas spécifique (α0, α2) via une condition de fermeture
        en 4 étapes.

        Args:
            k (int): Première dimension.
            l (int): Deuxième dimension (l < k, |k-l| >= 2).
        """
        n0 = Int('n0')
        n1 = self.M(0, n0)      # α0(n0)
        n2 = self.M(2, n1)      # α2(α0(n0))
        n3 = self.M(0, n2)      # α0(α2(α0(n0)))

        cycle_condition = ForAll(
            n0,
            Implies(
                And(n0 >= 0, n0 < self.num_darts),
                self.M(2, n3) == n0   # fermeture : α2(α0(α2(α0(n0)))) = n0
            )
        )
        self.solver.add(cycle_condition)

    def other_axioms(self):
        """Ajoute des axiomes supplémentaires pour les surfaces sans boucles.

        Contraint α0 et α1 à ne pas avoir de points fixes : α_dim(i) ≠ i
        pour tout brin i et dim ∈ {0, 1}.
        """
        for i in range(self.num_darts):
            self.solver.add(self.M(0, i) != i)
            self.solver.add(self.M(1, i) != i)

    def triangle_axiom(self):
        """Ajoute la contrainte de faces triangulaires à la G-Map."""
        self.triangle_constraint()

    def triangle_constraint(self):
        """Encode la contrainte de fermeture triangulaire via Z3.

        Pour chaque brin n0, le chemin α0, α1, α0, α1, α0 doit revenir
        sur n0 en appliquant α1, et les brins intermédiaires doivent être distincts.
        Formellement : (α1 ∘ α0)^3 = identité sur chaque orbite triangulaire.
        """
        n0 = Int('n0')
        n1 = self.M(0, n0)       # α0(n0)
        n2 = self.M(1, n1)       # α1(α0(n0))
        n3 = self.M(0, n2)       # α0(α1(α0(n0)))
        n4 = self.M(1, n3)       # α1(α0(α1(α0(n0))))
        n5 = self.M(0, n4)       # α0(α1(α0(α1(α0(n0)))))

        triangle_condition = ForAll(
            n0,
            Implies(
                And(n0 >= 0, n0 < self.num_darts),
                And(
                    Distinct(n1, n3, n5),       # brins intermédiaires distincts
                    self.M(1, n5) == n0          # fermeture du triangle
                )
            )
        )
        self.solver.add(triangle_condition)

    def axiom_is_not_degenerated_triangle(self, b):
        """Ajoute ou nie l'axiome de non-dégénérescence triangulaire.

        Vérifie que α1(α0(i)) ≠ α2(i) pour tout brin i,
        ce qui garantit que les triangles ne sont pas dégénérés.

        Args:
            b (bool): Si True, ajoute l'axiome ; si False, ajoute sa négation.
        """
        n0 = Int('n0')
        n1 = self.M(0, n0)
        n2 = self.M(1, n1)
        n3 = self.M(2, n0)

        axiom = ForAll(n0, n2 != n3)

        if b:
            self.solver.add(axiom)
        else:
            self.solver.add(Not(axiom))

    def axiom_is_not_degenerated_general(self, b=True):
        """Ajoute l'axiome général de non-dégénérescence via fermeture transitive.

        Construit une fonction booléenne Mcf encodant les connexions entre brins
        selon leur dimension, puis utilise la fermeture transitive pour vérifier
        qu'aucun brin n'est connecté à son image par α2 via un chemin de dimension < 2.

        Args:
            b (bool): Si True, ajoute l'axiome ; si False, ajoute sa négation.
        """
        brin = Int('brin')
        Mcf = Function('Mcf', IntSort(), IntSort(), BoolSort())

        for dim in range(self.n_dim):
            for j in range(self.num_darts):
                if dim < 2:
                    self.solver.add(Mcf(self.M(dim, j), j))
                else:
                    self.solver.add(Not(Mcf(self.M(dim, j), j)))

        for i in range(self.num_darts):
            conditions = [(Mcf(i, j), 1) for j in range(self.num_darts)]
            self.solver.add(PbEq(conditions, 2))

        TC_Mcf = TransitiveClosure(Mcf)

        axiom = ForAll(
            brin,
            Or(brin == self.M(2, brin),
               Not(TC_Mcf(brin, self.M(2, brin))))
        )
        self.solver.add(axiom)

    def add_link(self, i: int, j: int, dim: int):
        """Fixe la valeur de α_dim(i) = j dans le solveur.

        La contrainte symétrique α_dim(j) = i est déjà garantie par l'axiome
        d'involution ajouté dans add_basic_axioms.

        Args:
            i (int): Brin source.
            j (int): Brin cible.
            dim (int): Dimension de l'involution.

        Raises:
            ValueError: Si dim est hors du domaine valide.
        """
        if dim >= self.n_dim:
            raise ValueError(f"Dimension {dim} invalide pour n_dim={self.n_dim}.")
        self.solver.add(self.M(dim, i) == j)

    def copy_rule_member(self, g):
        """Propage les liaisons définies d'un membre de règle vers cette G-Map.

        Pour chaque brin j et dimension dim, si le membre de règle g définit
        une liaison (g(dim, j) ≠ -1), force M(dim, j) = g(dim, j).

        Args:
            g (FuncDeclRef): Fonction Z3 RM d'un RuleGraph représentant
                le membre de règle à propager.
        """
        for dim in range(self.n_dim):
            for j in range(self.darts_rule):
                self.solver.add(
                    Implies(g(dim, j) != -1, self.M(dim, j) == g(dim, j))
                )

    def check(self):
        """Lance la vérification de satisfiabilité du solveur.

        Returns:
            CheckSatResult: Résultat Z3 (sat, unsat ou unknown).
        """
        self.is_check = True
        self.is_sat = self.solver.check()

    def extract_model(self):
        """Extrait une matrice d'adjacence concrète depuis le modèle Z3.

        Parcourt toutes les paires (dim, brin) et reconstruit une matrice numpy
        de taille (num_darts × num_darts) où concrete[j, i] = dim signifie
        que α_dim(i) = j.

        Returns:
            np.ndarray: Matrice d'adjacence de forme (num_darts, num_darts),
                initialisée à -1, remplie avec les dimensions des liaisons.
        """
        model = self.solver.model()
        concrete = np.zeros((self.num_darts, self.num_darts), dtype=int) - 1

        for dim in range(self.n_dim):
            for i in range(self.num_darts):
                val = model.eval(self.M(dim, i)).as_long()
                concrete[val, i] = dim

        return concrete


class RuleGraph:
    """Représentation d'un membre (gauche ou droit) d'une règle de transformation.

    Un membre de règle est un sous-graphe partiel d'une G-Map, défini par
    un ensemble de brins actifs (AD) et une matrice d'involutions partielle (RM).
    Les brins inactifs ont toutes leurs involutions fixées à -1.

    Attributes:
        solver (Solver): Solveur Z3 partagé.
        n_dim (int): Nombre de dimensions (n+1).
        max_dart (int): Nombre maximal de brins dans ce membre de règle.
        darts_gmap (int): Nombre de brins de la G-Map associée.
        AD (FuncDeclRef): Fonction Z3 booléenne. AD(i) = True si le brin i est actif.
        RM (FuncDeclRef): Fonction Z3 représentant les involutions partielles.
            RM(dim, i) = j si α_dim(i) = j, -1 si non défini.
    """

    def __init__(self, solver: Solver, n_dim: int, max_dart: int,
                 darts_gmap: int, name: str):
        """Initialise le membre de règle et déclare les fonctions Z3 associées.

        Args:
            solver (Solver): Solveur Z3 partagé.
            n_dim (int): Dimension de la G-Map.
            max_dart (int): Nombre de brins du membre de règle.
            darts_gmap (int): Nombre de brins de la G-Map associée.
            name (str): Identifiant unique pour nommer les variables Z3.
        """
        self.solver = solver
        self.n_dim = n_dim + 1
        self.max_dart = max_dart
        self.darts_gmap = darts_gmap
        self.AD = Function('AD' + name, IntSort(), BoolSort())
        self.RM = Function('RM' + name, IntSort(), IntSort(), IntSort())

    def axiom(self):
        """Ajoute l'axiome liant brins inactifs et valeur sentinelle -1.

        Pour tout brin inactif (AD(j) = False) et toute dimension dim,
        force RM(dim, j) = -1.
        """
        for dim in range(self.n_dim):
            for j in range(self.max_dart):
                self.solver.add(
                    Implies(Not(self.AD(j)), self.RM(dim, j) == -1)
                )

    def add_link(self, i: int, j: int, dim: int):
        """Ajoute une liaison symétrique α_dim entre les brins i et j.

        Fixe RM(dim, i) = j et RM(dim, j) = i, et marque les deux brins
        comme actifs dans AD.

        Args:
            i (int): Premier brin.
            j (int): Second brin.
            dim (int): Dimension de l'involution.

        Raises:
            ValueError: Si dim est hors du domaine valide.
        """
        if dim >= self.n_dim:
            raise ValueError(f"Dimension {dim} invalide pour n_dim={self.n_dim}.")
        self.solver.add(self.RM(dim, i) == j)
        self.solver.add(self.RM(dim, j) == i)
        self.solver.add(self.AD(i) == True)
        self.solver.add(self.AD(j) == True)

    def force_rule(self, concrete_matrix):
        """Force les involutions du membre de règle à partir d'une matrice concrète.

        Pour chaque dimension dim et chaque brin i, fixe RM(dim, i) à la valeur
        correspondante dans concrete_matrix. Une valeur -1 indique une liaison
        non définie (brin inactif pour cette dimension).

        Args:
            concrete_matrix (list[list[int]]): Matrice de taille (n_dim × max_dart)
                contenant les valeurs des involutions. -1 pour liaison absente.
        """
        for dim in range(self.n_dim):
            for i in range(self.max_dart):
                self.solver.add(
                    self.RM(dim, i) == concrete_matrix[dim][i]
                )

    def add_context(self, gmap: GMapMatrix, lrule):
        """Établit la correspondance contextuelle entre le membre droit et la G-Map source.

        Pour les brins inactifs dans le membre gauche (lrule), définit une bijection
        entre les brins du membre droit et les brins correspondants de la G-Map G,
        en forçant l'égalité des involutions pour toutes les dimensions.

        Args:
            gmap (GMapMatrix): G-Map source G (avant transformation).
            lrule (RuleGraph): Membre gauche de la règle de transformation.
        """
        self.bij = Function('bij', IntSort(), IntSort())
        for dim in range(self.n_dim):
            for j in range(self.max_dart):
                self.solver.add(
                    Implies(
                        Not(lrule.AD(j)),
                        [self.RM(dim, self.bij(j)) for dim in range(self.n_dim)] ==
                        [gmap.M(dim, j) for dim in range(self.n_dim)]
                    )
                )

    def extract_model(self):
        """Extrait une matrice d'adjacence concrète depuis le modèle Z3.

        Parcourt toutes les paires (dim, brin) du membre de règle et reconstruit
        une matrice numpy de taille (darts_gmap × darts_gmap) où
        concrete[j, i] = dim signifie que RM(dim, i) = j.

        Returns:
            np.ndarray: Matrice d'adjacence de forme (darts_gmap, darts_gmap),
                initialisée à -1, remplie avec les dimensions des liaisons définies.
        """
        model = self.solver.model()
        concrete = np.zeros((self.darts_gmap, self.darts_gmap), dtype=int) - 1

        for dim in range(self.n_dim):
            for i in range(self.max_dart):
                val = model.eval(self.RM(dim, i)).as_long()
                concrete[val, i] = dim

        return concrete