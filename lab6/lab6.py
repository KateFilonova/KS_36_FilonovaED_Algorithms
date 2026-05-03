import time
import random
import sys
import matplotlib.pyplot as plt

sys.setrecursionlimit(1000000)

# BST (Двоичное дерево поиска)

class Node:
    def __init__(self, key: int):
        self.key = key
        self.left = None
        self.right = None


class BST:
    def __init__(self):
        self.root = None

    def insert(self, key: int):
        if not self.root:
            self.root = Node(key)
            return
        self._insert_recursive(self.root, key)

    def _insert_recursive(self, node, key):
        if key <= node.key:
            if not node.left:
                node.left = Node(key)
            else:
                self._insert_recursive(node.left, key)
        else:
            if not node.right:
                node.right = Node(key)
            else:
                self._insert_recursive(node.right, key)

    def search(self, key: int):
        return self._search_recursive(self.root, key)

    def _search_recursive(self, node, key):
        if not node:
            return False
        if key == node.key:
            return True
        return self._search_recursive(node.left if key <= node.key else node.right, key)

    def delete(self, key: int):
        self.root, deleted = self._delete_recursive(self.root, key)
        return deleted

    def _delete_recursive(self, node, key):
        if not node:
            return None, False

        if key < node.key:
            node.left, deleted = self._delete_recursive(node.left, key)
        elif key > node.key:
            node.right, deleted = self._delete_recursive(node.right, key)
        else:
            if not node.left and not node.right:
                return None, True
            if not node.right:
                return node.left, True
            if not node.left:
                return node.right, True

            min_node = self._find_min(node.right)
            node.key = min_node.key
            node.right, _ = self._delete_recursive(node.right, min_node.key)
            return node, True

        return node, deleted

    def _find_min(self, node):
        while node.left:
            node = node.left
        return node


# AVL ДЕРЕВО

class AVLNode:
    def __init__(self, key):
        self.key = key
        self.left = self.right = None
        self.height = 1


class AVLTree:
    def __init__(self):
        self.root = None

    def _get_height(self, node):
        return node.height if node else 0

    def _get_balance(self, node):
        return self._get_height(node.left) - self._get_height(node.right) if node else 0

    def _update_height(self, node):
        node.height = 1 + max(self._get_height(node.left), self._get_height(node.right))

    def _rotate_right(self, y):
        x = y.left
        T2 = x.right
        x.right = y
        y.left = T2
        self._update_height(y)
        self._update_height(x)
        return x

    def _rotate_left(self, x):
        y = x.right
        T2 = y.left
        y.left = x
        x.right = T2
        self._update_height(x)
        self._update_height(y)
        return y

    def _balance(self, node):
        self._update_height(node)
        balance = self._get_balance(node)

        if balance > 1:
            if self._get_balance(node.left) >= 0:
                return self._rotate_right(node)
            else:
                node.left = self._rotate_left(node.left)
                return self._rotate_right(node)

        if balance < -1:
            if self._get_balance(node.right) <= 0:
                return self._rotate_left(node)
            else:
                node.right = self._rotate_right(node.right)
                return self._rotate_left(node)

        return node

    def insert(self, key):
        self.root = self._insert_recursive(self.root, key)

    def _insert_recursive(self, node, key):
        if not node:
            return AVLNode(key)

        if key <= node.key:
            node.left = self._insert_recursive(node.left, key)
        else:
            node.right = self._insert_recursive(node.right, key)

        return self._balance(node)

    def search(self, key):
        return self._search_recursive(self.root, key)

    def _search_recursive(self, node, key):
        if not node:
            return False
        if key == node.key:
            return True
        return self._search_recursive(node.left if key <= node.key else node.right, key)

    def delete(self, key):
        self.root, deleted = self._delete_recursive(self.root, key)
        return deleted

    def _delete_recursive(self, node, key):
        if not node:
            return None, False

        if key < node.key:
            node.left, deleted = self._delete_recursive(node.left, key)
        elif key > node.key:
            node.right, deleted = self._delete_recursive(node.right, key)
        else:
            if not node.left:
                return node.right, True
            if not node.right:
                return node.left, True

            min_node = self._find_min(node.right)
            node.key = min_node.key
            node.right, _ = self._delete_recursive(node.right, min_node.key)
            deleted = True

        node = self._balance(node)
        return node, deleted

    def _find_min(self, node):
        while node.left:
            node = node.left
        return node


