"""
graph.py  -  Phase 3 (part A): Customer graph + Dijkstra
--------------------------------------------------------
The road network is an UNDIRECTED, WEIGHTED graph stored as an adjacency list:
    graph = { "Depot": [("CyberHub", 4.2), ("Sector29", 3.1)], ... }
Weights are road distances in km (all non-negative -> Dijkstra is valid).

Dijkstra with a binary min-heap : O((V + E) log V) time, O(V) space.
"""
import csv
import heapq

INF = float("inf")


def load_graph(roads_csv):
    """Read roads.csv (from_node,to_node,distance_km) into an adjacency list."""
    graph = {}
    with open(roads_csv, newline="") as f:
        for row in csv.DictReader(f):
            u, v, w = row["from_node"], row["to_node"], float(row["distance_km"])
            graph.setdefault(u, []).append((v, w))
            graph.setdefault(v, []).append((u, w))      # undirected road
    return graph


def dijkstra(graph, source):
    """Single-source shortest paths. Returns (dist, prev)."""
    dist = {node: INF for node in graph}
    prev = {node: None for node in graph}
    dist[source] = 0.0
    heap = [(0.0, source)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:                 # stale heap entry -> skip
            continue
        for v, w in graph[u]:
            nd = d + w
            if nd < dist[v]:            # relaxation
                dist[v] = nd
                prev[v] = u
                heapq.heappush(heap, (nd, v))
    return dist, prev


def get_path(prev, source, target):
    """Rebuild the node sequence source -> target from the predecessor map."""
    path, node = [], target
    while node is not None:
        path.append(node)
        node = prev[node]
    path.reverse()
    return path if path and path[0] == source else []


def print_adjacency(graph):
    print("Adjacency list (node -> [(neighbour, km), ...])")
    for node in sorted(graph):
        edges = ", ".join(f"{v}:{w:g}" for v, w in sorted(graph[node]))
        print(f"  {node:<12} -> {edges}")
