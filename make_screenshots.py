"""make_screenshots.py - renders program output as terminal-style PNG screenshots + a route map."""
import re, subprocess
from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

def render(text, path, title, size=15):
    font = ImageFont.truetype(FONT, size); bold = ImageFont.truetype(FONT.replace("Mono.ttf", "Mono-Bold.ttf"), size)
    lines = text.rstrip("\n").split("\n"); lh = size + 5
    w = max(int(max(len(l) for l in lines) * size * 0.602) + 40, 700); h = lh * len(lines) + 70
    img = Image.new("RGB", (w, h), (30, 30, 36)); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 30], fill=(60, 60, 70))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]): d.ellipse([12 + i * 22, 9, 24 + i * 22, 21], fill=c)
    d.text((95, 7), title, fill=(220, 220, 220), font=ImageFont.truetype(FONT, 13))
    y = 45
    for l in lines:
        col = (120, 220, 255) if l.startswith(("PHASE", "RUNTIME", "---")) else (120, 255, 140) if "PASS" in l or "OK" in l[-4:] or l.startswith(("Optimal", "Delivery stop", "Total route")) \
              else (255, 120, 120) if "FAIL" in l or l.endswith("LATE") else (230, 230, 230)
        d.text((20, y), l, fill=col, font=bold if l.startswith("PHASE") else font); y += lh
    img.save(path)

run = open("outputs/run_output.txt").read()
parts = re.split(r"\n={78}\n(?=PHASE|RUNTIME)", run)
secs = {}
for p in re.split(r"(?m)^={78}\n(PHASE[^\n]*|RUNTIME[^\n]*)\n={78}\n", run)[1:]:
    pass
chunks = re.split(r"(?m)^={78}$", run)             # ['', '\n title \n', body, '\n title\n', body ...]
secs = [(chunks[i].strip(), chunks[i + 1]) for i in range(1, len(chunks) - 1, 2)]
names = ["01_phase1_input_data", "02_phase2a_merge_sort", "03_phase2b_knapsack_dp", "04_phase3_route", "05_runtime_of_steps"]
for (title, body), nm in zip(secs, names):
    render(f"{'=' * 78}\n{title}\n{'=' * 78}{body}", f"outputs/screenshots/{nm}.png", f"python main.py  -  {title[:50]}", 14 if nm.startswith("03") else 15)

render(open("outputs/test_output.txt").read(), "outputs/screenshots/06_tests_passed.png", "python tests.py")
bench = open("outputs/benchmark_output.txt").read()
render("\n".join(bench.split("\n")[:44]), "outputs/screenshots/07_benchmark_part1.png", "python benchmark.py  (1/2)", 14)
render("\n".join(bench.split("\n")[44:]), "outputs/screenshots/08_benchmark_part2.png", "python benchmark.py  (2/2)", 14)

# ---- route map ----
from graph import load_graph
from tsp import build_distance_matrix, nearest_neighbor_tsp, expand_route
from main import *   # noqa (not executed: guarded by __main__)
G = load_graph("data/roads.csv")
pos = {"Depot": (0, 0), "Sector29": (-1.5, 1.5), "CyberHub": (0.5, 3), "GolfCourseRd": (-0.5, -2.5), "MGRoad": (-2.5, -1),
       "UdyogVihar": (2.5, 4.5), "DLFPhase3": (1.8, 2.2), "SohnaRoad": (-1.5, -4.5), "Sector56": (-3.5, -3),
       "BadshahpurVillage": (-3.8, -5.5), "PalamVihar": (-3.5, 4), "Manesar": (-1, 7)}
stops = ["Depot", "CyberHub", "DLFPhase3", "MGRoad", "Sector56", "UdyogVihar"]
M, prevs = build_distance_matrix(G, stops); route, L = nearest_neighbor_tsp(M, "Depot"); full = expand_route(route, prevs)
fig, ax = plt.subplots(figsize=(9, 7))
for u in G:
    for v, w in G[u]:
        if u < v:
            ax.plot(*zip(pos[u], pos[v]), color="#bbb", lw=1, zorder=1)
            ax.text((pos[u][0] + pos[v][0]) / 2, (pos[u][1] + pos[v][1]) / 2, f"{w:g}", fontsize=7, color="#666", ha="center")
for i, (a, b) in enumerate(zip(full, full[1:])):
    ax.annotate("", xy=pos[b], xytext=pos[a], arrowprops=dict(arrowstyle="-|>", color="crimson", lw=2, shrinkA=10, shrinkB=10,
                                                            connectionstyle="arc3,rad=0.12"), zorder=3)
for n, (x, y) in pos.items():
    c = "gold" if n == "Depot" else "#4c9be8" if n in stops else "#ddd"
    ax.scatter(x, y, s=700, color=c, edgecolor="k", zorder=4); ax.text(x, y - 0.55, n, ha="center", fontsize=8, zorder=5)
ax.set_title(f"Delivery route (Nearest-Neighbour TSP) - total {L:.1f} km\n{' -> '.join(route)}", fontsize=10)
ax.axis("off"); fig.tight_layout(); fig.savefig("outputs/charts/6_route_map.png", dpi=150)
print("done")
