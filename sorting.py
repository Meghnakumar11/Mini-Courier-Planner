"""
sorting.py  -  Phase 2 (part A): Package prioritisation
-------------------------------------------------------
Merge Sort is used as the "best" sorting algorithm for the courier problem because
  * it is O(n log n) in the best, average AND worst case (Quick Sort degrades to O(n^2)),
  * it is STABLE, so parcels with equal keys keep their original order,
  * parcels are records (objects), so the extra O(n) memory is acceptable.

Sort key: earliest deadline first; ties -> higher priority first; ties -> lighter first.
Insertion Sort and Quick Sort are also provided ONLY for the Phase 4 benchmark.
"""


def sort_key(p):
    """Tuple key. Smaller tuple = delivered earlier."""
    return (p["deadline"], -p["priority"], p["weight"])


def merge_sort(items, key=sort_key):
    """Stable top-down merge sort. Returns a NEW sorted list. O(n log n) time, O(n) space."""
    if len(items) <= 1:
        return items[:]
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    return _merge(left, right, key)


def _merge(left, right, key):
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        # '<=' keeps the sort stable (left element wins on ties)
        if key(left[i]) <= key(right[j]):
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out


def insertion_sort(items, key=sort_key):
    """O(n^2) baseline used only for benchmarking."""
    a = items[:]
    for i in range(1, len(a)):
        cur, k = a[i], key(a[i])
        j = i - 1
        while j >= 0 and key(a[j]) > k:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = cur
    return a


def quick_sort(items, key=sort_key):
    """Randomised-pivot quick sort (3-way) used only for benchmarking."""
    import random
    if len(items) <= 1:
        return items[:]
    pivot = key(random.choice(items))
    less = [x for x in items if key(x) < pivot]
    equal = [x for x in items if key(x) == pivot]
    more = [x for x in items if key(x) > pivot]
    return quick_sort(less, key) + equal + quick_sort(more, key)
