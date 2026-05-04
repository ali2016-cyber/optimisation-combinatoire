class Graph:
    """
    Représentation d'un graphe non orienté G = (V, E).
    Utilise des sets pour une complexité O(1) sur has_edge et add_edge.
    """

    def __init__(self, n):
        self.n = n
        self.m = 0
        self.adjacency = {i: set() for i in range(n)}  # ✅ set au lieu de list

    def add_edge(self, u, v):
        if u < 0 or u >= self.n or v < 0 or v >= self.n:
            raise ValueError(f"Sommets invalides : u={u}, v={v}.")
        if u == v:
            return
        if v not in self.adjacency[u]:
            self.adjacency[u].add(v)   # ✅ .add() pour set
            self.adjacency[v].add(u)
            self.m += 1

    def remove_edge(self, u, v):
        if v in self.adjacency[u]:
            self.adjacency[u].discard(v)  # ✅ discard = remove sans erreur
            self.adjacency[v].discard(u)
            self.m -= 1

    def has_edge(self, u, v):
        return v in self.adjacency[u]   # O(1) ✅

    def neighbors(self, v):
        return self.adjacency[v]        # retourne un set

    def degree(self, v):
        return len(self.adjacency[v])

    def max_degree(self):
        if self.n == 0:
            return 0
        return max(self.degree(v) for v in range(self.n))

    def get_vertices(self):
        return list(range(self.n))

    def get_edges(self):
        edges = []
        for u in range(self.n):
            for v in self.adjacency[u]:
                if u < v:
                    edges.append((u, v))
        return edges

    def is_complete(self):
        max_edges = self.n * (self.n - 1) // 2   # ✅ entier
        return self.m == max_edges

    def is_valid_coloring(self, coloring):         # ✅ nouveau
        for u, v in self.get_edges():
            if coloring.get(u) == coloring.get(v):
                return False
        return True

    def __str__(self):                             # ✅ nouveau
        result = f"Graphe : n={self.n} sommets, m={self.m} arêtes\n"
        for v in range(self.n):
            result += f"  v{v} → {sorted(self.adjacency[v])}\n"
        return result