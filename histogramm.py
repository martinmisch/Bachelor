import random
import math
import matplotlib.pyplot as plt
from tsp_angular import solve_tsp
import numpy as np
from randomPoints import sample_uniform_2d, sample_uniform_circle

n = 6
runs = 1000

results = []

R = 1  # Radius

for r in range(runs):
    if r % 10 == 0:
        print(r)
    
    points = sample_uniform_circle(n, 1)

    # points= [(0, 0), (0, 1), (1, 0), (2, 1)]

    edges, total_dist = solve_tsp(points, 0.5)

    sol = n * math.pi - total_dist
    results.append(sol)

# --- Statistik: Anteil > π ---
count_gt_pi = sum(1 for x in results if x > math.pi)
percentage_gt_pi = 100 * count_gt_pi / runs

mean_sol = np.mean(results)
print(f"Erwartungswert (E[sol]): {mean_sol:.4f}")

print(f"Anteil sol > π: {percentage_gt_pi:.2f}%")

plt.hist(results, bins=20, density=True, alpha=0.75)
plt.xlabel("sol")
plt.ylabel("Wahrscheinlichkeitsdichte")
plt.title(f"Verteilung von sol über {runs} Läufe")
plt.show()

