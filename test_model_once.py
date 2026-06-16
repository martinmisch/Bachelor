import math
from randomPoints import sample_uniform_circle, sample_uniform_2d
import numpy as np

# IMPORT DEIN MODELL
from tsp_angular_linear import solve_qtsp_linearized
from tsp_angular_linear_triangle import solve_qtsp_linearized_triangle
from tsp_angular import solve_tsp
# alternativ:
# from tsp_angular import solve_tsp


def main():
    n = 10
    radius = 1

    # 1. random instance
    points = sample_uniform_2d(n, 0, 10).tolist()

    points.append((0, 0))
    points.append((0, 10))
    points.append((10, 0))
    points.append((10, 10))

    points = np.array(points)

    # 2. solve model
    tour, obj = solve_qtsp_linearized(points)

    # 3. compute metric
    sol = (n + 4) * math.pi - obj

    # 4. print results
    print("Tour:", tour)
    print("Objective:", obj)
    print("sol = n*pi - obj:", sol)


if __name__ == "__main__":
    main()