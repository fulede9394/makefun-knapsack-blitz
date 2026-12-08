"""0/1 Knapsack Blitz -- exact solver, dispatched per case.

The grader mounts one batch file in /input and expects the answers in
/output under the matching stem.  Every case is guaranteed to meet at
least one of four bounds (small n*W, small n*total-value, n <= 30, or
everything fits), so this solver prices the three exact methods --
capacity DP, value DP, meet in the middle -- for each case and runs
whichever looks cheapest.  Items that can never be taken (heavier than
the capacity, or worth nothing) are dropped before pricing, and the
all-items-fit case is answered by a plain sum.
"""

import os
from bisect import bisect_right

# Relative price of one meet-in-the-middle subset against one DP cell,
# measured on CPython: subset expansion builds tuples, a DP cell is one
# comparison in a tight loop.
SUBSET_WEIGHT = 6


def capacity_table(items, cap):
    """Best value for each exact weight up to cap, one item at a time.

    dp[c] is the best value using total weight exactly c, or a very
    negative sentinel when c is unreachable.  Capacities are walked
    downwards so an item is never taken twice, and the walk stops at
    the weight the items seen so far could possibly make, which keeps
    early items cheap -- callers sort items by rising weight so that
    bound grows as slowly as possible.  The answer is the best entry
    anywhere in the table.
    """
    neg = -(1 << 62)
    dp = [0] + [neg] * cap
    reach = 0
    for w, v in items:
        hi = reach + w
        if hi > cap:
            hi = cap
        for c in range(hi, w - 1, -1):
            cand = dp[c - w] + v
            if cand > dp[c]:
                dp[c] = cand
        reach = hi
    return max(dp)


def value_table(items, cap, total_v):
    """Least weight for each total value; answer is the richest fit.

    dp[x] is the least weight achieving value exactly x, capped at
    cap + 1 as an "overweight" sentinel.  Values are walked downwards
    so an item is never taken twice; callers sort items by rising
    value so the reachable-value bound grows as slowly as possible.
    """
    over = cap + 1
    dp = [over] * (total_v + 1)
    dp[0] = 0
    reach = 0
    for w, v in items:
        hi = reach + v
        for x in range(hi, v - 1, -1):
            cand = dp[x - v] + w
            if cand < dp[x]:
                dp[x] = cand
        reach = hi
    for x in range(total_v, -1, -1):
        if dp[x] <= cap:
            return x
    return 0


def _prune(pairs):
    """Keep only pairs no other pair beats on both weight and value.

    Scanning by rising weight, a pair survives only if its value tops
    every lighter pair's.  A dominated pair stays dominated whatever
    items are added to both sides later, so pruning mid-expansion is
    safe and keeps the subset list near the frontier's size.
    """
    pairs.sort()
    kept = []
    top = -1
    for w, v in pairs:
        if v > top:
            if kept and kept[-1][0] == w:
                kept[-1] = (w, v)
            else:
                kept.append((w, v))
            top = v
    return kept


def _subsets(part, cap):
    pairs = [(0, 0)]
    for w, v in part:
        pairs += [(pw + w, pv + v) for pw, pv in pairs if pw + w <= cap]
        if len(pairs) > 8192:
            pairs = _prune(pairs)
    return pairs


def meet_middle(items, cap):
    """Split in half, enumerate both sides, join by binary search."""
    half = len(items) // 2
    right = _prune(_subsets(items[half:], cap))
    weights = [w for w, _ in right]
    best = [v for _, v in right]
    ans = 0
    for w, v in _subsets(items[:half], cap):
        cand = v + best[bisect_right(weights, cap - w) - 1]
        if cand > ans:
            ans = cand
    return ans


def _trim_for_capacity(items, cap):
    """Drop items a capacity DP could never use.

    At most cap // w items of weight w fit, so within each weight only
    that many highest values can matter.  This collapses cases with
    tens of thousands of items and a tiny capacity to a few hundred.
    """
    groups = {}
    for w, v in items:
        groups.setdefault(w, []).append(v)
    kept = []
    for w, vals in groups.items():
        room = cap // w
        if len(vals) > room:
            vals.sort(reverse=True)
            del vals[room:]
        kept.extend((w, v) for v in vals)
    return kept


def _trim_for_value(items, cap):
    """Drop items a value DP could never use.

    Within one value, taking k items is best done with the k lightest,
    and k is feasible only while those k lightest together fit.  Keep
    exactly that prefix of each value group.
    """
    groups = {}
    for w, v in items:
        groups.setdefault(v, []).append(w)
    kept = []
    for v, ws in groups.items():
        ws.sort()
        spent = 0
        for w in ws:
            spent += w
            if spent > cap:
                break
            kept.append((w, v))
    return kept


def solve_case(items, cap):
    """Exact optimum for one case; items are (weight, value) pairs."""
    usable = [(w, v) for w, v in items if w <= cap and v > 0]
    if not usable:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= cap:
        return total_v
    n = len(usable)
    cap_eff = cap if cap < total_w else total_w
    cap_cost = n * cap_eff
    val_cost = n * total_v
    mitm_cost = (1 << ((n + 1) // 2)) * SUBSET_WEIGHT if n <= 30 else None
    if mitm_cost is not None and mitm_cost <= cap_cost and mitm_cost <= val_cost:
        return meet_middle(usable, cap)
    if cap_cost <= val_cost:
        if n > cap_eff:
            usable = _trim_for_capacity(usable, cap_eff)
        usable.sort()
        return capacity_table(usable, cap_eff)
    if n > 2000:
        usable = _trim_for_value(usable, cap)
        total_v = sum(v for _, v in usable)
    usable.sort(key=lambda pair: pair[1])
    return value_table(usable, cap, total_v)


def solve_batch(data):
    """Parse one batch file's bytes and return the answer lines."""
    nums = list(map(int, data.split()))
    if not nums:
        return []
    pos = 1
    answers = []
    for _ in range(nums[0]):
        n, cap = nums[pos], nums[pos + 1]
        pos += 2
        end = pos + 2 * n
        items = list(zip(nums[pos:end:2], nums[pos + 1:end:2]))
        pos = end
        answers.append(solve_case(items, cap))
    return answers


def main():
    names = [name for name in os.listdir("/input") if name.endswith(".in")]
    if not names:
        return
    names.sort()
    src = names[0]
    with open("/input/" + src, "rb") as fh:
        data = fh.read()
    answers = solve_batch(data)
    os.makedirs("/output", exist_ok=True)
    dst = "/output/" + src[:-3] + ".out"
    with open(dst, "w") as fh:
        fh.write("\n".join(map(str, answers)))
        if answers:
            fh.write("\n")


if __name__ == "__main__":
    main()
