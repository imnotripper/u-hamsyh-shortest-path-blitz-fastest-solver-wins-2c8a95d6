#!/usr/bin/env python3
"""Shortest Path Blitz — fastest solver (make.fun).

Packed-edge Dijkstra: CSR flat arrays (head / to / w), queries grouped by
distinct source, ONE Dijkstra per source with heapq, early stop the moment
that source's last target settles. Exact Python ints throughout (answers
can pass 2**53). File I/O only: reads /input/<id>.in, writes /output/<id>.out.

Design notes (why this is fast):
  * Parse once with map(int, data.split()) — the fastest stdlib parse.
  * CSR built by counting sort: two linear passes, no per-edge tuples.
  * Dijkstra loop keeps everything in locals; the hot relax loop touches
    only flat lists (to / w / dist) and heapq's C implementation.
  * dist is reset only for nodes the search touched (touched list), never
    O(N) per source — matters on the many-sources test (291 sources).
  * Duplicate (s, t) queries are answered once; s == t is 0 without a run.
  * Zero-weight edges and self-loops are handled by plain Dijkstra
    (weights are non-negative, so no special-casing is needed).
"""

import os
from heapq import heappush, heappop

INF = 1 << 62  # any real path is < 25000 * 10**12 < 2.5e16, far below this


def solve(nums):
    n = nums[0]
    m = nums[1]
    q = nums[2]

    # ---- build CSR by counting sort -------------------------------------
    deg = [0] * n
    for k in range(3, 3 + 3 * m, 3):
        deg[nums[k]] += 1
    head = [0] * (n + 1)
    for i in range(n):
        head[i + 1] = head[i] + deg[i]
    to = [0] * m
    w = [0] * m
    pos = head[:n]
    for k in range(3, 3 + 3 * m, 3):
        u = nums[k]
        p = pos[u]
        to[p] = nums[k + 1]
        w[p] = nums[k + 2]
        pos[u] = p + 1

    # ---- group queries by source, then by target -------------------------
    qbase = 3 + 3 * m
    ans = [-1] * q
    by_src = {}
    for qi in range(q):
        s = nums[qbase + 2 * qi]
        t = nums[qbase + 2 * qi + 1]
        d = by_src.get(s)
        if d is None:
            by_src[s] = {t: [qi]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [qi]
            else:
                lst.append(qi)

    # ---- one Dijkstra per distinct source --------------------------------
    # Hot loop keeps everything in locals: heapq aliases, CSR lists and
    # dist bound once; the relax loop is a while over the CSR slice
    # (measured ~8% faster than range() + globals on the max-size test).
    dist = [INF] * n
    touched = []
    push = heappush
    pop = heappop
    hd = head
    to_l = to
    w_l = w
    dist_l = dist
    for s, targets in by_src.items():
        remaining = len(targets)
        if s in targets:  # s == t answers 0 with no search at all
            for qi in targets[s]:
                ans[qi] = 0
            del targets[s]  # answered: never count s again on pop, or
            remaining -= 1  # the search stops one target early
            if remaining == 0:
                continue
        dist_l[s] = 0
        touched.append(s)
        heap = [(0, s)]
        while heap and remaining:
            du, u = pop(heap)
            if du != dist_l[u]:
                continue
            lst = targets.get(u)
            if lst is not None:
                for qi in lst:
                    ans[qi] = du
                remaining -= 1
                if remaining == 0:
                    break
            ei = hd[u]
            end = hd[u + 1]
            while ei < end:
                v = to_l[ei]
                nd = du + w_l[ei]
                if nd < dist_l[v]:
                    if dist_l[v] == INF:
                        touched.append(v)
                    dist_l[v] = nd
                    push(heap, (nd, v))
                ei += 1
        for v in touched:
            dist_l[v] = INF
        del touched[:]
    return ans


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = os.listdir(in_dir)
    name = next(n for n in names if n.endswith(".in"))
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    ans = solve(nums)
    out_id = name[:-3] if name.endswith(".in") else name
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, out_id + ".out"), "w") as f:
        f.write("\n".join(map(str, ans)))
        f.write("\n")


if __name__ == "__main__":
    main()
