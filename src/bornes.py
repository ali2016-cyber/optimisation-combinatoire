# ============================================================================
# bounds.py - Calcul des bornes inférieure et supérieure de χ(G)
# ============================================================================
# Rôle :
#   - Borne supérieure UB : Algorithme DSATUR (coloration heuristique)
#   - Borne inférieure LB : Détection de clique maximale (greedy)
#
# Ces bornes encadrent χ(G) : LB ≤ χ(G) ≤ UB
# Elles sont utilisées par le Branch and Bound pour élaguer l'arbre.
# ============================================================================

from graph import Graph


# ============================================================================
# BORNE SUPÉRIEURE — Algorithme DSATUR
# ============================================================================

def dsatur(graph):
    """
    Calcule une coloration propre de G via l'algorithme DSATUR.
    Fournit une borne supérieure : χ(G) ≤ nb_couleurs_utilisées.

    Principe :
        À chaque étape, colorier le sommet de plus grand degré
        de saturation (nombre de couleurs distinctes dans son voisinage).
        En cas d'égalité, prendre le sommet de plus grand degré.

    Paramètre :
        graph (Graph) : Le graphe à colorier

    Retourne :
        coloring      (dict) : {sommet → couleur} pour chaque sommet
        nb_colors     (int)  : Nombre de couleurs utilisées (= UB)

    Complexité : O(n² + m)
    """

    n = graph.n
    coloring   = {}          # coloring[v] = couleur affectée à v
    saturation = [0] * n     # saturation[v] = nb couleurs distinctes dans N(v)
    neighbor_colors = [set() for _ in range(n)]  # couleurs vues par chaque sommet

    for step in range(n):

        # --- Choisir le sommet non coloré avec max saturation ---
        # (égalité → max degré)
        best_vertex = -1
        best_sat    = -1
        best_deg    = -1

        for v in range(n):
            if v in coloring:
                continue  # Déjà colorié, on saute

            sat = saturation[v]
            deg = graph.degree(v)

            if (sat > best_sat) or (sat == best_sat and deg > best_deg):
                best_vertex = v
                best_sat    = sat
                best_deg    = deg

        v = best_vertex

        # --- Trouver la plus petite couleur licite pour v ---
        # (non utilisée par aucun voisin de v)
        used_by_neighbors = neighbor_colors[v]
        color = 1
        while color in used_by_neighbors:
            color += 1  # Essayer la couleur suivante

        # --- Affecter la couleur à v ---
        coloring[v] = color

        # --- Mettre à jour la saturation des voisins ---
        for neighbor in graph.neighbors(v):
            if neighbor not in coloring:  # Seulement les non colorés
                if color not in neighbor_colors[neighbor]:
                    neighbor_colors[neighbor].add(color)
                    saturation[neighbor] += 1

    # Nombre de couleurs utilisées = max couleur affectée
    nb_colors = max(coloring.values())

    print(f"[DSATUR] Coloration trouvée : {nb_colors} couleurs (UB = {nb_colors})")
    return coloring, nb_colors


# ============================================================================
# BORNE INFÉRIEURE — Détection de clique maximale (greedy)
# ============================================================================

def greedy_clique(graph):
    """
    Trouve une clique de grande taille par une méthode gloutonne.
    Fournit une borne inférieure : χ(G) ≥ taille_clique_trouvée.

    Principe :
        1. Trier les sommets par degré décroissant
        2. Construire une clique en ajoutant des sommets
           adjacents à tous les membres actuels

    Paramètre :
        graph (Graph) : Le graphe analysé

    Retourne :
        clique    (list) : Liste des sommets de la clique trouvée
        lb        (int)  : Taille de la clique = borne inférieure

    Note :
        Cette méthode ne garantit pas de trouver la plus grande clique
        (problème NP-difficile), mais donne une bonne borne en pratique.

    Complexité : O(n² )
    """

    # Trier les sommets par degré décroissant
    vertices_by_degree = sorted(
        range(graph.n),
        key=lambda v: graph.degree(v),
        reverse=True
    )

    best_clique = []

    # Essayer de construire une clique depuis chaque sommet
    for start in vertices_by_degree:

        clique = [start]

        # Candidats = voisins du sommet de départ
        candidates = set(graph.neighbors(start))

        for candidate in list(candidates):
            # Vérifier que candidate est adjacent à TOUS les membres
            if all(graph.has_edge(candidate, member) for member in clique):
                clique.append(candidate)

        # Garder la meilleure clique trouvée
        if len(clique) > len(best_clique):
            best_clique = clique

    lb = len(best_clique)
    print(f"[CLIQUE] Clique trouvée : {best_clique} → taille {lb} (LB = {lb})")
    return best_clique, lb


# ============================================================================
# FONCTION PRINCIPALE — Calculer LB et UB ensemble
# ============================================================================

def compute_bounds(graph):
    """
    Calcule les deux bornes encadrant χ(G) en une seule fonction.

    Retourne :
        lb          (int)  : Borne inférieure (taille clique)
        ub          (int)  : Borne supérieure (DSATUR)
        coloring_ub (dict) : Coloration produite par DSATUR
        optimal     (bool) : True si LB == UB (optimalité prouvée)
    """

    print("\n" + "="*50)
    print("CALCUL DES BORNES")
    print("="*50)

    # Borne inférieure
    clique, lb = greedy_clique(graph)

    # Borne supérieure
    coloring_ub, ub = dsatur(graph)

    # Vérification d'optimalité immédiate
    optimal = (lb == ub)

    print(f"\n[BORNES] LB = {lb} ≤ χ(G) ≤ {ub} = UB")

    if optimal:
        print(f"[BORNES] ✅ LB == UB == {lb} → χ(G) = {lb}, OPTIMAL SANS B&B !")
    else:
        print(f"[BORNES] ⚠️  Écart = {ub - lb} → B&B nécessaire")

    return lb, ub, coloring_ub, optimal


# ============================================================================
# TEST RAPIDE
# ============================================================================

if __name__ == "__main__":

    from parser import generate_random_graph

    print("TEST — Graphe aléatoire n=15, p=0.4")
    G, name = generate_random_graph(n=15, p=0.4, seed=42)
    print(G)

    lb, ub, coloring, optimal = compute_bounds(G)

    print(f"\nRésultat final :")
    print(f"  LB = {lb}")
    print(f"  UB = {ub}")
    print(f"  Coloration DSATUR : {coloring}")
    print(f"  Optimal sans B&B ? {'OUI ✅' if optimal else 'NON, B&B requis ⚠️'}")