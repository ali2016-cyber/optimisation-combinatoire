# 🎨 Graph Coloring Problem (GCP) : Branch & Bound vs ILP

Ce projet est réalisé dans le cadre du module **Optimisation Combinatoire (L3 Maths/Info)**. 
Son but est de résoudre le problème de coloration de graphes (Graph Coloring Problem - GCP) en utilisant deux méthodes et de comparer leurs performances :
1. **Un algorithme de Branch and Bound (implementer par main)** implémenté de zéro.
2. **La programmation linéaire en nombres entiers (ILP)** en utilisant le solveur `PuLP`.

## 📁 Structure du projet

Voici la structure principale du projet :

```text
optimisation-combinatoire/
├── data/
│   └── dimacs/               # Instances de test standards (fichiers .col)
├── src/
│   ├── main.py               # Point d'entrée, orchestre les expériences
│   ├── graph.py              # Structure de données pour les graphes
│   ├── branch_and_bounds.py  # Algorithme Branch and Bound
│   ├── ilps_solveur.py       # Modélisation et résolution avec PuLP (ILP)
│   ├── parser.py             # Lecture des graphes DIMACS et génération aléatoire
│   └── bornes.py             # Calcul des bornes initiales (heuristiques)
├── results/                  # Dossier contenant les résultats (ex: experiments.csv)
├── requirements.txt          # Dépendances Python nécessaires
└── Readme.md                 # Ce fichier
|___README_en.md
```

## 🛠️ Dépendances

Le projet fonctionne avec Python 3 et requiert quelques bibliothèques externes définies dans le fichier `requirements.txt` :
- `networkx`
- `pandas`
- `pulp`

Pour installer toutes les dépendances dans un environnement virtuel, exécutez la commande suivante :
```bash
pip install -r requirements.txt
```

## 🚀 Utilisation

Pour lancer les expériences comparant les deux approches (sur des graphes aléatoires et sur des graphes issus de DIMACS), exécutez le script principal depuis la racine du projet :

```bash
python src/main.py
```

### Déroulement de l'exécution
L'exécution se divise en différentes parties :
1. **Partie 1 — Instances DIMACS** : Exécute les solveurs sur des graphes de référence avec un nombre chromatique $\chi(G)$ connu (ex: myciel3.col, myciel4.col, queen5_5.col) pour valider l'exactitude des méthodes.
2. **Partie 2 — Instances aléatoires** : Teste l'algorithme B&B et le solveur ILP sur plusieurs graphes aléatoires de tailles (n=10, 20, 30) et densités différentes.
3. **Partie 3 — Sauvegarde** : Génère un fichier CSV contenant toutes les métriques de comparaison, sauvegardé dans `results/experiments.csv`.
4. **Partie 4 — Rapport final** : Affiche un tableau récapitulatif directement dans la console détaillant les temps d'exécution, le nombre de nœuds explorés (pour B&B), et la validité des résultats obtenus moyennés.

## 📊 Résultats et Métriques comparées

Dans cet outil de comparaison, vous trouverez comme point d'analyse clé :
- ✅ **Correction des valeurs** : L'algorithme vérifie que la valeur du nombre chromatique $\chi(G)$ est correcte et identique entre l'ILP et le B&B (et par rapport à la réponse DIMACS optimale si elle est connue).
- ⏱️ **Temps d'exécution** : Exprimé en secondes afin d'étudier la montée en charge.
- 🌳 **Nœuds explorés** : Métrique spécifique à B&B permettant d'apprécier la capacité à élaguer l'arbre de recherche de l'algorithme par rapport à une résolution par défaut.
