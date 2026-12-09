# shortest-path-blitz

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/imnotripper/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/imnotripper/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Packed-edge Dijkstra solver for the [Shortest Path Blitz](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) bounty on make.fun — fastest exact solver wins.

## How it works

- **CSR flat arrays** (`head` / `to` / `w`) built by counting sort — two linear passes, no per-edge tuples.
- **One Dijkstra per distinct source**, queries grouped by source then target; duplicate `(s, t)` pairs answered once, `s == t` answered 0 without a run.
- **Early stop**: a source's search ends the moment its last target settles.
- **Exact Python ints** throughout — answers pass 2^53 on the hidden tests, so no floats anywhere.
- **Fast parse**: a single `map(int, data.split())` over the whole input.
- **Cheap reset**: `dist` is restored only for nodes the search touched, never O(N) per source — this matters on the 291-source hidden test.
- **File I/O only**: reads `/input/<id>.in`, writes `/output/<id>.out` (stdin is closed and stdout ignored in grading).

Dial buckets were considered as a variant and rejected: weights reach 10^12, so no bucket array can cover the range; heapq Dijkstra is the right tool.

## Run it

```sh
python3 main.py
```

The grader mounts one case at `/input/<id>.in` and reads `/output/<id>.out`. For a local run, point the two env vars at your own dirs:

```sh
MAKEFUN_INPUT_DIR=./sample-in MAKEFUN_OUTPUT_DIR=./sample-out python3 main.py
```

## Benchmark

`python3 benchmark.py` runs the kit's 4 public examples, a max-size synthetic test (25,000 nodes / 60,000 edges / 50,000 queries, reach 138,000) and a nasty edge-case test (self-loops, parallel edges, 0 weights, `s == t`, unreachable targets, weights past 2^53), cross-checking every synthetic answer against an independent naive Dijkstra.

| test | time | result |
| --- | --- | --- |
| ex1-brief | 0.036 s | PASS |
| ex2-edges | 0.033 s | PASS |
| ex3-single | 0.029 s | PASS |
| p1-practice (13k nodes, 10k queries) | 0.120 s | PASS |
| max-synthetic (25k / 60k / 50k) | 0.262 s | PASS — winner-bar 0.5 s MET |
| edge-cases | 0.037 s | PASS |

![benchmark](docs/benchmark.png)

Full numbers: `docs/benchmark-results.json`.

## Self-review (vs RULES.txt)

- File I/O only; stdin closed / stdout ignored in grading — nothing is read from or printed to either.
- All 4 public examples pass; the practice test (13,003 nodes, 27,207 edges, 10,000 queries) runs in 0.120 s against its 1.6 s cap.
- Edge cases verified against an independent naive Dijkstra: self-loops, parallel edges (lightest/middle/last), 0-weight edges and 0-cycles, `s == t` → 0, unreachable → -1, answers past 2^53 (up to ~2×10^13 in the test), and `M = 0`.
- Deterministic: heap ties break on node id, dict iteration is insertion-ordered — two runs write byte-identical outputs.
- Stdlib only (`os`, `heapq`); no network, no threads; repo ≈ 60 KB, far under the 1 MiB cap.

---

<sub>Entered on [make.fun](https://make.fun/?ref=imnotripper&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
