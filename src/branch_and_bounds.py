# ============================================================================
# branch_and_bound.py - Algorithme exact B&B pour le GCP
# ============================================================================
# Rôle :
#   Trouver χ(G) de façon exacte par exploration arborescente
#   avec élagage basé sur les bornes LB et UB.
#
# Entrée  : un objet Graph
# Sortie  : χ(G), la coloration optimale, stats d'exploration
# ============================================================================

import time
from graph   import Graph
from bornes  import compute_bounds
import os


# ============================================================================
# CLASSE PRINCIPALE — Branch and Bound
# ============================================================================

class BranchAndBound:
    """
    Résout le GCP par Branch and Bound.

    Attributs internes :
        graph           : Le graphe G = (V, E)
        upper_bound     : Meilleure solution connue (initialisée par DSATUR)
        best_coloring   : Coloration correspondant à upper_bound
        nodes_explored  : Compteur de nœuds visités dans l'arbre
        coloring        : Coloration courante pendant l'exploration
    """

    def __init__(self, graph):
        self.graph          = graph
        self.upper_bound    = float('inf')   # UB initialisé à +∞
        self.best_coloring  = {}             # Meilleure coloration trouvée
        self.nodes_explored = 0              # Compteur de nœuds
        self.coloring       = {}             # Coloration courante

    # =========================================================
    # MÉTHODE PRINCIPALE — Point d'entrée
    # =========================================================

    def solve(self):
        """
        Lance le Branch and Bound complet.

        Retourne :
            dict : {
                'chi'            : int,   # Nombre chromatique χ(G)
                'coloring'       : dict,  # Coloration optimale
                'nodes_explored' : int,   # Nœuds explorés
                'time'           : float  # Temps en secondes
            }
        """

        print("\n" + "="*50)
        print("BRANCH AND BOUND — Démarrage")
        print("="*50)

        start_time = time.time()

        # --- Étape 1 : Calculer les bornes initiales ---
        lb, ub, coloring_dsatur, optimal = compute_bounds(self.graph)

        # Initialiser UB avec la solution DSATUR
        self.upper_bound   = ub
        self.best_coloring = coloring_dsatur.copy()

        # --- Étape 2 : Vérifier si DSATUR est déjà optimal ---
        if optimal:
            elapsed = time.time() - start_time
            print(f"\n✅ Optimal trouvé sans B&B : χ(G) = {lb}")
            return {
                'chi'            : lb,
                'coloring'       : self.best_coloring,
                'nodes_explored' : 0,
                'time'           : elapsed
            }

        # --- Étape 3 : Lancer l'exploration récursive ---
        print(f"\n[B&B] UB initiale = {ub}, LB = {lb}")
        print(f"[B&B] Exploration en cours...\n")

        self._explore(uncolored=list(range(self.graph.n)))

        elapsed = time.time() - start_time

        print(f"\n[B&B] ✅ Terminé !")
        print(f"[B&B] χ(G)             = {self.upper_bound}")
        print(f"[B&B] Nœuds explorés   = {self.nodes_explored}")
        print(f"[B&B] Temps            = {elapsed:.4f} secondes")

        return {
            'chi'            : self.upper_bound,
            'coloring'       : self.best_coloring,
            'nodes_explored' : self.nodes_explored,
            'time'           : elapsed
        }

    # =========================================================
    # MÉTHODE RÉCURSIVE — Exploration de l'arbre
    # =========================================================

    def _explore(self, uncolored):
        """
        Exploration récursive de l'arbre de recherche.

        Paramètre :
            uncolored (list) : Sommets pas encore colorés
        """

        self.nodes_explored += 1

        # --- CAS DE BASE : tous les sommets sont colorés ---
        if not uncolored:
            nb_colors = max(self.coloring.values())
            if nb_colors < self.upper_bound:
                # Nouvelle meilleure solution trouvée !
                self.upper_bound   = nb_colors
                self.best_coloring = self.coloring.copy()
                print(f"  [AMÉLIORATION] Nouvelle UB = {self.upper_bound} "
                      f"(nœud #{self.nodes_explored})")
            return

        # --- CHOIX DU SOMMET : max degré de saturation ---
        v = self._choose_vertex(uncolored)

        # --- COULEURS LICITES pour v ---
        # = couleurs non utilisées par les voisins de v
        used_by_neighbors = {
            self.coloring[neighbor]
            for neighbor in self.graph.neighbors(v)
            if neighbor in self.coloring
        }

        # Essayer les couleurs de 1 à UB-1
        # (inutile d'essayer UB ou plus → ne peut pas améliorer)
        for color in range(1, self.upper_bound):

            # --- ÉLAGAGE 1 : couleur interdite par un voisin ---
            if color in used_by_neighbors:
                continue

            # --- Affecter la couleur ---
            self.coloring[v] = color

            # Nombre de couleurs actuellement utilisées
            current_nb_colors = max(self.coloring.values())

            # --- ÉLAGAGE 2 : déjà aussi mauvais que UB ---
            if current_nb_colors >= self.upper_bound:
                del self.coloring[v]   # Backtrack
                continue

            # --- RÉCURSION : explorer plus profond ---
            remaining = [u for u in uncolored if u != v]
            self._explore(remaining)

            # --- BACKTRACKING : désaffecter v ---
            del self.coloring[v]

    # =========================================================
    # MÉTHODE AUXILIAIRE — Choisir le prochain sommet
    # =========================================================

    def _choose_vertex(self, uncolored):
        """
        Choisit le prochain sommet à colorier.
        Critère : maximum degré de saturation
                  (nombre de couleurs distinctes dans le voisinage coloré)
        En cas d'égalité : maximum degré dans G.

        Paramètre :
            uncolored (list) : Sommets non encore colorés

        Retourne :
            int : Le sommet choisi
        """

        best_vertex = -1
        best_sat    = -1
        best_deg    = -1

        for v in uncolored:
            # Couleurs distinctes dans le voisinage déjà coloré
            neighbor_colors = {
                self.coloring[u]
                for u in self.graph.neighbors(v)
                if u in self.coloring
            }
            sat = len(neighbor_colors)
            deg = self.graph.degree(v)

            if (sat > best_sat) or (sat == best_sat and deg > best_deg):
                best_vertex = v
                best_sat    = sat
                best_deg    = deg

        return best_vertex


