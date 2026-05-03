import time
import random
import matplotlib.pyplot as plt
import numpy as np
import copy

# Binary Min Heap
class BinaryMinHeap:
    def __init__(self):
        # Хранение элементов кучи в массиве
        self.data = []

    def insert(self, val):
        # Добавляем элемент в конец массива
        self.data.append(val)
        # Восстанавливаем свойство кучи (всплытие вверх)
        self._sift_up(len(self.data) - 1)

    def find_min(self):
        # Минимум всегда находится в корне (индекс 0)
        return self.data[0] if self.data else None

    def delete_min(self):
        # Удаление минимального элемента
        if not self.data:
            return None
        min_val = self.data[0]
        last = self.data.pop()
        # Переносим последний элемент в корень и "просеиваем" вниз
        if self.data:
            self.data[0] = last
            self._sift_down(0)
        return min_val

    def _sift_up(self, i):
        # Всплытие элемента вверх
        while i > 0:
            p = (i - 1) // 2
            if self.data[i] < self.data[p]:
                self.data[i], self.data[p] = self.data[p], self.data[i]
                i = p
            else:
                break

    def _sift_down(self, i):
        # Просеивание элемента вниз
        n = len(self.data)
        while True:
            l, r = 2 * i + 1, 2 * i + 2
            smallest = i

            if l < n and self.data[l] < self.data[smallest]:
                smallest = l
            if r < n and self.data[r] < self.data[smallest]:
                smallest = r

            if smallest != i:
                self.data[i], self.data[smallest] = self.data[smallest], self.data[i]
                i = smallest
            else:
                break

    def copy(self):
        # Создание копии кучи
        new_heap = BinaryMinHeap()
        new_heap.data = self.data.copy()
        return new_heap


# Binomial Heap
class BinomialNode:
    def __init__(self, key):
        # Ключ узла
        self.key = key
        # Степень дерева
        self.degree = 0
        # Ссылки на потомков и братьев
        self.child = None
        self.sibling = None


class BinomialMinHeap:
    def __init__(self):
        # Список корней биномиальных деревьев
        self.trees = []

    def insert(self, key):
        # Вставка реализуется как слияние с кучей из одного элемента
        new_heap = BinomialMinHeap()
        new_heap.trees = [BinomialNode(key)]
        self.trees = self._merge(self.trees, new_heap.trees)

    def find_min(self):
        # Поиск минимального корня
        if not self.trees:
            return None
        return min(self.trees, key=lambda x: x.key).key

    def delete_min(self):
        # Удаление минимального элемента
        if not self.trees:
            return None

        # Находим дерево с минимальным корнем
        min_node = min(self.trees, key=lambda x: x.key)
        self.trees.remove(min_node)

        # Дети удаленного узла становятся отдельной кучей
        child = min_node.child
        children = []
        while child:
            next_node = child.sibling
            child.sibling = None
            children.insert(0, child)
            child = next_node

        # Сливаем обратно
        self.trees = self._merge(self.trees, children)
        return min_node.key

    def _merge(self, h1, h2):
        # Слияние двух куч
        merged = sorted(h1 + h2, key=lambda x: x.degree)
        if not merged:
            return []

        i = 0
        while i < len(merged) - 1:
            if merged[i].degree != merged[i + 1].degree:
                i += 1
            else:
                a = merged[i]
                b = merged[i + 1]

                # Меньший ключ становится корнем
                if a.key > b.key:
                    a, b = b, a

                # Объединяем деревья
                b.sibling = a.child
                a.child = b
                a.degree += 1

                merged.pop(i + 1)
                merged[i] = a
        return merged

    def copy(self):
        # Глубокое копирование
        return copy.deepcopy(self)


# Результаты
def benchmark_heap(heap_class, heap_name, N_values):
    results = {'find': {'avg': [], 'max': []},
               'delete': {'avg': [], 'max': []},
               'insert': {'avg': [], 'max': []}}

    print(f"\n--- {heap_name} ---")

    for N in N_values:
        print(f"N = {N:,}")

        # Генерация случайных данных
        data = random.sample(range(N * 2), N)
        heap = heap_class()

        # Заполнение кучи
        for v in data:
            heap.insert(v)

        # Создаем копии
        heap_find = heap.copy()
        heap_delete = heap.copy()
        heap_insert = heap.copy()

        times = {'find': [], 'delete': [], 'insert': []}

        # 1000 операций поиска минимума
        for _ in range(1000):
            t0 = time.perf_counter()
            heap_find.find_min()
            times['find'].append(time.perf_counter() - t0)

        # 1000 операций удаления
        for _ in range(1000):
            t0 = time.perf_counter()
            heap_delete.delete_min()
            times['delete'].append(time.perf_counter() - t0)

        # 1000 операций вставки
        for _ in range(1000):
            t0 = time.perf_counter()
            heap_insert.insert(random.randint(N * 2, N * 3))
            times['insert'].append(time.perf_counter() - t0)

        # Считаем среднее и максимальное время
        for op in times:
            results[op]['avg'].append(np.mean(times[op]))
            results[op]['max'].append(np.max(times[op]))

    # Вывод результатов в виде таблицы
    print(f"Результаты для {heap_name}:")
    header = f"{'N':>10} | {'Op':>10} | {'Avg time':>15} | {'Max time':>15}"
    print(header)
    print('-' * len(header))

    for i, N in enumerate(N_values):
        for op in ['find', 'delete', 'insert']:
            avg_val = results[op]['avg'][i]
            max_val = results[op]['max'][i]
            print(f"{N:>10} | {op:>10} | {avg_val:>15.8e} | {max_val:>15.8e}")
        print('-' * len(header))

    return results


# Графики
def plot_results(bin_res, binom_res, N_values):
    ops = ['find', 'delete', 'insert']
    titles = ['Find Min', 'Delete Min', 'Insert']

    fig, axes = plt.subplots(1, 3, figsize=(18, 5))

    for i, op in enumerate(ops):
        ax = axes[i]
        ax.plot(N_values, bin_res[op]['avg'], 'o-', label='Binary avg')
        ax.plot(N_values, bin_res[op]['max'], 's--', label='Binary max')
        ax.plot(N_values, binom_res[op]['avg'], '^-', label='Binomial avg')
        ax.plot(N_values, binom_res[op]['max'], 'v--', label='Binomial max')

        ax.set_xscale('log')
        ax.set_title(titles[i])
        ax.set_xlabel('N')
        ax.set_ylabel('Time (sec)')
        ax.legend()
        ax.grid()

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    N_vals = [10**i for i in range(3, 8)]

    bin_res = benchmark_heap(BinaryMinHeap, "Binary Heap", N_vals)
    binom_res = benchmark_heap(BinomialMinHeap, "Binomial Heap", N_vals)

    plot_results(bin_res, binom_res, N_vals)
