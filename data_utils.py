"""data_utils.py - loading parcels, computing parcel value, and random dataset generators."""
import csv
import random


def parcel_value(priority, deadline_h):
    """Business value of delivering a parcel on this trip.
    Higher priority and tighter deadline => higher value.   value = 10*priority + (24 - deadline)"""
    return 10 * priority + max(0, 24 - deadline_h)


def load_parcels(path):
    parcels = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            p = {
                "id": r["parcel_id"], "customer": r["customer"], "destination": r["destination"],
                "weight": int(r["weight_kg"]), "priority": int(r["priority"]),
                "deadline": int(r["deadline_hours"]),
            }
            p["value"] = parcel_value(p["priority"], p["deadline"])
            parcels.append(p)
    return parcels


def random_parcels(n, destinations, seed=1):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        pr, dl = rnd.randint(1, 5), rnd.randint(1, 24)
        out.append({"id": f"P{i+1:04d}", "customer": f"C{i+1}", "destination": rnd.choice(destinations),
                    "weight": rnd.randint(1, 20), "priority": pr, "deadline": dl,
                    "value": parcel_value(pr, dl)})
    return out


def random_graph(n_nodes, extra_edges_factor=3, seed=1):
    """Connected random weighted graph: random spanning tree + extra edges. Node 0 = 'Depot'."""
    rnd = random.Random(seed)
    names = ["Depot"] + [f"N{i}" for i in range(1, n_nodes)]
    g = {n: [] for n in names}
    seen = set()

    def add(a, b):
        if a == b or (a, b) in seen:
            return
        w = round(rnd.uniform(0.5, 10), 1)
        g[a].append((b, w)); g[b].append((a, w)); seen.add((a, b)); seen.add((b, a))

    for i in range(1, n_nodes):
        add(names[i], names[rnd.randrange(i)])
    for _ in range(extra_edges_factor * n_nodes):
        add(rnd.choice(names), rnd.choice(names))
    return g
