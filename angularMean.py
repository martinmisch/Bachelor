import random
import math
from tsp_angular import solve_tsp

n = 5
num_runs = 500

sol_values = []

for j in range(num_runs):
    points = [
        (random.uniform(0, 10), random.uniform(0, 10), random.uniform(0, 10))
        for _ in range(n)
    ]

    edges, total_dist = solve_tsp(points, 0.5)

    sol = n * math.pi - total_dist
    sol_values.append(sol)
    if j%100 == 0:
        print(j)

mean_sol = sum(sol_values) / num_runs

print("Mean sol over", num_runs, "runs:", mean_sol)