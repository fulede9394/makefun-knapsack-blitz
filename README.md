# 0/1 Knapsack Blitz — exact solver

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/fulede9394/makefun-knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/fulede9394/makefun-knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

A fast exact 0/1 knapsack solver in pure Python 3.13 (standard library
only, no network). It reads the batch mounted in `/input/<id>.in` and
writes one answer per case to `/output/<id>.out`: the maximum total
value whose total weight fits the capacity, exactly optimal.

## Algorithm

Every case meets at least one of four bounds (small `n·W`, small
`n·total-value`, `n ≤ 30`, or everything fits), so the solver prices
three exact methods per case and runs the cheapest:

- **All fit** — if the usable items' total weight fits, the answer is
  their total value.
- **Capacity DP** — `dp[c]` = best value at exact weight `c`, walked
  downwards item by item (items sorted by rising weight, walk capped
  by the weight seen so far).
- **Value DP** — `dp[x]` = least weight achieving value `x`, mirrored
  descending walk (items sorted by rising value); the answer is the
  largest value whose weight fits.
- **Meet in the middle** — enumerate both halves' subsets, pruning
  dominated pairs whenever a list grows past a few thousand, then
  join each left subset against the right frontier by binary search.

Before pricing, items heavier than the capacity or worth nothing are
dropped. Two trims keep huge-`n` cases small without changing the
optimum: for the capacity DP, at most `cap // w` items of weight `w`
can fit, so only that many highest values per weight survive; for the
value DP, within one value only the lightest items whose combined
weight still fits can ever be taken together.

Input is parsed in bulk (`map(int, data.split())`); output is the
answers joined by newlines. The program is deterministic: same input,
same answers, every run.

## Files

- `main.py` — the solver (entrypoint).
- `LICENSE` — MIT.
- `.makefun/owner.json` — the owner's Solana wallet.
