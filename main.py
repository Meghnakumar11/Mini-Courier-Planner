"""
main.py - Mini-Courier Planner (integrated Capstone application)
Run:  python main.py                       (uses data/parcels.csv, data/roads.csv)
      python main.py --capacity 40 --depot Depot
Pipeline: load data -> Merge Sort (priority) -> 0/1 Knapsack DP (box filling)
          -> Dijkstra (shortest paths) -> Nearest-Neighbour TSP (route)
"""
import argparse
import time
from sorting import merge_sort
from knapsack import knapsack_dp, print_dp_table
from graph import load_graph, print_adjacency
from tsp import build_distance_matrix, nearest_neighbor_tsp, expand_route
from data_utils import load_parcels

SPEED_KMPH, STOP_MIN = 30, 5      # assumptions used for ETA estimation


def banner(t):
    print("\n" + "=" * 78 + f"\n{t}\n" + "=" * 78)


def show_parcels(parcels, title):
    print(title)
    print(f"{'ID':<5}{'Customer':<14}{'Destination':<20}{'Kg':>3}{'Pri':>4}{'DL(h)':>6}{'Value':>6}")
    for p in parcels:
        print(f"{p['id']:<5}{p['customer']:<14}{p['destination']:<20}{p['weight']:>3}{p['priority']:>4}"
              f"{p['deadline']:>6}{p['value']:>6}")


def main():
    ap = argparse.ArgumentParser(description="Mini-Courier Planner")
    ap.add_argument("--parcels", default="data/parcels.csv")
    ap.add_argument("--roads", default="data/roads.csv")
    ap.add_argument("--capacity", type=int, default=30, help="van capacity in kg")
    ap.add_argument("--depot", default="Depot")
    a = ap.parse_args()
    timings = {}

    banner("PHASE 1 - INPUT DATA")
    parcels = load_parcels(a.parcels)
    graph = load_graph(a.roads)
    show_parcels(parcels, f"{len(parcels)} parcels loaded (value = 10*priority + (24 - deadline))")
    print(f"\nVan capacity: {a.capacity} kg | Depot: {a.depot}")
    print(f"Graph: {len(graph)} locations, {sum(len(v) for v in graph.values())//2} roads\n")
    print_adjacency(graph)

    banner("PHASE 2A - PRIORITISATION (Merge Sort: earliest deadline, then highest priority)")
    t = time.perf_counter(); ordered = merge_sort(parcels); timings["Merge Sort"] = time.perf_counter() - t
    show_parcels(ordered, "Parcels in delivery-priority order:")

    banner("PHASE 2B - BOX FILLING (0/1 Knapsack, Dynamic Programming)")
    t = time.perf_counter()
    best_value, chosen, dp = knapsack_dp(ordered, a.capacity)
    timings["Knapsack DP"] = time.perf_counter() - t
    print_dp_table(ordered, dp, a.capacity)
    tot_w = sum(p["weight"] for p in chosen)
    print(f"\nOptimal total value = {best_value} | load = {tot_w}/{a.capacity} kg | parcels = {len(chosen)}")
    show_parcels(chosen, "\nSELECTED parcels for this trip:")
    left = [p for p in ordered if p not in chosen]
    print("\nLeft for next trip:", ", ".join(p["id"] for p in left) or "none")

    banner("PHASE 3 - ROUTE MAKER (Dijkstra + Nearest-Neighbour TSP)")
    stops = [a.depot] + sorted({p["destination"] for p in chosen})
    t = time.perf_counter(); matrix, prevs = build_distance_matrix(graph, stops)
    timings["Dijkstra (all stops)"] = time.perf_counter() - t
    print("Shortest road distance matrix between stops (km):")
    print(f"{'':<20}" + "".join(f"{s[:9]:>10}" for s in stops))
    for s in stops:
        print(f"{s:<20}" + "".join(f"{matrix[s][x]:>10.1f}" for x in stops))
    t = time.perf_counter(); route, length = nearest_neighbor_tsp(matrix, a.depot)
    timings["Nearest-Neighbour TSP"] = time.perf_counter() - t
    print("\nDelivery stop sequence :", " -> ".join(route))
    print(f"Total route length     : {length:.1f} km")
    print("Full road path         :", " -> ".join(expand_route(route, prevs)))
    print("\nLeg-by-leg breakdown (ETA assumes %d km/h, %d min per stop):" % (SPEED_KMPH, STOP_MIN))
    clock = 0.0
    for x, y in zip(route, route[1:]):
        d = matrix[x][y]; clock += d / SPEED_KMPH * 60
        print(f"  {x:<18}-> {y:<18}{d:>5.1f} km   ETA {clock/60:4.1f} h")
        clock += STOP_MIN if y != a.depot else 0
    print("\nDeadline check:")
    eta, clock = {}, 0.0
    for x, y in zip(route, route[1:]):
        clock += matrix[x][y] / SPEED_KMPH * 60
        eta.setdefault(y, clock / 60); clock += STOP_MIN
    for p in chosen:
        ok = eta[p["destination"]] <= p["deadline"]
        print(f"  {p['id']} -> {p['destination']:<18} ETA {eta[p['destination']]:4.2f} h  deadline {p['deadline']:>2} h  "
              f"{'OK' if ok else 'LATE'}")

    banner("RUNTIME OF MAJOR STEPS (this dataset)")
    for k, v in timings.items():
        print(f"  {k:<24}{v*1000:>10.4f} ms")


if __name__ == "__main__":
    main()
