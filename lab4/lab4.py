import random
import time
from collections import deque
import matplotlib.pyplot as plt


class Graph:
    def __init__(self, num_vertices, edges, is_directed=False):
        self.num_vertices = num_vertices
        self.is_directed = is_directed
        self.adj_list = [[] for _ in range(num_vertices)]
        self.edge_list = []
        existing = set()
        for u, v in edges:
            if u == v:
                continue
            if is_directed:
                key = (u, v)
            else:
                key = (min(u, v), max(u, v))
            if key in existing:
                continue
            existing.add(key)
            self.adj_list[u].append(v)
            if not is_directed:
                self.adj_list[v].append(u)
            if is_directed:
                self.edge_list.append((u, v))
            else:
                self.edge_list.append(key)

    def get_adjacency_matrix(self):
        mat = [[0] * self.num_vertices for _ in range(self.num_vertices)]
        for u in range(self.num_vertices):
            for v in self.adj_list[u]:
                mat[u][v] = 1
        return mat

    def get_incidence_matrix(self):
        num_edges = len(self.edge_list)
        if num_edges == 0:
            return []
        inc = [[0] * num_edges for _ in range(self.num_vertices)]
        for col, (u, v) in enumerate(self.edge_list):
            if self.is_directed:
                inc[u][col] = 1  # выходит
                inc[v][col] = -1  # входит
            else:
                inc[u][col] = 1
                inc[v][col] = -1  # произвольная ориентация
        return inc

    def get_adjacency_list(self):
        return [lst[:] for lst in self.adj_list]

    def get_edge_list(self):
        return [e for e in self.edge_list]


def generate_random_graph(min_vertices, max_vertices, min_edges, max_edges, max_degree, is_directed=False,
                          max_in_degree=None, max_out_degree=None):
    if not is_directed:
        max_in_degree = max_out_degree = None
    else:
        if max_in_degree is None: max_in_degree = max_degree
        if max_out_degree is None: max_out_degree = max_degree
    n = random.randint(min_vertices, max_vertices)
    max_possible = n * (n - 1) if is_directed else n * (n - 1) // 2
    m_target = random.randint(min_edges, min(max_edges, max_possible))
    edges = []
    existing = set()
    deg = [0] * n if not is_directed else None
    out_deg = [0] * n if is_directed else None
    in_deg = [0] * n if is_directed else None
    attempts = 0
    max_attempts = m_target * 20 + 1000
    while len(edges) < m_target and attempts < max_attempts:
        attempts += 1
        u = random.randint(0, n - 1)
        v = random.randint(0, n - 1)
        if u == v: continue
        if is_directed:
            key = (u, v)
        else:
            key = (min(u, v), max(u, v))
            if u > v: u, v = v, u
        if key in existing: continue
        if is_directed:
            if out_deg[u] >= max_out_degree or in_deg[v] >= max_in_degree: continue
        else:
            if deg[u] >= max_degree or deg[v] >= max_degree: continue
        existing.add(key)
        if is_directed:
            edges.append((u, v))
            out_deg[u] += 1
            in_deg[v] += 1
        else:
            edges.append((u, v))
            deg[u] += 1
            deg[v] += 1
    if len(edges) < m_target:
        print(f"Warning: generated only {len(edges)} edges")
    return Graph(n, edges, is_directed)


# Поиск (BFS - очередь, DFS - итеративный стек)
def bfs_path(graph, start, goal):
    if start == goal: return [start]
    visited = [False] * graph.num_vertices
    parent = [None] * graph.num_vertices
    q = deque([start])
    visited[start] = True
    while q:
        u = q.popleft()
        if u == goal: break
        for v in graph.adj_list[u]:
            if not visited[v]:
                visited[v] = True
                parent[v] = u
                q.append(v)
    if not visited[goal]: return None
    path = []
    cur = goal
    while cur is not None:
        path.append(cur)
        cur = parent[cur]
    path.reverse()
    return path


def dfs_path(graph, start, goal):
    if start == goal: return [start]
    visited = [False] * graph.num_vertices
    parent = [None] * graph.num_vertices
    stack = [start]
    while stack:
        u = stack.pop()
        if visited[u]: continue
        visited[u] = True
        if u == goal: break
        for v in reversed(graph.adj_list[u]):
            if not visited[v]:
                if parent[v] is None:
                    parent[v] = u
                stack.append(v)
    if not visited[goal]: return None
    path = []
    cur = goal
    while cur is not None:
        path.append(cur)
        if cur == start: break
        cur = parent[cur]
    else:
        return None
    path.reverse()
    return path


# Эксперимент (10 графов с возрастающим размером)
ns, bfs_times, dfs_times = [], [], []
for i in range(10):
    n = 50 + i * 50
    m = n * 3
    max_d = min(20, n - 1)
    g = generate_random_graph(n, n, m, m, max_d, is_directed=False)
    a = random.randint(0, g.num_vertices - 1)
    b = random.randint(0, g.num_vertices - 1)
    while b == a: b = random.randint(0, g.num_vertices - 1)

    t0 = time.time()
    _ = bfs_path(g, a, b)
    t_bfs = time.time() - t0

    t0 = time.time()
    _ = dfs_path(g, a, b)
    t_dfs = time.time() - t0

    print(f"Graph {i + 1}: V={g.num_vertices}, E={len(g.edge_list)}, BFS={t_bfs:.6f}s, DFS={t_dfs:.6f}s")
    ns.append(g.num_vertices)
    bfs_times.append(t_bfs)
    dfs_times.append(t_dfs)

plt.figure(figsize=(10, 6))
plt.plot(ns, bfs_times, label='BFS', marker='o')
plt.plot(ns, dfs_times, label='DFS', marker='x')
plt.xlabel('Количество вершин')
plt.ylabel('Время (с)')
plt.title('Сравнение времени поиска пути BFS vs DFS')
plt.legend()
plt.grid(True)
plt.savefig('results_plot.png')
plt.show()