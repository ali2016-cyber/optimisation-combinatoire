# 🎨 Graph Coloring Problem (GCP): Branch & Bound vs ILP

This project is part of the **Combinatorial Optimization (L3 Maths/CS)** module.
Its goal is to solve the Graph Coloring Problem (GCP) using two exact methods and to compare their performances:
1. **A Branch and Bound (B&B) algorithm**, implemented from scratch.
2. **Integer Linear Programming (ILP)**, using the `PuLP` solver.

## 📁 Project Structure

Here is the main structure of the project:

```text
optimisation-combinatoire/
├── data/
│   └── dimacs/               # Standard test instances (.col files)
├── src/
│   ├── main.py               # Entry point, orchestrates the experiments
│   ├── graph.py              # Data structure for graphs
│   ├── branch_and_bounds.py  # Branch and Bound algorithm
│   ├── ilps_solveur.py       # ILP modeling and solving with PuLP
│   ├── parser.py             # DIMACS graphs reader and random graph generator
│   └── bornes.py             # Initial bounds calculation (heuristics)
├── results/                  # Directory containing results (e.g., experiments.csv)
├── requirements.txt          # Required Python dependencies
├── Readme.md                 # French README
└── README_en.md              # This file
```

## 🛠️ Dependencies

The project runs on Python 3 and requires a few external libraries defined in the `requirements.txt` file:
- `networkx`
- `pandas`
- `pulp`

To install all dependencies in a virtual environment, run the following command:
```bash
pip install -r requirements.txt
```

## 🚀 Usage

To run the experiments comparing both approaches (on random graphs and DIMACS graphs), execute the main script from the root of the project:

```bash
python src/main.py
```

### Execution Flow
The execution is divided into different parts:
1. **Part 1 — DIMACS Instances**: Runs the solvers on reference graphs with a known chromatic number $\chi(G)$ (e.g., myciel3.col, myciel4.col, queen5_5.col) to validate the accuracy of the methods.
2. **Part 2 — Random Instances**: Tests the B&B algorithm and the ILP solver on several random graphs of varying sizes (n=10, 20, 30) and densities.
3. **Part 3 — Saving**: Generates a CSV file containing all comparison metrics, saved in `results/experiments.csv`.
4. **Part 4 — Final Report**: Displays a summary table directly in the console detailing execution times, the number of explored nodes (for B&B), and the validity of the obtained results.

## 📊 Results and Compared Metrics

In this comparison tool, you will find the following key analysis points:
- ✅ **Value Correctness**: The algorithm verifies that the chromatic number $\chi(G)$ value is correct and identical between the ILP and the B&B (and compared to the optimal DIMACS answer if known).
- ⏱️ **Execution Time**: Expressed in seconds to study scalability.
- 🌳 **Explored Nodes**: A specific metric for B&B to assess the algorithm's ability to prune the search tree compared to a default resolution.
