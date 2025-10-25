# Referensi konsep: 
# - Lin, S., & Kernighan, B. W. (1973). "An effective heuristic algorithm for the traveling-salesman problem."
# - Wikipedia contributors. (2024). "2-opt" – Wikipedia.

import numpy as np
import time
from utils import total_route_distance

def nearest_neighbor_route(start, dist):
    n = len(dist)
    unvisited = set(range(n))
    route = [start]
    unvisited.remove(start)
    cur = start
    while unvisited:
        nxt = min(unvisited, key=lambda x: dist[cur][x])
        route.append(nxt)
        unvisited.remove(nxt)
        cur = nxt
    route.append(start)
    return route

def two_opt(route, dist):
    improved = True
    while improved:
        improved = False
        for i in range(1, len(route)-2):
            for j in range(i+1, len(route)-1):
                a, b, c, d = route[i-1], route[i], route[j], route[j+1]
                delta = dist[a][c] + dist[b][d] - dist[a][b] - dist[c][d]
                if delta < 0:
                    route[i:j+1] = reversed(route[i:j+1])
                    improved = True
    return route

def baseline_nn_2opt(dist, depot=0):
    start_time = time.perf_counter()
    route = nearest_neighbor_route(depot, dist)
    route = two_opt(route, dist)
    total_dist = total_route_distance(route, dist)
    exec_time = time.perf_counter() - start_time
    return route, total_dist, exec_time
