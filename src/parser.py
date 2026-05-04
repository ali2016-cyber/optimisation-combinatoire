# ============================================================================
# parser.py - Chargement des instances et génération de graphes
# ============================================================================
# Rôle :
#   1. Lire les fichiers au format DIMACS (.col) → objet Graph
#   2. Générer des graphes aléatoires G(n,p)    → objet Graph
# ============================================================================

import random
import networkx as nx
from graph import Graph


# ============================================================================
# MISSION 1 — Lecture des fichiers DIMACS
# ============================================================================

def load_dimacs(filepath):
    """
    Charge un graphe depuis un fichier au format DIMACS (.col).

    Format DIMACS :
        c  → ligne de commentaire (ignorée)
        p edge n m → n sommets, m arêtes
        e u v      → arête entre u et v (numérotation 1 à n)

    Paramètre :
        filepath (str) : Chemin vers le fichier .col

    Retourne :
        graph (Graph) : Le graphe chargé
        name  (str)   : Nom du fichier (pour les résultats)

    Exemple :
        >>> G, name = load_dimacs("data/dimacs/myciel3.col")
        >>> print(G)
        Graphe : n=11 sommets, m=20 arêtes
    """

    graph = None
    name = filepath.split("/")[-1].replace(".col", "")  # Extraire le nom

    with open(filepath, 'r') as f:
        for line in f:

            line = line.strip()  # Supprimer les espaces en début/fin

            # --- Ignorer les commentaires ---
            if line.startswith('c'):
                continue

            # --- Ligne de définition du problème ---
            elif line.startswith('p'):
                # Format : "p edge n m"
                parts = line.split()
                n = int(parts[2])  # Nombre de sommets
                m = int(parts[3])  # Nombre d'arêtes (informatif)
                graph = Graph(n)
                print(f"[DIMACS] Chargement de '{name}' : n={n}, m={m}")

            # --- Ligne d'arête ---
            elif line.startswith('e'):
                # Format : "e u v"
                parts = line.split()
                u = int(parts[1]) - 1  # ⚠️ Conversion 1-indexé → 0-indexé
                v = int(parts[2]) - 1
                if graph is not None:
                    graph.add_edge(u, v)

    if graph is None:
        raise ValueError(f"Fichier invalide ou vide : {filepath}")

    print(f"[DIMACS] Graphe chargé : {graph.n} sommets, {graph.m} arêtes")
    return graph, name


# ============================================================================
# MISSION 2 — Génération de graphes aléatoires
# ============================================================================

def generate_random_graph(n, p, seed=None):
    """
    Génère un graphe aléatoire selon le modèle d'Erdős–Rényi G(n, p).

    Chaque paire de sommets (u, v) est reliée par une arête
    avec probabilité p, indépendamment des autres paires.

    Paramètres :
        n    (int)   : Nombre de sommets
        p    (float) : Densité/probabilité d'arête (0 ≤ p ≤ 1)
        seed (int)   : Graine aléatoire pour la reproductibilité

    Retourne :
        graph (Graph) : Le graphe généré
        name  (str)   : Nom descriptif de l'instance

    Exemple :
        >>> G, name = generate_random_graph(20, 0.4, seed=42)
        >>> print(name)
        random_n20_p0.4_seed42
    """

    # Nom descriptif pour les résultats
    name = f"random_n{n}_p{p}_seed{seed}"

    # Générer avec NetworkX (gère le modèle G(n,p))
    nx_graph = nx.erdos_renyi_graph(n, p, seed=seed)

    # Convertir le graphe NetworkX → notre classe Graph
    graph = Graph(n)
    for u, v in nx_graph.edges():
        graph.add_edge(u, v)

    print(f"[RANDOM] Graphe généré : n={n}, p={p}, "
          f"m={graph.m} arêtes, seed={seed}")

    return graph, name


# ============================================================================
# MISSION 3 — Générer toutes les instances de test d'un coup
# ============================================================================

def generate_all_test_instances():
    """
    Génère toutes les instances aléatoires prévues pour les expériences.

    Retourne :
        list of (Graph, str) : Liste de (graphe, nom)
    """

    instances = []

    # Combinaisons (n, p) pour les expériences
    configurations = [
        (10, 0.3),   # Tiny - peu dense
        (10, 0.5),   # Tiny - moyen
        (20, 0.3),   # Small - peu dense
        (20, 0.5),   # Small - moyen
        (30, 0.3),   # Medium - peu dense
        (30, 0.5),   # Medium - moyen
    ]

    for n, p in configurations:
        graph, name = generate_random_graph(n, p, seed=42)
        instances.append((graph, name))

    print(f"\n[INFO] {len(instances)} instances aléatoires générées.")
    return instances


# ============================================================================
# TEST RAPIDE — Exécuter ce fichier directement pour vérifier
# ============================================================================

if __name__ == "__main__":

    print("=" * 50)
    print("TEST 1 — Génération aléatoire")
    print("=" * 50)
    G, name = generate_random_graph(n=10, p=0.4, seed=42)
    print(G)
    print(f"Nom : {name}")
    print(f"Complet ? {G.is_complete()}")
    print(f"Arêtes : {G.get_edges()}")

    print("\n" + "=" * 50)
    print("TEST 2 — Toutes les instances")
    print("=" * 50)
    instances = generate_all_test_instances()
    for g, n in instances:
        print(f"  {n} → {g.n} sommets, {g.m} arêtes")