# ============================================================================
# FONCTION UTILITAIRE — Interface simple pour main.py
# ============================================================================

def solve_bb(graph):
    """
    Interface simple pour lancer le B&B depuis main.py.

    Paramètre :
        graph (Graph) : Le graphe à résoudre

    Retourne :
        dict : Résultats complets (chi, coloring, nodes, time)
    """
    solver = BranchAndBound(graph)
    return solver.solve()


# ============================================================================
# TEST RAPIDE
# ============================================================================

if __name__ == "__main__":

    from parser import generate_random_graph, load_dimacs

    # --- Test 1 : Graphe aléatoire petit ---
    print("TEST 1 — Graphe aléatoire n=10, p=0.4")
    G, name = generate_random_graph(n=10, p=0.4, seed=42)
    result = solve_bb(G)

    print(f"\n{'='*50}")
    print(f"RÉSULTAT FINAL — {name}")
    print(f"{'='*50}")
    print(f"  χ(G)           = {result['chi']}")
    print(f"  Coloration     = {result['coloring']}")
    print(f"  Nœuds explorés = {result['nodes_explored']}")
    print(f"  Temps          = {result['time']:.4f}s")

    # Validation : la coloration est-elle propre ?
    valid = G.is_valid_coloring(result['coloring'])
    print(f"  Coloration valide ? {'✅ OUI' if valid else '❌ NON'}")

    # --- Test 2 : Fichier DIMACS ---
    print(f"\n{'='*50}")
    print("TEST 2 — myciel3.col (χ connu = 4)")
    print(f"{'='*50}")
    try:
        G2, name2 = load_dimacs("../data/dimacs/myciel3.col")
        result2   = solve_bb(G2)
        print(f"  χ(G) trouvé = {result2['chi']} "
              f"{'✅ correct' if result2['chi'] == 4 else '❌ incorrect'}")
    except FileNotFoundError:
        print("  ⚠️  Fichier myciel3.col non trouvé dans data/dimacs/")