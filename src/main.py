# ============================================================================
# main.py - Chef d'orchestre des expériences
# ============================================================================
# Rôle :
#   Lancer B&B et ILP sur toutes les instances, comparer les résultats
#   et produire le tableau CSV pour le rapport.
# ============================================================================

import os

import time
import pandas as pd
from  parser           import generate_random_graph, load_dimacs
from branch_and_bounds import solve_bb
from ilps_solveur       import solve_ilp

# ============================================================================
# CONFIGURATION — Instances et chemins
# ============================================================================

# Chemin racine du projet (dossier parent de src/)
BASE_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR  = os.path.join(BASE_DIR, "data", "dimacs")
RESULTS   = os.path.join(BASE_DIR, "results", "experiments.csv")

# Instances aléatoires : (n, p, seed)
RANDOM_INSTANCES = [
    (10, 0.3, 42),
    (10, 0.5, 42),
    (20, 0.3, 42),
    (20, 0.5, 42),
    (30, 0.3, 42),
    (30, 0.5, 42),
]

# Instances DIMACS : (fichier, χ(G) connu)
DIMACS_INSTANCES = [
    ("myciel3.col",   4),
    ("myciel4.col",   5),
    ("queen5_5.col",  5),
]

# ============================================================================
# FONCTION — Afficher un résultat proprement
# ============================================================================

def print_result(name, n, m, result_bb, result_ilp):
    """Affiche la comparaison B&B vs ILP pour une instance."""

    match = "✅" if result_bb['chi'] == result_ilp['chi'] else "❌"

    print(f"\n{'─'*60}")
    print(f"Instance : {name}")
    print(f"  n={n} sommets, m={m} arêtes")
    print(f"{'─'*60}")
    print(f"  {'Méthode':<15} {'χ(G)':<8} {'Temps (s)':<12} {'Nœuds B&B'}")
    print(f"  {'B&B':<15} {result_bb['chi']:<8} {result_bb['time']:<12.4f} "
          f"{result_bb['nodes_explored']}")
    print(f"  {'ILP (PuLP)':<15} {result_ilp['chi']:<8} {result_ilp['time']:<12.4f} -")
    print(f"  Résultats identiques ? {match}")


# ============================================================================
# FONCTION — Exécuter une instance complète
# ============================================================================

def run_instance(graph, name, chi_known=None):
    """
    Lance B&B et ILP sur un graphe et retourne les résultats.

    Paramètres :
        graph     (Graph) : Le graphe à résoudre
        name      (str)   : Nom de l'instance
        chi_known (int)   : χ(G) connu (pour validation, None si inconnu)

    Retourne :
        dict : Résultats combinés des deux méthodes
    """

    print(f"\n{'═'*60}")
    print(f"INSTANCE : {name}")
    print(f"{'═'*60}")

    # --- Lancer B&B ---
    print("\n>>> Branch and Bound :")
    result_bb = solve_bb(graph)

    # --- Lancer ILP ---
    print("\n>>> ILP Solver :")
    result_ilp = solve_ilp(graph)

    # --- Afficher comparaison ---
    print_result(name, graph.n, graph.m, result_bb, result_ilp)

    # --- Validation si χ connu ---
    if chi_known is not None:
        bb_ok  = "✅" if result_bb['chi']  == chi_known else "❌"
        ilp_ok = "✅" if result_ilp['chi'] == chi_known else "❌"
        print(f"  Validation (χ connu={chi_known}) : B&B {bb_ok}  ILP {ilp_ok}")

    return {
        'instance'      : name,
        'n'             : graph.n,
        'm'             : graph.m,
        'chi_bb'        : result_bb['chi'],
        'chi_ilp'       : result_ilp['chi'],
        'chi_known'     : chi_known,
        'time_bb'       : round(result_bb['time'],  4),
        'time_ilp'      : round(result_ilp['time'], 4),
        'nodes_bb'      : result_bb['nodes_explored'],
        'match'         : result_bb['chi'] == result_ilp['chi'],
    }


# ============================================================================
# PROGRAMME PRINCIPAL
# ============================================================================

def main():

    print("╔══════════════════════════════════════════════════════╗")
    print("║   GCP — Expériences Branch and Bound vs ILP          ║")
    print("║   Optimisation Combinatoire — L3 Maths/Info          ║")
    print("╚══════════════════════════════════════════════════════╝")

    all_results = []

    # =========================================================
    # PARTIE 1 — Instances aléatoires
    # =========================================================

    print("\n\n" + "█"*60)
    print("PARTIE 1 — GRAPHES ALÉATOIRES")
    print("█"*60)

    for (n, p, seed) in RANDOM_INSTANCES:
        graph, name = generate_random_graph(n, p, seed=seed)
        row = run_instance(graph, name, chi_known=None)
        all_results.append(row)

    # =========================================================
    # PARTIE 2 — Instances DIMACS
    # =========================================================

    print("\n\n" + "█"*60)
    print("PARTIE 2 — INSTANCES DIMACS")
    print("█"*60)

    for (filename, chi_known) in DIMACS_INSTANCES:
        filepath = os.path.join(DATA_DIR, filename)
        try:
            graph, name = load_dimacs(filepath)
            row = run_instance(graph, name, chi_known=chi_known)
            all_results.append(row)
        except FileNotFoundError:
            print(f"\n⚠️  Fichier non trouvé : {filepath} — ignoré")

    # =========================================================
    # PARTIE 3 — Sauvegarder les résultats en CSV
    # =========================================================

    print("\n\n" + "█"*60)
    print("PARTIE 3 — SAUVEGARDE DES RÉSULTATS")
    print("█"*60)

    # Créer le dossier results/ si nécessaire
    os.makedirs(os.path.dirname(RESULTS), exist_ok=True)

    df = pd.DataFrame(all_results, columns=[
        'instance', 'n', 'm',
        'chi_bb', 'chi_ilp', 'chi_known',
        'time_bb', 'time_ilp',
        'nodes_bb', 'match'
    ])

    df.to_csv(RESULTS, index=False)

    # =========================================================
    # PARTIE 4 — Afficher le tableau final
    # =========================================================

    print(f"\n✅ Résultats sauvegardés dans : {RESULTS}")
    print(f"\n{'═'*60}")
    print("TABLEAU RÉCAPITULATIF")
    print(f"{'═'*60}")
    print(df.to_string(index=False))

    # Statistiques globales
    total     = len(df)
    matches   = df['match'].sum()
    print(f"\n{'─'*60}")
    print(f"Total instances testées : {total}")
    print(f"B&B == ILP              : {matches}/{total} ✅")
    print(f"Temps moyen B&B         : {df['time_bb'].mean():.4f}s")
    print(f"Temps moyen ILP         : {df['time_ilp'].mean():.4f}s")


# ============================================================================
# POINT D'ENTRÉE
# ============================================================================

if __name__ == "__main__":
    main()