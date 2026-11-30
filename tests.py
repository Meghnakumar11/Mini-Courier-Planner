"""tests.py - Phase 4 correctness evidence. Run: python tests.py"""
import random
from itertools import combinations
from sorting import merge_sort, insertion_sort, quick_sort, sort_key
from knapsack import knapsack_dp, knapsack_value_only, knapsack_greedy
from graph import load_graph, dijkstra, get_path
from tsp import build_distance_matrix, nearest_neighbor_tsp, brute_force_tsp, two_opt, route_length
from data_utils import load_parcels, random_parcels, random_graph

results = []
def check(name, cond):
    results.append(cond); print(f"[{'PASS' if cond else 'FAIL'}] {name}")

# ---- sorting ----
P = load_parcels("data/parcels.csv")
check("merge_sort == Python sorted()", merge_sort(P) == sorted(P, key=sort_key))
check("insertion_sort == merge_sort", insertion_sort(P) == merge_sort(P))
check("quick_sort keys == merge_sort keys", [sort_key(x) for x in quick_sort(P)] == [sort_key(x) for x in merge_sort(P)])
check("merge_sort empty / single list", merge_sort([]) == [] and merge_sort(P[:1]) == P[:1])
big = random_parcels(500, ["A", "B", "C"], seed=7)
check("merge_sort on 500 random parcels is sorted", [sort_key(x) for x in merge_sort(big)] == sorted(sort_key(x) for x in big))

# ---- knapsack: compare DP with brute force on small random sets ----
ok = True
for seed in range(30):
    ps = random_parcels(10, ["A"], seed=seed)
    cap = 25
    best = max((sum(p["value"] for p in c) for r in range(len(ps) + 1) for c in combinations(ps, r)
                if sum(p["weight"] for p in c) <= cap), default=0)
    v, chosen, _ = knapsack_dp(ps, cap)
    ok &= (v == best == knapsack_value_only(ps, cap) == sum(p["value"] for p in chosen)
           and sum(p["weight"] for p in chosen) <= cap)
check("knapsack DP == brute force on 30 random instances", ok)
v, _, _ = knapsack_dp(merge_sort(P), 30)
check("knapsack on sample data = 437 and >= greedy", v == 437 and v >= knapsack_greedy(P, 30))
check("knapsack capacity 0 -> value 0", knapsack_dp(P, 0)[0] == 0)

# ---- dijkstra ----
G = load_graph("data/roads.csv")
dist, prev = dijkstra(G, "Depot")
check("Dijkstra Depot->DLFPhase3 = 6.4", abs(dist["DLFPhase3"] - 6.4) < 1e-9)
check("Dijkstra Depot->Manesar = 19.7 via CyberHub-UdyogVihar", abs(dist["Manesar"] - 19.7) < 1e-9
      and get_path(prev, "Depot", "Manesar") == ["Depot", "CyberHub", "UdyogVihar", "Manesar"])
# Bellman-Ford cross-check on a random graph
def bellman_ford(g, s):
    d = {n: float("inf") for n in g}; d[s] = 0
    for _ in range(len(g) - 1):
        for u in g:
            for v, w in g[u]:
                if d[u] + w < d[v]: d[v] = d[u] + w
    return d
rg = random_graph(60, seed=3)
dd, _ = dijkstra(rg, "Depot"); bf = bellman_ford(rg, "Depot")
check("Dijkstra == Bellman-Ford on random 60-node graph", all(abs(dd[n] - bf[n]) < 1e-9 for n in rg))

# ---- TSP ----
stops = ["Depot", "CyberHub", "DLFPhase3", "MGRoad", "Sector56", "UdyogVihar"]
M, _ = build_distance_matrix(G, stops)
nn, L = nearest_neighbor_tsp(M, "Depot")
opt, Lopt = brute_force_tsp(M, "Depot")
check("NN route starts/ends at Depot and visits every stop once",
      nn[0] == nn[-1] == "Depot" and sorted(nn[1:-1]) == sorted(stops[1:]))
check(f"NN length {L:.1f} >= optimum {Lopt:.1f}", L >= Lopt - 1e-9)
check("2-opt never worse than NN", two_opt(M, nn)[1] <= L + 1e-9)
print(f"\n{sum(results)}/{len(results)} tests passed")
raise SystemExit(0 if all(results) else 1)
