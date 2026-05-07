# Circulation Manager — Library Loan System with O(n) → O(1) Optimization

A Python implementation of a library book circulation system, redesigned from a list-based baseline (O(n)) to a hash-map-based optimized version (O(1)) — achieving a **132× runtime speedup** on a 10,000-record benchmark.

> Course project for CSUF *Applied Algorithms* (Fall 2025) — 3-person team

---

## Problem

A library tracks active book loans and needs to support four operations:
- `loan_count(book)` — how many active loans exist for a given book
- `start_loan(loan)` — register a new loan (rejecting duplicates and exceeding limits)
- `return_loan(loan)` — close out an active loan
- `expire_loans(now)` — sweep and remove all loans past their end date

The naive implementation stores loans in a Python `list` and performs linear scans for every query. For a library tracking thousands of concurrent loans, this scales poorly.

## Approach

Replaced the list with **two coordinated dictionaries**:

| Structure | Key | Value | Purpose |
|---|---|---|---|
| `_record` | `hash((book, user))` | `Loan` object | O(1) existence check & retrieval |
| `_loan_num` | `Book` | active loan count (int) | O(1) per-book counting |

The composite hash key `(book, user)` enforces the natural uniqueness constraint (a user cannot have two simultaneous loans of the same book), while `_loan_num` maintains the per-book aggregate without iterating.

## Results

| Input size (n) | Baseline (s) | Optimized (s) | Speedup |
|---:|---:|---:|---:|
| 5,000 | 159.28 | 1.27 | **125×** |
| 6,000 | 231.30 | 1.86 | **124×** |
| 7,000 | 320.87 | 2.47 | **130×** |
| 8,000 | 422.57 | 3.03 | **139×** |
| 9,000 | 523.86 | 4.04 | **130×** |
| 10,000 | 666.19 | 5.03 | **132×** |

Empirical scatter plots confirm the predicted complexity classes: the baseline trace is linear in `n` (O(n) operations dominate), and the optimized trace is dramatically flatter, consistent with O(1) expected per operation.

## Big-O comparison

| Operation | Baseline | Optimized |
|---|---|---|
| `loan_count` | O(n) | **O(1) expected** |
| `start_loan` | O(n) | **O(1) amortized expected** |
| `return_loan` | O(n) amortized | **O(1) amortized expected** |
| `expire_loans` | O(n) | O(n) expected |

## Tech stack

- **Language:** Python 3.11
- **Data structures:** built-in `dict`, custom `Book` / `User` / `Loan` dataclasses
- **Benchmark tooling:** `time.perf_counter`, scatter plots via Google Sheets

## Repository layout

```
.
├── circulation_manager_baseline.py    # list-based reference implementation
├── circulation_manager_optimized.py   # hash-based optimized version
├── benchmark.py                       # time both versions across n = 5K–10K
├── tests/
│   └── test_circulation.py            # correctness tests (both versions agree)
├── report/
│   └── Project1-Circulation-Manager.pdf  # full mathematical analysis
└── README.md
```

## Running it locally

```bash
git clone https://github.com/YCC-TW/circulation-manager.git
cd circulation-manager
python -m pytest tests/         # verify correctness
python benchmark.py             # reproduce the speedup table
```

## Reflection

The interesting design problem wasn't writing the optimized version in isolation — it was making sure both versions exposed the *same observable behavior* (same exceptions, same idempotency rules) so the benchmark was apples-to-apples. The trickiest case was `expire_loans`: even with the hash-based design it stays O(n) because every active loan must be inspected to check expiry — no data structure makes that disappear. We considered a priority queue indexed by expiry time, which would push it to O(k log n) for k expirations, but the spec didn't require it.

## Authors

Yu-Cheng (Calvin) Chang · Jie Chen · Johan Liman — CSUF, Fall 2025