# ФУНКЦИИ ЗАМЕРОВ

def measure_insert(tree, array):
    start = time.perf_counter()
    for x in array:
        tree.insert(x)
    return time.perf_counter() - start


def measure_search_tree(tree, n):
    start = time.perf_counter()
    for _ in range(1000):
        tree.search(random.randint(0, n))
    return (time.perf_counter() - start) / 1000


def measure_search_array(array, n):
    start = time.perf_counter()
    for _ in range(1000):
        random.randint(0, n) in array
    return (time.perf_counter() - start) / 1000


def measure_delete(tree, array):
    arr = array.copy()
    random.shuffle(arr)

    start = time.perf_counter()
    for i in range(1000):
        tree.delete(arr[i % len(arr)])
    return (time.perf_counter() - start) / 1000


# =============================================
# ЭКСПЕРИМЕНТ
# =============================================

sizes = []

bst_insert_rand, avl_insert_rand = [], []
bst_search_rand, avl_search_rand = [], []
array_search_rand = []
bst_delete_rand, avl_delete_rand = [], []

bst_insert_sorted, avl_insert_sorted = [], []
bst_search_sorted, avl_search_sorted = [], []
array_search_sorted = []
bst_delete_sorted, avl_delete_sorted = [], []

for i in range(10):
    n = 2 ** (10 + i)
    sizes.append(n)
    print(f"Серия {i+1}, N={n}")

    for mode in ["random", "sorted"]:
        array = [random.randint(0, n) for _ in range(n)] if mode == "random" else list(range(n))

        bst = BST()
        avl = AVLTree()

        t1 = measure_insert(bst, array)
        t2 = measure_insert(avl, array)

        s1 = measure_search_tree(bst, n)
        s2 = measure_search_tree(avl, n)
        s3 = measure_search_array(array, n)

        d1 = measure_delete(bst, array)
        d2 = measure_delete(avl, array)

        if mode == "random":
            bst_insert_rand.append(t1)
            avl_insert_rand.append(t2)
            bst_search_rand.append(s1)
            avl_search_rand.append(s2)
            array_search_rand.append(s3)
            bst_delete_rand.append(d1)
            avl_delete_rand.append(d2)
        else:
            bst_insert_sorted.append(t1)
            avl_insert_sorted.append(t2)
            bst_search_sorted.append(s1)
            avl_search_sorted.append(s2)
            array_search_sorted.append(s3)
            bst_delete_sorted.append(d1)
            avl_delete_sorted.append(d2)


# =============================================
# ГРАФИКИ
# =============================================

def plot(x, y1, y2, title):
    plt.figure()
    plt.plot(x, y1, marker='o', label="BST")
    plt.plot(x, y2, marker='o', label="AVL")
    plt.title(title)
    plt.xlabel("Количество элементов")
    plt.ylabel("Время")
    plt.legend()
    plt.grid()
    plt.show()


plot(sizes, bst_insert_rand, avl_insert_rand, "Вставка (random)")
plot(sizes, bst_insert_sorted, avl_insert_sorted, "Вставка (sorted)")

plot(sizes, bst_search_rand, avl_search_rand, "Поиск (random)")
plot(sizes, bst_search_sorted, avl_search_sorted, "Поиск (sorted)")

plt.figure()
plt.plot(sizes, array_search_rand, marker='o', label="array random")
plt.plot(sizes, array_search_sorted, marker='o', label="array sorted")
plt.title("Поиск в массиве")
plt.xlabel("Количество элементов")
plt.ylabel("Время")
plt.legend()
plt.grid()
plt.show()

plot(sizes, bst_delete_rand, avl_delete_rand, "Удаление (random)")
plot(sizes, bst_delete_sorted, avl_delete_sorted, "Удаление (sorted)")