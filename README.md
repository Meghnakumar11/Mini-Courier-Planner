# Mini-Courier Planner  (DAA Capstone - ETCCDA302)
https://mini-courier-planner.onrender.com/

K.R. Mangalam University | B.Tech CSE | Design & Analysis of Algorithms

An integrated Python prototype that, given parcels and a road network, produces
**(1)** a priority-ordered parcel list, **(2)** an optimal packing plan for one trip,
**(3)** shortest paths between stops and **(4)** a final delivery route, then benchmarks every step.

| Phase | Task | Algorithm | File |
|---|---|---|---|
| 1 | Problem design, data format | - | `docs/Capstone_Report.docx`, `data/` |
| 2A | Prioritise parcels | **Merge Sort** (stable, O(n log n)) | `sorting.py` |
| 2B | Box filling for one trip | **0/1 Knapsack - Dynamic Programming**, O(nW) | `knapsack.py` |
| 3A | Shortest paths | **Dijkstra** (min-heap), O((V+E) log V) | `graph.py` |
| 3B | Overall route | **Nearest-Neighbour TSP approximation**, O(k^2) | `tsp.py` |
| 4 | Testing & runtime charts | tests, benchmarks, 2-opt, brute force | `tests.py`, `benchmark.py` |
| 5 | Report & demo | screenshots, report | `outputs/`, `docs/` |

## Requirements
Python 3.8+ . Only `main.py`, `tests.py` need the standard library.
`benchmark.py` / `make_screenshots.py` additionally need: `pip install matplotlib numpy pillow`

## Execution steps
```bash
python main.py                  # full pipeline on data/parcels.csv + data/roads.csv
python main.py --capacity 40    # try another van capacity (kg)
python tests.py                 # 14 correctness tests (expect 14/14 PASS)
python benchmark.py             # runtime tests, writes outputs/charts/*.png + benchmark_results.csv
python make_screenshots.py      # regenerates screenshots in outputs/screenshots/
```
Use your own data: `python main.py --parcels my_parcels.csv --roads my_roads.csv --depot Depot`

## Data formats
`parcels.csv`: `parcel_id,customer,destination,weight_kg,priority(1-5),deadline_hours`
`roads.csv`  : `from_node,to_node,distance_km`  (undirected; every destination must appear in this graph)

Parcel value used by the knapsack: `value = 10*priority + (24 - deadline_hours)`.

## Sample result (30 kg van)
* Selected parcels: P05, P01, P14, P08, P03, P13, P12 (29 kg, total value 437 - proven optimal by DP)
* Route: Depot -> CyberHub -> DLFPhase3 -> UdyogVihar -> Sector56 -> MGRoad -> Depot = **28.8 km**
* All 7 deadlines met. (Brute-force optimum for the same stops is 26.8 km; 2-opt improves the route.)

## Folder structure
```
courier_planner/
  main.py  sorting.py  knapsack.py  graph.py  tsp.py  data_utils.py
  tests.py  benchmark.py  make_screenshots.py
  data/        parcels.csv  roads.csv
  outputs/     run_output.txt  test_output.txt  benchmark_results.csv
               charts/ (runtime charts, route map)   screenshots/
  docs/        Capstone_Report.docx
```
