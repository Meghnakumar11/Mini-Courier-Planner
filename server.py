"""
server.py - tiny web server that connects the browser UI (web/index.html) to the planner modules.

Run:   python server.py            (then open http://127.0.0.1:8000)
       python server.py --port 9000

Uses only the standard library plus the project's own modules:
sorting.py, knapsack.py, graph.py, tsp.py, data_utils.py.

POST /api/plan   body: {parcels:[...], roads:[[from,to,km],...], capacity, depot}
                 returns the sorted list, DP table, chosen parcels, distance matrix and routes.
"""
import argparse
import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from sorting import merge_sort
from knapsack import knapsack_dp, knapsack_greedy
from tsp import build_distance_matrix, nearest_neighbor_tsp, two_opt, brute_force_tsp
from graph import get_path
from data_utils import parcel_value

HERE = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.join(HERE, "web", "index.html")
MAX_BRUTE_STOPS = 9


def build_graph(roads):
    graph = {}
    for u, v, w in roads:
        graph.setdefault(u, []).append((v, float(w)))
        graph.setdefault(v, []).append((u, float(w)))
    return graph


def ms(t0):
    return (time.perf_counter() - t0) * 1000


def plan(req):
    capacity = int(req["capacity"])
    depot = req["depot"]
    graph = build_graph(req["roads"])
    parcels = []
    for i, p in enumerate(req["parcels"]):
        q = {"idx": i, "id": p["id"], "customer": p["customer"], "destination": p["destination"],
             "weight": int(p["weight"]), "priority": int(p["priority"]), "deadline": int(p["deadline"])}
        q["value"] = parcel_value(q["priority"], q["deadline"])
        parcels.append(q)

    out = {"errors": []}
    t = time.perf_counter(); ordered = merge_sort(parcels); out["tSort"] = ms(t)
    t = time.perf_counter(); best, chosen, dp = knapsack_dp(ordered, capacity); out["tKnap"] = ms(t)

    # back-track again to report which DP cells took a parcel (for highlighting)
    picks, w = [], capacity
    for i in range(len(ordered), 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            picks.append(f"{i},{w}")
            w -= ordered[i - 1]["weight"]

    out.update(orderedIdx=[p["idx"] for p in ordered], chosenIdx=[p["idx"] for p in chosen],
               dp=dp, picks=picks, best=best, greedy=knapsack_greedy(parcels, capacity))

    if depot not in graph:
        out["errors"].append(f"The depot “{depot}” is not in the road network.")
    for p in chosen:
        if p["destination"] not in graph:
            out["errors"].append(f"{p['id']}: destination “{p['destination']}” is not in the road network.")
    if out["errors"] or not chosen:
        return out

    stops = [depot] + sorted({p["destination"] for p in chosen} - {depot})
    t = time.perf_counter(); matrix, prevs = build_distance_matrix(graph, stops); out["tDij"] = ms(t)
    for a in stops:
        for b in stops:
            if matrix[a][b] == float("inf"):
                out["errors"].append(f"No road connects {a} and {b}.")
    if out["errors"]:
        return out

    nn_route, nn_len = nearest_neighbor_tsp(matrix, depot)
    opt_route, opt_len = two_opt(matrix, nn_route)
    out["nn"] = {"route": nn_route, "length": nn_len}
    out["opt2"] = {"route": opt_route, "length": opt_len}
    out["brute"] = None
    if len(stops) - 1 <= MAX_BRUTE_STOPS:
        b_route, b_len = brute_force_tsp(matrix, depot)
        out["brute"] = {"route": b_route, "length": b_len}
    out["stops"] = stops
    out["matrix"] = matrix
    out["paths"] = {f"{a}|{b}": get_path(prevs[a], a, b) for a in stops for b in stops if a != b}
    return out


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            try:
                with open(INDEX, "rb") as f:
                    self._send(200, f.read(), "text/html; charset=utf-8")
            except FileNotFoundError:
                self._send(404, b"web/index.html not found next to server.py", "text/plain")
        elif path == "/api/health":
            self._send(200, b'{"ok": true}', "application/json")
        else:
            self._send(404, b"Not found", "text/plain")

    def do_POST(self):
        if self.path.split("?")[0] != "/api/plan":
            return self._send(404, b"Not found", "text/plain")
        try:
            length = int(self.headers.get("Content-Length", 0))
            result = plan(json.loads(self.rfile.read(length)))
            self._send(200, json.dumps(result).encode(), "application/json")
        except Exception as e:  # bad input -> readable message for the UI
            self._send(400, json.dumps({"error": str(e)}).encode(), "application/json")

    def log_message(self, fmt, *args):
        pass  # keep the terminal quiet; remove this method to see request logs


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Mini-Courier Planner web server")
    ap.add_argument("--port", type=int, default=8000)
    a = ap.parse_args()
    port = int(os.environ.get("PORT", a.port))
    host = "0.0.0.0" if "PORT" in os.environ else "127.0.0.1"
    srv = ThreadingHTTPServer((host, port), Handler)
    print(f"Courier Planner running at http://{host}:{port}  (Ctrl+C to stop)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
