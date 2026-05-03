import time
import random
import numpy as np
import matplotlib.pyplot as plt
from collections import defaultdict
import json
import math


class Metrics:
    def __init__(self):
        self.total_heapify_calls = 0
        self.internal_heapify_calls = 0
        self.max_depth = 0


def heapify(arr, n, i, metrics, depth=0):
    metrics.total_heapify_calls += 1
    if depth > metrics.max_depth:
        metrics.max_depth = depth

    largest = i
    l = 2 * i + 1
    r = 2 * i + 2

    if l < n and arr[l] > arr[largest]:
        largest = l
    if r < n and arr[r] > arr[largest]:
        largest = r

    if largest != i:
        arr[i], arr[largest] = arr[largest], arr[i]
        metrics.internal_heapify_calls += 1
        heapify(arr, n, largest, metrics, depth + 1)


def heap_sort_with_metrics(arr):
    n = len(arr)
    metrics = Metrics()

    # Построение кучи
    for i in range(n // 2 - 1, -1, -1):
        heapify(arr, n, i, metrics)

    # Извлечение элементов
    for i in range(n - 1, 0, -1):
        arr[0], arr[i] = arr[i], arr[0]
        heapify(arr, i, 0, metrics)

    return metrics


# Настройки
sizes = [1000, 2000, 4000, 8000, 16000, 32000, 64000, 128000]
num_runs_per_size = 20

data = defaultdict(list)  # size → список кортежей (time, total_calls, internal_calls, max_depth)

print("Запуск тестов...\n")

for size in sizes:
    print(f"Размер массива: {size:6d} ", end="")
    times = []
    total_calls_list = []
    internal_calls_list = []
    depths_list = []

    for run in range(num_runs_per_size):
        # Генерация массива
        arr = [random.uniform(-1.0, 1.0) for _ in range(size)]

        start = time.perf_counter()
        metrics = heap_sort_with_metrics(arr)
        elapsed = time.perf_counter() - start

        times.append(elapsed)
        total_calls_list.append(metrics.total_heapify_calls)
        internal_calls_list.append(metrics.internal_heapify_calls)
        depths_list.append(metrics.max_depth)

        data[size].append((elapsed, metrics.total_heapify_calls, metrics.internal_heapify_calls, metrics.max_depth))

    print(f"готово (ср. время: {np.mean(times):.4f} сек)")

# Анализ
best_times = []
worst_times = []
avg_times = []
avg_total_calls = []
avg_internal_calls = []
avg_percent_internal = []
best_depths = []
worst_depths = []
avg_depths = []

for size in sizes:
    t = [x[0] for x in data[size]]
    total_c = [x[1] for x in data[size]]
    internal_c = [x[2] for x in data[size]]
    d = [x[3] for x in data[size]]

    best_times.append(min(t))
    worst_times.append(max(t))
    avg_times.append(np.mean(t))

    avg_total = np.mean(total_c)
    avg_internal = np.mean(internal_c)
    avg_total_calls.append(avg_total)
    avg_internal_calls.append(avg_internal)
    avg_percent_internal.append((avg_internal / avg_total * 100) if avg_total > 0 else 0)

    best_depths.append(min(d))
    worst_depths.append(max(d))
    avg_depths.append(np.mean(d))

# Подбор константы c для O(c · n log n) - чтобы график был выше худшего случая
max_worst = max(worst_times)
max_n = max(sizes)
log_max_n = math.log2(max_n) if max_n > 0 else 1
c = (max_worst / (max_n * log_max_n)) * 1.2  # подбираем так, чтобы было заметно выше

o_nlogn = [c * n * math.log2(n) if n > 1 else 0 for n in sizes]

# Построение графиков

plt.style.use('seaborn-v0_8')

# График 1: Худший случай + O(c n log n)
plt.figure(figsize=(10, 6))
plt.plot(sizes, worst_times, 'o-', label='Худшее время', linewidth=2)
plt.plot(sizes, o_nlogn, '--', label=f'O({c:.1e} · n log n)', linewidth=2)
plt.xlabel('Размер массива N')
plt.ylabel('Время, секунды')
plt.title('Худшее время выполнения и асимптотика O(n log n)')
plt.legend()
plt.grid(True)
plt.savefig('graph1_worst_O.png', dpi=300, bbox_inches='tight')
plt.close()

# График 2: Лучший, средний, худший времена
plt.figure(figsize=(10, 6))
plt.plot(sizes, best_times, 'o-', label='Лучший случай')
plt.plot(sizes, avg_times, 's-', label='Средний случай')
plt.plot(sizes, worst_times, '^-', label='Худший случай')
plt.xlabel('Размер массива N')
plt.ylabel('Время, секунды')
plt.title('Сравнение лучшего, среднего и худшего времени')
plt.legend()
plt.grid(True)
plt.savefig('graph2_cases.png', dpi=300, bbox_inches='tight')
plt.close()

# График 3: Средняя, лучшая, худшая глубины рекурсии
plt.figure(figsize=(10, 6))
plt.plot(sizes, best_depths, 'o-', label='Лучшая глубина')
plt.plot(sizes, avg_depths, 's-', label='Средняя глубина')
plt.plot(sizes, worst_depths, '^-', label='Худшая глубина')
plt.xlabel('Размер массива N')
plt.ylabel('Глубина рекурсии')
plt.title('Сравнение средней, лучшей и худшей глубины рекурсии')
plt.legend()
plt.grid(True)
plt.savefig('graph3_depths.png', dpi=300, bbox_inches='tight')
plt.close()

# График 4: Среднее количество вызовов heapify и внутренних
plt.figure(figsize=(10, 6))
plt.plot(sizes, avg_total_calls, 'o-', label='Общее количество вызовов heapify', color='blue')
plt.plot(sizes, avg_internal_calls, 's-', label='Количество внутренних вызовов', color='red')
plt.xlabel('Размер массива N')
plt.ylabel('Количество вызовов')
plt.title('Среднее количество вызовов функции построения кучи')
plt.legend()
plt.grid(True)
plt.savefig('graph4_calls.png', dpi=300, bbox_inches='tight')
plt.close()

# График 5: Среднее процентное соотношение внутренних вызовов
plt.figure(figsize=(10, 6))
plt.plot(sizes, avg_percent_internal, 'o-', color='green')
plt.xlabel('Размер массива N')
plt.ylabel('Процент (%)')
plt.title('Среднее процентное соотношение внутренних вызовов к общим')
plt.grid(True)
plt.savefig('graph5_percent.png', dpi=300, bbox_inches='tight')
plt.close()

# Сохранение сырых данных
with open('raw_data.json', 'w') as f:
    json.dump({str(k): v for k, v in data.items()}, f, indent=2)

print("\nГрафики сохранены в папке с программой.")