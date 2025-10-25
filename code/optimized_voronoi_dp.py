# Referensi konsep:
# - Held, M., & Karp, R. M. (1962). "A dynamic programming approach to sequencing problems."
# - Wikipedia contributors. (2024). "Travelling salesman problem" – Held–Karp algorithm section.

# temp fix for optimized_voronoi_dp with debug & fallback
from functools import lru_cache
import numpy as np
import time

def nearest_neighbor_local(depot, nodes, dist):
    # nodes: list of global indices; return route (global indices) and cost
    cur = depot
    unvisited = set(nodes)
    route = [depot]
    while unvisited:
        nxt = min(unvisited, key=lambda v: dist[cur][v])
        route.append(nxt)
        unvisited.remove(nxt)
        cur = nxt
    route.append(depot)
    # compute cost
    cost = sum(dist[route[i]][route[i+1]] for i in range(len(route)-1))
    return route, cost

def two_opt_local(route, dist):
    improved = True
    while improved:
        improved = False
        for i in range(1, len(route)-2):
            for j in range(i+1, len(route)-1):
                a, b, c, d = route[i-1], route[i], route[j], route[j+1]
                delta = dist[a][c] + dist[b][d] - dist[a][b] - dist[c][d]
                if delta < -1e-12:
                    route[i:j+1] = list(reversed(route[i:j+1]))
                    improved = True
    return route

def held_karp_dp_reconstruct(dist, depot, nodes):
    # nodes: list of global indices
    m = len(nodes)
    if m == 0:
        return [], 0.0
    idx = {i: nodes[i] for i in range(m)}
    FULL = (1<<m) - 1
    parent = {}

    @lru_cache(None)
    def dp(mask, last):
        if mask == (1<<last):
            return dist[depot][idx[last]]
        best = float('inf')
        best_prev = None
        pmask = mask ^ (1<<last)
        for prev in range(m):
            if pmask & (1<<prev):
                val = dp(pmask, prev) + dist[idx[prev]][idx[last]]
                if val < best:
                    best = val
                    best_prev = prev
        parent[(mask, last)] = best_prev
        return best

    best_cost = float('inf')
    best_last = None
    for last in range(m):
        cost = dp(FULL, last) + dist[idx[last]][depot]
        if cost < best_cost:
            best_cost = cost
            best_last = last

    # reconstruct path of customers (in terms of idx keys)
    mask = FULL
    last = best_last
    order = []
    while mask:
        order.append(idx[last])
        prev = parent.get((mask, last), None)
        mask = mask ^ (1<<last)
        last = prev if prev is not None else None
        if last is None:
            break
    order = list(reversed(order))  # nodes visited order
    route = [depot] + order + [depot]
    return route, float(best_cost)

def optimized_voronoi_dp(dist, depots, customers):
    t0 = time.perf_counter()
    # assign
    groups = {d: [] for d in depots}
    for c in customers:
        d_star = min(depots, key=lambda d: dist[d][c])
        groups[d_star].append(c)

    total = 0.0
    details = []
    print("DEBUG optimized: groups sizes:")
    for d in depots:
        nodes = groups[d]
        print(f"  depot {d}: {len(nodes)} nodes")
        if len(nodes) == 0:
            details.append((d, nodes, 0.0, "empty"))
            continue
        if len(nodes) <= 20:
            route, cost = held_karp_dp_reconstruct(dist, d, nodes)
            details.append((d, nodes, cost, "held-karp"))
            total += cost
        else:
            # fallback to NN+2opt
            route, cost = nearest_neighbor_local(d, nodes, dist)
            route = two_opt_local(route, dist)
            cost = sum(dist[route[i]][route[i+1]] for i in range(len(route)-1))
            details.append((d, nodes, cost, f"nn+2opt(fallback, m={len(nodes)})"))
            total += cost
    t1 = time.perf_counter()
    print("DEBUG details per depot (depot, m, method, cost):")
    for it in details:
        d, nodes, cost, method = it
        print(f"  depot {d}: m={len(nodes):3d}, method={method}, cost={cost:.6f}")
    return details, total, t1 - t0
