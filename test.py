
from itertools import combinations

dist = list(combinations(range(10), 2))

dist = {}

for i, j in combinations(range(5), 2):
    dist[i, j] = 2
    

print(dist)