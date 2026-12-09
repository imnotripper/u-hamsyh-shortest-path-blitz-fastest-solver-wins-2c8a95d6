#!/usr/bin/env python3
"""Benchmark + correctness harness for the Shortest Path Blitz solver.

1. Runs main.py over the kit's 4 public examples and diffs vs reference.
2. Generates a max-size synthetic test (25,000 nodes / 60,000 edges /
   50,000 queries, reach <= 160,000) and times it — the winner-bar test.
3. Cross-checks every synthetic answer against an independent naive
   Dijkstra (adjacency lists, one run per source, no early stop).

Usage: python3 benchmark.py [--kit <kit dir>] [--out <results json>]
Prints a table; exits 1 if any example or cross-check fails.
"""

import argparse
import json
import os
import random
import subprocess
import sys
import time
from heapq import heappush, heappop

HERE = os.path.dirname(os.path.abspath(__file__))


def run_solver(inp_path, out_path, tag):
    """Run main.py the way the grader does: one case mounted at /input,
    answers written to /output. Isolate the case in its own dirs."""
    import shutil
    in_dir = os.path.join(HERE, ".bench-tmp", f"in-{tag}")
    out_dir = os.path.join(HERE, ".bench-tmp", f"out-{tag}")
    shutil.rmtree(in_dir, ignore_errors=True)
    shutil.rmtree(out_dir, ignore_errors=True)
    os.makedirs(in_dir)
    os.makedirs(out_dir)
    shutil.copy(inp_path, os.path.join(in_dir, os.path.basename(inp_path)))
    env = dict(os.environ)
    env["MAKEFUN_INPUT_DIR"] = in_dir
    env["MAKEFUN_OUTPUT_DIR"] = out_dir
    t0 = time.perf_counter()
    r = subprocess.run(
        [sys.executable, os.path.join(HERE, "main.py")],
        env=env, capture_output=True, text=True, timeout=120,
    )
    dt = time.perf_counter() - t0
    if r.returncode != 0:
        raise RuntimeError(f"solver failed: {r.stderr[-2000:]}")
    want_name = os.path.basename(out_path)
    with open(os.path.join(out_dir, want_name)) as f:
        return f.read(), dt


def naive_answers(n, edges, queries):
    """Independent reference: plain adjacency-list Dijkstra per source."""
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    out = []
    cache = {}
    for s, t in queries:
        if s not in cache:
            dist = {s: 0}
            heap = [(0, s)]
            while heap:
                d, u = heappop(heap)
                if d != dist.get(u):
                    continue
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist.get(v, 1 << 62):
                        dist[v] = nd
                        heappush(heap, (nd, v))
            cache[s] = dist
        out.append(str(cache[s].get(t, -1)))
    return out


def gen_max_test(seed=7):
    """25k nodes / 60k edges / 50k queries; 3 sources inside a 10k-node
    core so reach = 3 * (10k nodes + 36k edges) = 138k <= 160k."""
    rng = random.Random(seed)
    n, m, q = 25000, 60000, 50000
    core_n, core_m = 10000, 36000
    edges = []
    # core: random sparse graph, weights 0..10**12 (incl. 0 and huge)
    for _ in range(core_m):
        edges.append((rng.randrange(core_n), rng.randrange(core_n),
                      rng.choice([0, rng.randrange(10 ** 12)])))
    # outside core: edges that sources can never reach
    for _ in range(m - core_m):
        edges.append((rng.randrange(core_n, n), rng.randrange(core_n, n),
                      rng.randrange(10 ** 9)))
    sources = [0, 1, 2]
    queries = []
    for _ in range(q):
        s = rng.choice(sources)
        t = rng.randrange(core_n) if rng.random() < 0.9 else rng.randrange(n)
        queries.append((s, t))
    lines = [f"{n} {m} {q}"]
    lines += [f"{u} {v} {w}" for u, v, w in edges]
    lines += [f"{s} {t}" for s, t in queries]
    return "\n".join(lines) + "\n", edges, queries


