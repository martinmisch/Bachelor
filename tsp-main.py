# Generate random points
import random
import math
from tsp_angular import solve_tsp

n = 8
points = [
    (random.uniform(0, 10), random.uniform(0, 10))
    for _ in range(n)
]


edges, total_dist = solve_tsp(points, 0.5)

sol = n * math.pi - total_dist

print("Points:", points)
print("Tour edges:", edges)
print("Total distance:", sol)