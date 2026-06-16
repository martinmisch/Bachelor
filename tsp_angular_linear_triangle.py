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

    norm1 = np.linalg.norm(v1)
    norm2 = np.linalg.norm(v2)

    if norm1 == 0 or norm2 == 0:
        raise ValueError("Zero-length vector encountered")

    v1_unit = v1 / norm1
    v2_unit = v2 / norm2

    dot = np.dot(v1_unit, v2_unit)
    dot = np.clip(dot, -1.0, 1.0)

    return np.arccos(dot)

def solve_qtsp_linearized_triangle(points):
    n = len(points)

    # angles d_ijk
    angles = {
        (i, j, k): angle(points[i], points[j], points[k])
        for i in range(n)
        for j in range(n)
        for k in range(n)
        if i != j and j != k and i != k
    }

    # distances (optional, falls du sie später brauchst)
    dist = {
        (i, j): euclidean_distance(points[i], points[j])
        for i in range(n)
        for j in range(n)
        if i != j
    }

    model = gp.Model("tsp_linearized")
    model.setParam("OutputFlag", 0)

    # x_ij variables
    x = model.addVars(dist.keys(), vtype=GRB.BINARY, name="x")

    # y_ijk variables (linearization)
    y = model.addVars(
        [(i, j, k) for i in range(n)
                   for j in range(n)
                   for k in range(n)
                   if i != j and j != k and i != k],
        vtype=GRB.BINARY,
        name="y"
    )

    # objective (linear)
    model.setObjective(
        gp.quicksum(angles[i, j, k] * y[i, j, k] for (i, j, k) in y),
        GRB.MAXIMIZE
    )

        # strengthened triangle inequalities

    # 1) y_ijk + y_kij <= x_ij
    model.addConstrs(
        y[i, j, k] + y[k, i, j] <= x[i, j]
        for i in range(n)
        for j in range(n)
        for k in range(n)
        if i != j and j != k and i != k
    )

    # 2) x_ij + x_ik + x_jk - y_ijk - y_ikj - y_jik <= 1
    model.addConstrs(
        x[i, j] + x[i, k] + x[j, k]
        - y[i, j, k] - y[i, k, j] - y[j, i, k]
        <= 1
        for i in range(n)
        for j in range(n)
        for k in range(n)
        if i != j and j != k and i != k
    )

    # degree constraints
    model.addConstrs(
        gp.quicksum(x[i, j] for j in range(n) if i != j) == 1
        for i in range(n)
    )

    model.addConstrs(
        gp.quicksum(x[i, j] for i in range(n) if i != j) == 1
        for j in range(n)
    )

    # linking constraints (Fischer-Helmberg)
    model.addConstrs(
        x[i, j] == gp.quicksum(y[i, j, k] for k in range(n) if k != i and k != j)
        for i in range(n)
        for j in range(n)
        if i != j
    )

    model.addConstrs(
        x[j, k] == gp.quicksum(y[i, j, k] for i in range(n) if i != j and i != k)
        for j in range(n)
        for k in range(n)
        if j != k
    )

    # subtour elimination (lazy constraints on x)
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
                        gp.quicksum(x[i, j] for i in tour for j in tour if i != j)
                        <= len(tour) - 1
                    )

    model.Params.LazyConstraints = 1
    model.optimize(callback)

    if model.status != GRB.OPTIMAL:
        return None, None

    sol = model.getAttr("x", x)

    tour = [0]
    current = 0

    while len(tour) < n:
        for j in range(n):
            if current != j and sol[current, j] > 0.5:
                tour.append(j)
                current = j
                break

    return tour, model.ObjVal