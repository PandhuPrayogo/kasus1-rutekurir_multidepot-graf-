import pandas as pd
import numpy as np
from utils import load_data, compute_distance_matrix
from baseline_nn_2opt import baseline_nn_2opt
from optimized_voronoi_dp import optimized_voronoi_dp

DATA_PATH = "data/McDonalds.csv"

if __name__ == "__main__":
    coords = load_data(DATA_PATH)
    dist = compute_distance_matrix(coords)

    # Misal: 3 depot pertama, sisanya pelanggan
    depots = [0, 1, 2]
    customers = list(range(3, len(coords)))

    print("=== BASELINE (NN + 2-OPT) ===")
    route, total_dist, exec_time = baseline_nn_2opt(dist, depot=0)
    print(f"Total jarak: {total_dist:.3f}, waktu: {exec_time:.4f}s")

    print("\n=== OPTIMIZED (Voronoi + DP) ===")
    details, total_opt, exec_opt = optimized_voronoi_dp(dist, depots, customers)
    print(f"Total jarak: {total_opt:.3f}, waktu: {exec_opt:.4f}s")

    # Simpan hasil
    pd.DataFrame({
        'Algorithm': ['Baseline', 'Optimized'],
        'Total_Distance': [total_dist, total_opt],
        'Execution_Time(s)': [exec_time, exec_opt]
    }).to_csv("results/comparison_summary.csv", index=False)
    print("\nHasil disimpan ke results/comparison_summary.csv")
