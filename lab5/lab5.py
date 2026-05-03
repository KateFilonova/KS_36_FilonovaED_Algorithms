import random
import time
import matplotlib.pyplot as plt
from collections import deque

class Graph:
    def __init__(self, num_vertices, is_directed=False):
        self.num_vertices = num_vertices
        self.is_directed = is_directed
        self.adj_list = [[] for _ in range(num_vertices)]
        self.edge_list = []

    def add_edge(self, u, v, weight):
        if u == v or weight <= 0:
            return False
        if any(neigh == v for neigh, _ in self.adj_list[u]):
            return False
        self.adj_list[u].append((v, weight))
        if not self.is_directed:
            self.adj_list[v].append((u, weight))
        if u > v:
            u, v = v, u
        self.edge_list.append((u, v, weight))
        return True

    def get_adjacency_matrix(self):
        mat = [[0] * self.num_vertices for _ in range(self.num_vertices)]
        for u in range(self.num_vertices):
            for v, w in self.adj_list[u]:
                mat[u][v] = w
        return mat

    def is_connected(self):
        if self.num_vertices == 0:
            return True
        visited = [False] * self.num_vertices
        q = deque([0])
        visited[0] = True
        count = 1
        while q:
            u = q.popleft()
            for v, _ in self.adj_list[u]:
                if not visited[v]:
                    visited[v] = True
                    q.append(v)
                    count += 1
        return count == self.num_vertices


class UnionFind:
    def __init__(self, n):
        self.parent = list(range(n))
        self.rank = [0] * n

    def find(self, x):
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, x, y):
        px = self.find(x)
        py = self.find(y)
        if px == py:
            return False
        if self.rank[px] < self.rank[py]:
            self.parent[px] = py
        elif self.rank[px] > self.rank[py]:
            self.parent[py] = px
        else:
            self.parent[py] = px
            self.rank[px] += 1
        return True


def kruskal(graph):
    edges = []
    for u in range(graph.num_vertices):
        for v, w in graph.adj_list[u]:
            if u < v:
                edges.append((w, u, v))
    edges.sort()
    uf = UnionFind(graph.num_vertices)
    mst_weight = 0
    edges_used = 0
    for w, u, v in edges:
        if uf.union(u, v):
            mst_weight += w
            edges_used += 1
            if edges_used == graph.num_vertices - 1:
                break
    return mst_weight


def generate_random_weighted_graph(n, min_degree, max_weight=20):
    graph = Graph(n, is_directed=False)
    # Создаём остовное дерево (гарантия связности)
    for i in range(1, n):
        u = random.randint(0, i - 1)
        v = i
        weight = random.randint(1, max_weight)
        graph.add_edge(u, v, weight)
    # Добавляем дополнительные рёбра до min_degree
    attempts = 0
    while attempts < 5000:
        attempts += 1
        degrees = [len(graph.adj_list[i]) for i in range(n)]
        if all(d >= min_degree for d in degrees):
            break
        u = random.randint(0, n - 1)
        v = random.randint(0, n - 1)
        if u == v or any(neigh == v for neigh, _ in graph.adj_list[u]):
            continue
        weight = random.randint(1, max_weight)
        graph.add_edge(u, v, weight)
    return graph


# Эксперимент
ns = [10, 20, 50, 100]
min_degs = [3, 4, 10, 20]
avg_times = []
random.seed(42)  # для воспроизводимости

print("Запуск лабораторной работы №5...\n")

for idx, n in enumerate(ns):
    min_d = min_degs[idx]
    g = generate_random_weighted_graph(n, min_d)

    # Пример матрицы смежности (для N=10)
    if n == 10:
        print("Пример матрицы смежности для графа с 10 вершинами:")
        mat = g.get_adjacency_matrix()
        for row in mat:
            print(row)
        print()

    # 8 тестов на каждом графе
    test_times = []
    for _ in range(8):
        start = time.time()
        _ = kruskal(g)
        test_times.append(time.time() - start)

    avg_time = sum(test_times) / len(test_times)
    avg_times.append(avg_time)
    print(f"Граф N={n} | min_degree={min_d} | среднее время Краскала: {avg_time:.6f} сек")

# График
plt.figure(figsize=(10, 6))
plt.plot(ns, avg_times, marker='o', linestyle='-', color='blue', label='Алгоритм Краскала')
plt.title('Время выполнения алгоритма Краскала')
plt.xlabel('Количество вершин (N)')
plt.ylabel('Среднее время (секунды)')
plt.grid(True)
plt.legend()
plt.savefig('lab5_kruskal_time_plot.png')
plt.show()

print("\n График сохранён")