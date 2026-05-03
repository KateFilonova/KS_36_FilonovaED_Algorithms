import random
import time
import matplotlib.pyplot as plt
import os

print("Лабораторная работа №7 Декартово дерево (Treap)/AVL\n")


# Декартово дерево (TREAP)
class Treap:
    class Node:
        def __init__(self, key):
            self.key = key
            self.priority = random.randint(0, 10 ** 9)
            self.left = None
            self.right = None

    def __init__(self):
        self.root = None

    # Split: делит дерево на L (< key) и R (>= key)
    def _split(self, node, key):
        if not node:
            return None, None
        if node.key < key:
            left, right = self._split(node.right, key)
            node.right = left
            return node, right
        else:
            left, right = self._split(node.left, key)
            node.left = right
            return left, node

    # Merge: объединяет два дерева
    def _merge(self, left, right):
        if not left: return right
        if not right: return left
        if left.priority > right.priority:
            left.right = self._merge(left.right, right)
            return left
        else:
            right.left = self._merge(left, right.left)
            return right

    def insert(self, key):
        if self.search(key):
            return
        new_node = self.Node(key)
        L, R = self._split(self.root, key)
        self.root = self._merge(self._merge(L, new_node), R)

    def remove(self, key):
        L, MR = self._split(self.root, key)
        M, R = self._split(MR, key + 1)
        self.root = self._merge(L, R)

    def search(self, key):
        node = self.root
        while node:
            if key == node.key:
                return True
            node = node.left if key < node.key else node.right
        return False

    def get_max_height(self):
        return self._get_max_height(self.root)

    def _get_max_height(self, node):
        if not node:
            return 0
        return 1 + max(self._get_max_height(node.left), self._get_max_height(node.right))

    # Сбор всех глубин листьев (только для последней серии)
    def collect_all_leaf_depths(self):
        depths = []
        self._collect_leaf_depths(self.root, 0, depths)
        return depths

    def _collect_leaf_depths(self, node, depth, depths):
        if not node:
            return
        if not node.left and not node.right:  # лист
            depths.append(depth)
            return
        self._collect_leaf_depths(node.left, depth + 1, depths)
        self._collect_leaf_depths(node.right, depth + 1, depths)


# AVL ДЕРЕВО
class AVL:
    class Node:
        def __init__(self, key):
            self.key = key
            self.height = 1
            self.left = None
            self.right = None

    def __init__(self):
        self.root = None

    def get_height(self, node):
        return node.height if node else 0

    def get_balance(self, node):
        return self.get_height(node.left) - self.get_height(node.right) if node else 0

    def update_height(self, node):
        if node:
            node.height = 1 + max(self.get_height(node.left), self.get_height(node.right))

    def right_rotate(self, y):
        x = y.left
        T2 = x.right
        x.right = y
        y.left = T2
        self.update_height(y)
        self.update_height(x)
        return x

    def left_rotate(self, x):
        y = x.right
        T2 = y.left
        y.left = x
        x.right = T2
        self.update_height(x)
        self.update_height(y)
        return y

    def balance(self, node):
        self.update_height(node)
        bal = self.get_balance(node)
        if bal > 1 and self.get_balance(node.left) >= 0:
            return self.right_rotate(node)
        if bal > 1 and self.get_balance(node.left) < 0:
            node.left = self.left_rotate(node.left)
            return self.right_rotate(node)
        if bal < -1 and self.get_balance(node.right) <= 0:
            return self.left_rotate(node)
        if bal < -1 and self.get_balance(node.right) > 0:
            node.right = self.right_rotate(node.right)
            return self.left_rotate(node)
        return node

    def insert(self, key):
        self.root = self._insert_rec(self.root, key)

    def _insert_rec(self, node, key):
        if not node:
            return self.Node(key)
        if key < node.key:
            node.left = self._insert_rec(node.left, key)
        elif key > node.key:
            node.right = self._insert_rec(node.right, key)
        else:
            return node
        return self.balance(node)

    def search(self, key):
        return self._search_rec(self.root, key)

    def _search_rec(self, node, key):
        if not node:
            return False
        if key == node.key:
            return True
        return self._search_rec(node.left, key) if key < node.key else self._search_rec(node.right, key)

    def remove(self, key):
        self.root = self._remove_rec(self.root, key)

    def _remove_rec(self, node, key):
        if not node:
            return None
        if key < node.key:
            node.left = self._remove_rec(node.left, key)
        elif key > node.key:
            node.right = self._remove_rec(node.right, key)
        else:
            if not node.left or not node.right:
                return node.left if node.left else node.right
            temp = self._min_value_node(node.right)
            node.key = temp.key
            node.right = self._remove_rec(node.right, temp.key)
        return self.balance(node) if node else None

    def _min_value_node(self, node):
        while node and node.left:
            node = node.left
        return node

    def get_max_height(self):
        return self._get_max_height(self.root)

    def _get_max_height(self, node):
        if not node:
            return 0
        return 1 + max(self._get_max_height(node.left), self._get_max_height(node.right))

    def collect_all_leaf_depths(self):
        depths = []
        self._collect_leaf_depths(self.root, 0, depths)
        return depths

    def _collect_leaf_depths(self, node, depth, depths):
        if not node:
            return
        if not node.left and not node.right:
            depths.append(depth)
            return
        self._collect_leaf_depths(node.left, depth + 1, depths)
        self._collect_leaf_depths(node.right, depth + 1, depths)