def gen_edge_case_test(seed=11):
    """Small nasty graph: self-loops, parallel edges, 0 weights, s==t,
    unreachable targets, huge weights past 2**53."""
    rng = random.Random(seed)
    n = 40
    edges = []
    for _ in range(120):
        edges.append((rng.randrange(n), rng.randrange(n),
                      rng.choice([0, 1, 2, 10 ** 9, 2 ** 53 + 7, 10 ** 12])))
    edges += [(0, 0, 5), (3, 3, 0), (5, 6, 100), (5, 6, 1), (5, 6, 50)]
    queries = [(rng.randrange(n), rng.randrange(n)) for _ in range(200)]
    queries += [(0, 0), (3, 3), (5, 6), (39, 0), (0, 39)]
    m, q = len(edges), len(queries)
    lines = [f"{n} {m} {q}"]
    lines += [f"{u} {v} {w}" for u, v, w in edges]
    lines += [f"{s} {t}" for s, t in queries]
    return "\n".join(lines) + "\n", edges, queries


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kit", default=os.path.expanduser(
        "~/workspace/makefun/kits/shortest-path/"
        "u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6-kit"))
    ap.add_argument("--out", default=os.path.join(HERE, "docs",
                                                  "benchmark-results.json"))
    args = ap.parse_args()

    tmp = os.path.join(HERE, ".bench-tmp")
    os.makedirs(tmp, exist_ok=True)
    results = {"examples": {}, "synthetic": {}}
    ok = True

    # 1. public examples --------------------------------------------------
    print(f"{'example':<14}{'time':>9}  result")
    for case in ["ex1-brief", "ex2-edges", "ex3-single", "p1-practice"]:
        inp = os.path.join(args.kit, "examples", "input", case + ".in")
        ref = os.path.join(args.kit, "examples", "reference", case + ".out")
        got, dt = run_solver(inp, os.path.join(tmp, case + ".out"), case)
        with open(ref) as f:
            want = f.read()
        passed = got == want
        ok &= passed
        results["examples"][case] = {"seconds": round(dt, 4), "pass": passed}
        print(f"{case:<14}{dt:>8.3f}s  {'PASS' if passed else 'FAIL'}")

    # 2. max-size synthetic + naive cross-check ---------------------------
    text, edges, queries = gen_max_test()
    inp = os.path.join(tmp, "max.in")
    with open(inp, "w") as f:
        f.write(text)
    got, dt = run_solver(inp, os.path.join(tmp, "max.out"), "max")
    t0 = time.perf_counter()
    want = naive_answers(25000, edges, queries)
    naive_dt = time.perf_counter() - t0
    passed = got.split() == want
    ok &= passed
    results["synthetic"]["max_size"] = {
        "nodes": 25000, "edges": 60000, "queries": 50000,
        "reach": 138000, "seconds": round(dt, 4),
        "naive_seconds": round(naive_dt, 4), "pass": passed,
        "winner_bar_seconds": 0.5,
        "winner_bar_met": dt <= 0.5,
    }
    print(f"{'max-synthetic':<14}{dt:>8.3f}s  "
          f"{'PASS' if passed else 'FAIL'} (naive {naive_dt:.3f}s, "
          f"winner-bar 0.5s: {'MET' if dt <= 0.5 else 'MISSED'})")

    # 3. nasty edge-case test + naive cross-check -------------------------
    text, edges, queries = gen_edge_case_test()
    inp = os.path.join(tmp, "edge.in")
    with open(inp, "w") as f:
        f.write(text)
    got, dt = run_solver(inp, os.path.join(tmp, "edge.out"), "edge")
    want = naive_answers(40, edges, queries)
    passed = got.split() == want
    ok &= passed
    results["synthetic"]["edge_cases"] = {
        "seconds": round(dt, 4), "pass": passed}
    print(f"{'edge-cases':<14}{dt:>8.3f}s  {'PASS' if passed else 'FAIL'}")

    with open(args.out, "w") as f:
        json.dump(results, f, indent=2)
    print("results ->", args.out)
    print("ALL PASS" if ok else "FAILURES PRESENT")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
