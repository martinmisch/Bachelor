import numpy as np
import matplotlib.pyplot as plt
from tsp import solve_tsp

# parameters
n_instances = 2000
n_points = 8          # you can adjust this
r_values = np.arange(0, 10.5, 0.5)

# storage
avg_lengths = []
unsolved_counts = []

# reproducibility (optional)
rng = np.random.default_rng(42)

for r in r_values:
    lengths = []
    unsolved = 0

    for _ in range(n_instances):
        # generate random points in [0, 10]^2
        points = rng.uniform(0, 10, size=(n_points, 2))

        _, result = solve_tsp(points, r)

        if result is None:
            unsolved += 1
        else:
            lengths.append(result)

    unsolved_counts.append(unsolved)

    if lengths:
        avg_lengths.append(np.mean(lengths))
    else:
        avg_lengths.append(np.nan)  # or 0, depending on preference

    print(f"r={r:.1f}: unsolved={unsolved}/{n_instances}")

# plot average tour length vs r
plt.figure()
plt.plot(r_values, avg_lengths, marker='o')
plt.xlabel("r (forbidden edge threshold)")
plt.ylabel("Average optimal tour length")
plt.title("TSP with forbidden edges vs radius constraint")
plt.grid(True)
plt.show()

# plot unsolved counts
plt.figure()
y = np.array(unsolved_counts)

# replace 0s so log scale works
y = np.where(y == 0, 1, y)  # or 1e-6 if you prefer proportions
plt.plot(r_values, y, marker='o', color='red')
plt.yscale('log')  # <-- log y-axis

plt.xlabel("r")
plt.ylabel("Number of unsolved instances")
plt.title("Feasibility vs radius constraint")
plt.grid(True)
plt.show()