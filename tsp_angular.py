import gurobipy as gp
from gurobipy import GRB
import math
import numpy as np

def euclidean_distance(p1, p2):
    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])

def angle(i, j, k):
    i = np.array(i)
    j = np.array(j)
    k = np.array(k)

    v1 = j - i
    v2 = k - j

    # norms
    norm1 = np.linalg.norm(v1)
    norm2 = np.linalg.norm(v2)

    if norm1 == 0 or norm2 == 0:
        raise ValueError("Zero-length vector encountered")

    # normalize
    v1_unit = v1 / norm1
    v2_unit = v2 / norm2

    # dot product
    dot = np.dot(v1_unit, v2_unit)

    # numerical safety: clamp to [-1, 1]
    dot = np.clip(dot, -1.0, 1.0)

    # angle in radians (range [0, π])
    theta = np.arccos(dot)

    return theta

def solve_tsp(points):
    n = len(points)

    angles = {}

    for i in range(n):
        for j in range(n):
            for k in range(n):
                if i != j and j != k and k != i:
                    angles[i, j, k] = angle(points[i], points[j], points[k])

    # Distance matrix
    dist = {
        (i, j): euclidean_distance(points[i], points[j])
        for i in range(n) for j in range(n) if i != j
    }

    model = gp.Model("tsp")
    model.setParam("OutputFlag", 0)

    # Decision variables: x[i,j] = 1 if edge i->j is used
    x = model.addVars(dist.keys(), vtype=GRB.BINARY, name="x")

    # Objective: minimize total distance
    model.setObjective(gp.quicksum(angles[i, j, k] * x[i, j] * x[j, k] for i, j, k in angles), GRB.MAXIMIZE)

    # Degree constraints
    model.addConstrs(gp.quicksum(x[i, j] for j in range(n) if i != j) == 1 for i in range(n))
    model.addConstrs(gp.quicksum(x[i, j] for i in range(n) if i != j) == 1 for j in range(n))


    # Subtour elimination callback
    def find_subtours(sol):
        visited = [False] * n
        subtours = []

        for start in range(n):
            if visited[start]:
                continue
            tour = []
            i = start
            while not visited[i]:
                visited[i] = True
                tour.append(i)
                for j in range(n):
                    if i != j and sol[i, j] > 0.5:
                        i = j
                        break
            subtours.append(tour)

        return subtours


    def callback(model, where):
        if where == GRB.Callback.MIPSOL:
            sol = model.cbGetSolution(x)
            subtours = find_subtours(sol)

            for tour in subtours:
                if len(tour) < n:
                    model.cbLazy(
                        gp.quicksum(x[i, j] for i in tour for j in tour if i != j) <= len(tour) - 1
                    )


    model.Params.LazyConstraints = 1
    model.optimize(callback)

    # Check if solution exists and is optimal
    if model.status != GRB.OPTIMAL:
        return None, None

    # Extract solution
    solution = model.getAttr('x', x)

    # Reconstruct tour
    tour = [0]
    current = 0
    while len(tour) < n:
        for j in range(n):
            if current != j and solution[current, j] > 0.5:
                tour.append(j)
                current = j
                break

    return tour, model.ObjVal