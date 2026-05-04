# ============================================================================
# ilp_solver.py - Modèle PLNE pour le GCP via PuLP
# ============================================================================
# Rôle :
#   Formuler le GCP comme un programme linéaire en nombres entiers
#   et le résoudre via le solveur CBC intégré à PuLP.
#
# Sert à : vérifier et valider les résultats du B&B
# ============================================================================

import time
import pulp
from graph  import Graph
from bornes import dsatur


# ============================================================================
# FONCTION PRINCIPALE — Résolution PLNE
# ============================================================================

def solve_ilp(graph):
    """
    Résout le GCP par Programmation Linéaire en Nombres Entiers.

    Paramètre :
        graph (Graph) : Le graphe à colorier

    Retourne :
        dict : {
            'chi'      : int,   # Nombre chromatique trouvé
            'coloring' : dict,  # Coloration optimale {sommet → couleur}
            'time'     : float, # Temps de résolution en secondes
            'status'   : str    # "Optimal" ou "Infeasible"
        }
    """

    print("\n" + "="*50)
    print("ILP SOLVER — Démarrage")
    print("="*50)

    start_time = time.time()

    n = graph.n
    edges = graph.get_edges()

    # --- Borne supérieure initiale via DSATUR ---
    # Inutile d'essayer plus de couleurs que DSATUR n'en utilise
    _, ub = dsatur(graph)
    K = list(range(1, ub + 1))   # Couleurs candidates : {1, 2, ..., UB}

    print(f"[ILP] n={n} sommets, m={len(edges)} arêtes, UB={ub}")
    print(f"[ILP] Couleurs candidates : {K}")

    # =========================================================
    # ÉTAPE 1 — Créer le problème PuLP
    # =========================================================

    prob = pulp.LpProblem("Graph_Coloring", pulp.LpMinimize)

    # =========================================================
    # ÉTAPE 2 — Déclarer les variables
    # =========================================================

    # x[i][k] = 1 si sommet i reçoit couleur k
    x = {
        (i, k): pulp.LpVariable(f"x_{i}_{k}", cat='Binary')
        for i in range(n)
        for k in K
    }

    # y[k] = 1 si couleur k est utilisée
    y = {
        k: pulp.LpVariable(f"y_{k}", cat='Binary')
        for k in K
    }

    # =========================================================
    # ÉTAPE 3 — Fonction objectif : minimiser Σ y[k]
    # =========================================================

    prob += pulp.lpSum(y[k] for k in K), "Minimiser_nb_couleurs"

    # =========================================================
    # ÉTAPE 4 — Contraintes
    # =========================================================

    # (C1) Chaque sommet reçoit exactement une couleur
    for i in range(n):
        prob += (
            pulp.lpSum(x[i, k] for k in K) == 1,
            f"C1_sommet_{i}"
        )

    # (C2) Deux sommets adjacents ne peuvent pas avoir la même couleur
    for (i, j) in edges:
        for k in K:
            prob += (
                x[i, k] + x[j, k] <= y[k],
                f"C2_arete_{i}_{j}_couleur_{k}"
            )

    # (C3) Brisure de symétrie : y[k] ≤ y[k-1]
    # Force les couleurs à être utilisées dans l'ordre croissant
    for k in K:
        if k >= 2:
            prob += (
                y[k] <= y[k - 1],
                f"C3_symetrie_{k}"
            )

    # =========================================================
    # ÉTAPE 5 — Résoudre (silencieusement)
    # =========================================================

    print(f"[ILP] Résolution en cours...")

    # msg=0 → pas d'affichage du solveur CBC dans le terminal
    prob.solve(pulp.PULP_CBC_CMD(msg=0))

    elapsed = time.time() - start_time

    # =========================================================
    # ÉTAPE 6 — Extraire les résultats
    # =========================================================

    status = pulp.LpStatus[prob.status]
    print(f"[ILP] Statut : {status}")
    print(f"[ILP] Temps  : {elapsed:.4f} secondes")

    if status != "Optimal":
        print(f"[ILP] ❌ Pas de solution optimale trouvée")
        return {
            'chi'      : None,
            'coloring' : {},
            'time'     : elapsed,
            'status'   : status
        }

    # Extraire la coloration optimale
    coloring = {}
    for i in range(n):
        for k in K:
            if pulp.value(x[i, k]) == 1:
                coloring[i] = k
                break

    chi = int(pulp.value(prob.objective))

    print(f"[ILP] ✅ χ(G) = {chi}")

    return {
        'chi'      : chi,
        'coloring' : coloring,
        'time'     : elapsed,
        'status'   : status
    }


# ============================================================================
# TEST RAPIDE
# ============================================================================

if __name__ == "__main__":

    from parser import generate_random_graph, load_dimacs

    # --- Test 1 : Graphe aléatoire ---
    print("TEST 1 — Graphe aléatoire n=10, p=0.4")
    G, name = generate_random_graph(n=10, p=0.4, seed=42)

    result = solve_ilp(G)

    print(f"\n{'='*50}")
    print(f"RÉSULTAT — {name}")
    print(f"{'='*50}")
    print(f"  Statut     : {result['status']}")
    print(f"  χ(G)       : {result['chi']}")
    print(f"  Coloration : {result['coloring']}")
    print(f"  Temps      : {result['time']:.4f}s")

    valid = G.is_valid_coloring(result['coloring'])
    print(f"  Valide ?   : {'✅ OUI' if valid else '❌ NON'}")

    # --- Test 2 : DIMACS ---
    print(f"\n{'='*50}")
    print("TEST 2 — myciel3.col (χ connu = 4)")
    print(f"{'='*50}")

    import os
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    try:
        G2, name2 = load_dimacs(
            os.path.join(BASE_DIR, "data", "dimacs", "myciel3.col")
        )
        result2 = solve_ilp(G2)
        print(f"  χ(G) trouvé = {result2['chi']} "
              f"{'✅ correct' if result2['chi'] == 4 else '❌ incorrect'}")
        print(f"  Temps       = {result2['time']:.4f}s")

    except FileNotFoundError:
        print("  ⚠️  Fichier myciel3.col non trouvé")