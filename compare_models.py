import time
import math
import numpy as np
import matplotlib.pyplot as plt

from randomPoints import sample_uniform_circle

from tsp_angular import solve_tsp
from tsp_angular_linear import solve_qtsp_linearized
from tsp_angular_linear_triangle import solve_qtsp_linearized_triangle


def time_model(model, points):
    start = time.perf_counter()
    model(points)
    return time.perf_counter() - start


def benchmark(k=3, n_min=6, n_max=12, radius=1):
    ns = list(range(n_min, n_max + 1))

    times_lin = []
    times_tri = []

    for n in ns:
        print(f"Testing n={n}")

        t1 = []
        t2 = []
        t3 = []

        for _ in range(k):
            points = sample_uniform_circle(n, radius)

            t2.append(time_model(solve_qtsp_linearized, points))
            t3.append(time_model(solve_qtsp_linearized_triangle, points))

        times_lin.append(np.mean(t2))
        times_tri.append(np.mean(t3))

    return ns, times_lin, times_tri


def plot_results(ns, t2, t3):
    plt.figure()

    plt.plot(ns, t2, label="Linearized QTSP", marker="o")
    plt.plot(ns, t3, label="Linearized + Triangle", marker="o")

    plt.xlabel("n (Anzahl Knoten)")
    plt.ylabel("Durchschnittliche Laufzeit (s)")
    plt.title("TSP Model Comparison (Runtime)")
    plt.legend()
    plt.grid(True)

    plt.show()


def main():
    k = 3

    ns, t2, t3 = benchmark(k=k, n_min=6, n_max=16)

    plot_results(ns, t2, t3)


if __name__ == "__main__":
    main()