if __name__ == "__main__":
    results = []
    max_height_treap = []  # для гистограммы максимальной высоты
    max_height_avl = []
    leaf_depths_treap = []  # все глубины листьев Treap (только серия 8)
    leaf_depths_avl = []  # все глубины листьев AVL (только серия 8)

    for series in range(9):
        N = 1 << (10 + series)
        print(f"Выполняется серия {series} | N = {N:,} ...")

        sum_ins_t = sum_ins_a = 0.0
        sum_del_t = sum_del_a = 0.0
        sum_srch_t = sum_srch_a = 0.0
        sum_h_t = sum_h_a = 0.0

        for c in range(50):
            data = list(range(N))
            random.shuffle(data)

            treap = Treap()
            avl = AVL()

            for v in data:
                treap.insert(v)
                avl.insert(v)

            h_t = treap.get_max_height()
            h_a = avl.get_max_height()
            sum_h_t += h_t
            sum_h_a += h_a

            # Сбор данных только для последней серии (N=262144)
            if series == 8:
                max_height_treap.append(h_t)
                max_height_avl.append(h_a)
                leaf_depths_treap.extend(treap.collect_all_leaf_depths())
                leaf_depths_avl.extend(avl.collect_all_leaf_depths())

            # 1000 вставок
            t1 = time.perf_counter()
            for _ in range(1000):
                treap.insert(random.randint(1000000000, 2000000000))
            sum_ins_t += time.perf_counter() - t1

            t1 = time.perf_counter()
            for _ in range(1000):
                avl.insert(random.randint(1000000000, 2000000000))
            sum_ins_a += time.perf_counter() - t1

            # 1000 удалений
            t1 = time.perf_counter()
            for _ in range(1000):
                treap.remove(random.randint(0, 1000000000))
            sum_del_t += time.perf_counter() - t1

            t1 = time.perf_counter()
            for _ in range(1000):
                avl.remove(random.randint(0, 1000000000))
            sum_del_a += time.perf_counter() - t1

            # 1000 поисков
            t1 = time.perf_counter()
            for _ in range(1000):
                treap.search(random.randint(0, 1000000000))
            sum_srch_t += time.perf_counter() - t1

            t1 = time.perf_counter()
            for _ in range(1000):
                avl.search(random.randint(0, 1000000000))
            sum_srch_a += time.perf_counter() - t1

        # Сохраняем средние значения
        results.append((
            N,
            sum_ins_t / 50,
            sum_ins_a / 50,
            sum_del_t / 50,
            sum_del_a / 50,
            sum_srch_t / 50,
            sum_srch_a / 50,
            sum_h_t / 50,
            sum_h_a / 50
        ))

        print(f"  Готово. Высота Treap: {sum_h_t / 50:.2f} | AVL: {sum_h_a / 50:.2f}")

    print(" Результаты экспериментов (время на 1000 операций)")
    print(f"{'Серия':<6} {'N':<9} {'Вставка Treap':<14} {'Вставка AVL':<14} {'Удаление Treap':<15} "
          f"{'Удаление AVL':<14} {'Поиск Treap':<14} {'Поиск AVL':<14} {'Высота Treap':<12} {'Высота AVL':<10}")

    for i, (N, it, ia, dt, da, st, sa, ht, ha) in enumerate(results):
        print(f"{i:<6} {N:<9,} {it:.6f}     {ia:.6f}     {dt:.6f}      {da:.6f}      "
              f"{st:.6f}      {sa:.6f}      {ht:.2f}        {ha:.2f}")

    print("\nПостроение графиков...")

    os.makedirs("graphs_lab7", exist_ok=True)

    N_values = [r[0] for r in results]
    ins_t = [r[1] for r in results]
    ins_a = [r[2] for r in results]
    del_t = [r[3] for r in results]
    del_a = [r[4] for r in results]
    srch_t = [r[5] for r in results]
    srch_a = [r[6] for r in results]
    h_t = [r[7] for r in results]
    h_a = [r[8] for r in results]


    def plot_line(x, y1, y2, title, ylabel, filename):
        plt.figure(figsize=(11, 6))
        plt.plot(x, y1, 'o-', label='Treap', linewidth=2.5, markersize=6)
        plt.plot(x, y2, 's-', label='AVL', linewidth=2.5, markersize=6)
        plt.title(title, fontsize=14)
        plt.xlabel('Количество элементов N', fontsize=12)
        plt.ylabel(ylabel, fontsize=12)
        plt.xscale('log', base=2)
        plt.grid(True, linestyle='--', alpha=0.7)
        plt.legend(fontsize=11)
        plt.savefig(f'graphs_lab7/{filename}', dpi=300, bbox_inches='tight')
        plt.close()


    plot_line(N_values, ins_t, ins_a, 'Время вставки (1000 операций)', 'Время (секунды)', '01_insert.png')
    plot_line(N_values, del_t, del_a, 'Время удаления (1000 операций)', 'Время (секунды)', '02_delete.png')
    plot_line(N_values, srch_t, srch_a, 'Время поиска (1000 операций)', 'Время (секунды)', '03_search.png')
    plot_line(N_values, h_t, h_a, 'Максимальная высота деревьев', 'Высота', '04_max_height.png')

    # Гистограмма максимальной высоты
    plt.figure(figsize=(11, 6))
    plt.hist(max_height_treap, bins=range(40, 55), alpha=0.85, label='Treap', color='royalblue', edgecolor='black')
    plt.hist(max_height_avl, bins=range(20, 24), alpha=0.85, label='AVL', color='darkorange', edgecolor='black')
    plt.title('Распределение максимальной высоты (N = 262144, 50 повторений)', fontsize=14)
    plt.xlabel('Максимальная высота')
    plt.ylabel('Количество экспериментов')
    plt.legend()
    plt.grid(True, alpha=0.5)
    plt.savefig('graphs_lab7/05_max_height_hist.png', dpi=300, bbox_inches='tight')
    plt.close()

    # Гистограмма глубин листьев (исправленная версия)
    plt.figure(figsize=(11, 6))
    plt.hist(leaf_depths_treap, bins=50, alpha=0.8, label='Treap', color='royalblue', edgecolor='black', density=False)
    plt.hist(leaf_depths_avl, bins=50, alpha=0.8, label='AVL', color='darkorange', edgecolor='black', density=False)
    plt.title('Распределение глубин листьев (N = 262144)', fontsize=14)
    plt.xlabel('Глубина листа')
    plt.ylabel('Количество листьев')
    plt.legend()
    plt.grid(True, alpha=0.5)
    plt.savefig('graphs_lab7/06_leaf_depths_hist.png', dpi=300, bbox_inches='tight')
    plt.close()

    print("\n Работа завершена!")
    print(f"   Собрано листьев Treap: {len(leaf_depths_treap):,}")
    print(f"   Собрано листьев AVL:   {len(leaf_depths_avl):,}")
