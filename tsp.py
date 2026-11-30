"""
tsp.py  -  Phase 3 (part B): Delivery route using Nearest-Neighbour TSP approximation
-------------------------------------------------------------------------------------
Because the road graph is not complete, we first run Dijkstra from every stop to build
a complete "shortest-distance matrix" between stops (metric closure).  Nearest Neighbour
then works on that matrix:
    start at Depot -> repeatedly drive to the closest unvisited stop -> return to Depot.
Time O(k^2) for k stops (plus k Dijkstra runs).  Not optimal, but fast; for metric
instances it is within O(log k) of the optimum.

two_opt() and brute_force_tsp() are provided in Phase 4 to measure route quality.
"""
from itertools import permutations
from graph import dijkstra, get_path


def build_distance_matrix(graph, stops):
    """Run Dijkstra from each stop. Returns (matrix, prevs)."""
    matrix, prevs = {}, {}
    for s in stops:
        dist, prev = dijkstra(graph, s)
        matrix[s] = {t: dist[t] for t in stops}
        prevs[s] = prev
    return matrix, prevs


def nearest_neighbor_tsp(matrix, depot):
    stops = [s for s in matrix if s != depot]
    route, current, total = [depot], depot, 0.0
    unvisited = set(stops)
    while unvisited:
        nxt = min(unvisited, key=lambda s: (matrix[current][s], s))   # tie-break by name
        total += matrix[current][nxt]
        route.append(nxt)
        unvisited.remove(nxt)
        current = nxt
    total += matrix[current][depot]
    route.append(depot)
    return route, total


def route_length(matrix, route):
    return sum(matrix[route[i]][route[i + 1]] for i in range(len(route) - 1))


def expand_route(route, prevs):
    """Replace each leg of the stop-to-stop route by its actual road path."""
    full = [route[0]]
    for a, b in zip(route, route[1:]):
        leg = get_path(prevs[a], a, b)
        full.extend(leg[1:])
    return full


def two_opt(matrix, route):
    """Local-search improvement of an NN route (optimisation suggestion, Phase 4)."""
    best = route[:]
    improved = True
    while improved:
        improved = False
        for i in range(1, len(best) - 2):
            for j in range(i + 1, len(best) - 1):
                new = best[:i] + best[i:j + 1][::-1] + best[j + 1:]
                if route_length(matrix, new) < route_length(matrix, best) - 1e-9:
                    best, improved = new, True
    return best, route_length(matrix, best)


def brute_force_tsp(matrix, depot):
    """Exact optimum, O(k!) - only for k <= 9, used to judge the NN approximation."""
    stops = [s for s in matrix if s != depot]
    best_len, best_route = float("inf"), None
    for perm in permutations(stops):
        r = [depot, *perm, depot]
        L = route_length(matrix, r)
        if L < best_len:
            best_len, best_route = L, r
    return best_route, best_len
