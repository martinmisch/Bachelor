import random
import math
import gurobipy as gp
from gurobipy import GRB

# Number of nodes
n = 6

# Generate random points in [0,10]^2
points = [(random.uniform(0, 10), random.uniform(0, 10)) for _ in range(n)]

# Compute angle "matrix"
angle = {}

for i in range(n):
    for j in range(n):
        for k in range(n):
            if i != j and j != k and i != k:
                # vectors: j-i and j-k
                v1 = (points[i][0] - points[j][0], points[i][1] - points[j][1])
                v2 = (points[k][0] - points[j][0], points[k][1] - points[j][1])
                
                # dot product
                dot = v1[0]*v2[0] + v1[1]*v2[1]
                
                # norms
                norm1 = math.hypot(v1[0], v1[1])
                norm2 = math.hypot(v2[0], v2[1])
                
                # avoid division by zero
                if norm1 == 0 or norm2 == 0:
                    continue
                
                # clamp for numerical stability
                cos_theta = max(-1, min(1, dot / (norm1 * norm2)))
                
                angle[i, j, k] = math.acos(cos_theta)  # radians

# Create model
m = gp.Model("Angle-QIP")

# Create integer variables
x = m.addVars([(i, j) for i in range(n) for j in range(n) if i != j], vtype=GRB.BINARY, name="x")

# Objective: minimize total distance
m.setObjective(
    gp.quicksum(
        angle[i, j, k] * x[i, j] * x[j, k]
        for (i, j, k) in angle
    ),
    GRB.MAXIMIZE
)

# Degree-2 constraints (each node has exactly 2 edges)
for i in range(n):
    m.addConstr(gp.quicksum(x[i, j] for j in range(n) if i != j) == 2)

# Subtour elimination via lazy constraints
def subtour(edges):
    visited = [False] * n
    cycles = []
    lengths = []

    for i in range(n):
        if not visited[i]:
            cycle = []
            stack = [i]
            while stack:
                node = stack.pop()
                if not visited[node]:
                    visited[node] = True
                    cycle.append(node)
                    neighbors = [j for (u, j) in edges if u == node]
                    stack.extend(neighbors)
            cycles.append(cycle)
            lengths.append(len(cycle))

    shortest = cycles[lengths.index(min(lengths))]
    return shortest

def callback(model, where):
    if where == GRB.Callback.MIPSOL:
        vals = model.cbGetSolution(x)
        edges = [(i, j) for (i, j) in x.keys() if vals[i, j] > 0.5]

        tour = subtour(edges)
        if len(tour) < n:
            model.cbLazy(
                gp.quicksum(x[i, j] for i in tour for j in tour if i != j)
                <= len(tour) - 1
            )

# Enable lazy constraints
m.Params.LazyConstraints = 1

# Optimize
m.optimize(callback)

# Extract solution
solution_edges = [(i, j) for (i, j) in x.keys() if x[i, j].X > 0.5]

print("Tour edges:", solution_edges)
print("Total distance:", m.objVal)
print("Pi Value:", n * math.pi - m.objVal)