"""
benchmark.py - Phase 4: runtime testing on small and large datasets + charts.
Run: python benchmark.py      (takes ~1 minute)   Output: outputs/charts/*.png, outputs/benchmark_results.csv
"""
import csv, time, random
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sorting import merge_sort, insertion_sort, quick_sort
from knapsack import knapsack_dp, knapsack_value_only, knapsack_greedy
from graph import dijkstra
from tsp import build_distance_matrix, nearest_neighbor_tsp, two_opt, brute_force_tsp
from data_utils import random_parcels, random_graph


def timeit(fn, *args, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        t = time.perf_counter(); fn(*args); best = min(best, time.perf_counter() - t)
    return best * 1000      # ms


rows = []
def log(step, size, ms, extra=""):
    rows.append((step, size, round(ms, 4), extra)); print(f"{step:<26} n={size:<6} {ms:>11.3f} ms {extra}")

# ---------- 1. Sorting ----------
print("\n--- Sorting ---")
sort_sizes = [100, 500, 1000, 2000, 4000]
S = {"Merge Sort": [], "Quick Sort": [], "Insertion Sort": []}
for n in sort_sizes:
    ps = random_parcels(n, ["A"], seed=n)
    for name, fn in [("Merge Sort", merge_sort), ("Quick Sort", quick_sort), ("Insertion Sort", insertion_sort)]:
        ms = timeit(fn, ps, repeat=2); S[name].append(ms); log(name, n, ms)

# ---------- 2. Knapsack ----------
print("\n--- Knapsack DP (capacity = 5 * n/10 ... fixed W=100 and varying n) ---")
kn_sizes = [20, 50, 100, 200, 400, 800]
K_full, K_opt, K_greedy, gap = [], [], [], []
for n in kn_sizes:
    ps = random_parcels(n, ["A"], seed=n); W = 100
    a = timeit(knapsack_dp, ps, W, repeat=2); b = timeit(knapsack_value_only, ps, W, repeat=2)
    c = timeit(knapsack_greedy, ps, W, repeat=2)
    best = knapsack_value_only(ps, W); gv = knapsack_greedy(ps, W)
    K_full.append(a); K_opt.append(b); K_greedy.append(c); gap.append(100 * (best - gv) / best)
    log("Knapsack DP (full table)", n, a); log("Knapsack DP (1-D array)", n, b); log("Greedy (not optimal)", n, c, f"value gap vs DP {gap[-1]:.2f}%")

# ---------- 3. Dijkstra ----------
print("\n--- Dijkstra ---")
g_sizes = [50, 100, 200, 400, 800, 1600]
D = []
for n in g_sizes:
    g = random_graph(n, seed=n); ms = timeit(dijkstra, g, "Depot"); D.append(ms)
    log("Dijkstra (1 source)", n, ms, f"edges={sum(len(v) for v in g.values())//2}")

# ---------- 4. TSP ----------
print("\n--- Nearest-Neighbour TSP (incl. Dijkstra matrix) ---")
t_sizes = [5, 10, 20, 40, 80, 160]
T_nn, T_mat, T_2opt = [], [], []
for k in t_sizes:
    g = random_graph(max(200, k * 3), seed=k)
    stops = ["Depot"] + [f"N{i}" for i in range(1, k)]
    t0 = time.perf_counter(); M, _ = build_distance_matrix(g, stops); mat_ms = (time.perf_counter() - t0) * 1000
    nn_ms = timeit(nearest_neighbor_tsp, M, "Depot")
    r, L = nearest_neighbor_tsp(M, "Depot")
    o_ms = timeit(two_opt, M, r, repeat=1) if k <= 80 else float("nan")
    T_mat.append(mat_ms); T_nn.append(nn_ms); T_2opt.append(o_ms)
    log("Distance matrix (Dijkstra)", k, mat_ms); log("Nearest-Neighbour TSP", k, nn_ms, f"length={L:.1f}")
    if k <= 80: log("2-opt improvement", k, o_ms, f"length={two_opt(M, r)[1]:.1f}")

# NN quality vs optimum (small k)
print("\n--- NN quality vs brute-force optimum ---")
ratios = []
for seed in range(15):
    g = random_graph(30, seed=100 + seed); stops = ["Depot"] + [f"N{i}" for i in range(1, 8)]
    M, _ = build_distance_matrix(g, stops)
    _, L = nearest_neighbor_tsp(M, "Depot"); _, Lo = brute_force_tsp(M, "Depot"); _, L2 = two_opt(M, nearest_neighbor_tsp(M, "Depot")[0])
    ratios.append((L / Lo, L2 / Lo))
avg_nn = sum(r[0] for r in ratios) / len(ratios); avg_2 = sum(r[1] for r in ratios) / len(ratios)
print(f"Average NN / optimal = {avg_nn:.3f} ; 2-opt / optimal = {avg_2:.3f} (8 stops, 15 random graphs)")
rows.append(("NN/optimal ratio (avg of 15)", 8, round(avg_nn, 4), "")); rows.append(("2opt/optimal ratio (avg of 15)", 8, round(avg_2, 4), ""))

# ---------- 5. Full pipeline ----------
print("\n--- Full pipeline ---")
pipe_sizes = [10, 100, 500, 1000, 2000]
P_sort, P_knap, P_dij, P_tsp = [], [], [], []
for n in pipe_sizes:
    g = random_graph(max(60, n // 5), seed=n); dests = [x for x in g if x != "Depot"]
    ps = random_parcels(n, dests, seed=n); W = 100 + n // 5
    t = time.perf_counter(); o = merge_sort(ps); a = (time.perf_counter() - t) * 1000
    t = time.perf_counter(); _, ch, _ = knapsack_dp(o, W); b = (time.perf_counter() - t) * 1000
    stops = ["Depot"] + sorted({p["destination"] for p in ch})
    t = time.perf_counter(); M, _ = build_distance_matrix(g, stops); c = (time.perf_counter() - t) * 1000
    t = time.perf_counter(); nearest_neighbor_tsp(M, "Depot"); d = (time.perf_counter() - t) * 1000
    P_sort.append(a); P_knap.append(b); P_dij.append(c); P_tsp.append(d)
    log("Pipeline: sort", n, a); log("Pipeline: knapsack", n, b); log("Pipeline: dijkstra", n, c, f"stops={len(stops)}"); log("Pipeline: TSP", n, d)

with open("outputs/benchmark_results.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["step", "input_size", "time_ms", "note"]); w.writerows(rows)

# ---------- charts ----------
def style(ax, title, xl, yl):
    ax.set_title(title, fontsize=11, fontweight="bold"); ax.set_xlabel(xl); ax.set_ylabel(yl); ax.grid(alpha=.3)

fig, ax = plt.subplots(figsize=(7, 4.5))
for k, v in S.items(): ax.plot(sort_sizes, v, marker="o", label=k)
style(ax, "Sorting runtime vs number of parcels", "Number of parcels (n)", "Time (ms)"); ax.legend()
fig.tight_layout(); fig.savefig("outputs/charts/1_sorting_runtime.png", dpi=150); plt.close(fig)

fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(kn_sizes, K_full, marker="o", label="DP full table (O(nW) space)")
ax.plot(kn_sizes, K_opt, marker="s", label="DP 1-D array (O(W) space)")
ax.plot(kn_sizes, K_greedy, marker="^", label="Greedy (not optimal)")
style(ax, "Knapsack runtime vs number of parcels (W = 100 kg)", "Number of parcels (n)", "Time (ms)"); ax.legend()
fig.tight_layout(); fig.savefig("outputs/charts/2_knapsack_runtime.png", dpi=150); plt.close(fig)

fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(g_sizes, D, marker="o", color="tab:green")
style(ax, "Dijkstra (heap) runtime vs number of locations", "Number of locations (V)", "Time (ms)")
fig.tight_layout(); fig.savefig("outputs/charts/3_dijkstra_runtime.png", dpi=150); plt.close(fig)

fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(t_sizes, T_mat, marker="o", label="Distance matrix (k x Dijkstra)")
ax.plot(t_sizes, T_nn, marker="s", label="Nearest-Neighbour TSP")
ax.plot(t_sizes, T_2opt, marker="^", label="2-opt improvement")
style(ax, "Route-planning runtime vs number of stops", "Number of stops (k)", "Time (ms)"); ax.set_yscale("log"); ax.legend()
fig.tight_layout(); fig.savefig("outputs/charts/4_tsp_runtime.png", dpi=150); plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 4.8))
import numpy as np
x = np.arange(len(pipe_sizes)); bottom = np.zeros(len(pipe_sizes))
for label, vals in [("Merge Sort", P_sort), ("Knapsack DP", P_knap), ("Dijkstra matrix", P_dij), ("NN TSP", P_tsp)]:
    ax.bar(x, vals, bottom=bottom, label=label); bottom += np.array(vals)
ax.set_xticks(x); ax.set_xticklabels(pipe_sizes)
style(ax, "Full pipeline: runtime of major steps (stacked)", "Number of parcels", "Time (ms)"); ax.legend()
fig.tight_layout(); fig.savefig("outputs/charts/5_pipeline_breakdown.png", dpi=150); plt.close(fig)
print("\nCharts saved to outputs/charts/")
