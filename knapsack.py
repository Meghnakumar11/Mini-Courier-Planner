"""
knapsack.py  -  Phase 2 (part B): Box filling with Dynamic Programming
----------------------------------------------------------------------
0/1 Knapsack: choose the set of parcels for ONE delivery trip so that the total
weight <= van capacity and the total VALUE is maximum.

value(parcel) = priority * urgency_bonus   (computed in main / data module)

DP definition
    dp[i][w] = best value using the first i parcels with capacity w
    dp[i][w] = dp[i-1][w]                                   if weight_i > w
             = max(dp[i-1][w], dp[i-1][w-weight_i] + value_i) otherwise
Time O(n*W), Space O(n*W) (full table kept so we can back-track the chosen parcels
and show the DP table as evidence).
"""


def knapsack_dp(parcels, capacity):
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        wt, val = parcels[i - 1]["weight"], parcels[i - 1]["value"]
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]
            if wt <= w and dp[i - 1][w - wt] + val > dp[i][w]:
                dp[i][w] = dp[i - 1][w - wt] + val

    # back-track to find WHICH parcels were chosen
    chosen, w = [], capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            chosen.append(parcels[i - 1])
            w -= parcels[i - 1]["weight"]
    chosen.reverse()
    return dp[n][capacity], chosen, dp


def knapsack_value_only(parcels, capacity):
    """Space-optimised O(W) version (used for the large benchmark runs)."""
    best = [0] * (capacity + 1)
    for p in parcels:
        wt, val = p["weight"], p["value"]
        for w in range(capacity, wt - 1, -1):
            best[w] = max(best[w], best[w - wt] + val)
    return best[capacity]


def knapsack_greedy(parcels, capacity):
    """Greedy by value/weight ratio - NOT always optimal; used for comparison only."""
    total_v = total_w = 0
    for p in sorted(parcels, key=lambda x: x["value"] / x["weight"], reverse=True):
        if total_w + p["weight"] <= capacity:
            total_w += p["weight"]; total_v += p["value"]
    return total_v


def print_dp_table(parcels, dp, capacity, max_cols=None):
    """Pretty-prints the DP table (evidence for the report)."""
    cols = range(0, capacity + 1) if max_cols is None else range(0, min(capacity, max_cols) + 1)
    print("DP table  (rows = parcels considered, columns = capacity in kg)")
    print(f"{'':>8}" + "".join(f"{c:>4}" for c in cols))
    for i, row in enumerate(dp):
        label = "none" if i == 0 else parcels[i - 1]["id"]
        print(f"{label:>8}" + "".join(f"{row[c]:>4}" for c in cols))
