import time
import random
import numpy as np
import matplotlib.pyplot as plt
from collections import defaultdict
import json

def bubble_sort_with_metrics(arr):
    """Оптимизированная сортировка пузырьком с подсчётом проходов и обменов"""
    n = len(arr)
    swaps = 0
    passes = 0

    for i in range(n - 1):
        passes += 1
        swapped = False
        for j in range(n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swaps += 1
                swapped = True
        if not swapped:  # ранний выход - лучший случай
            break
    return swaps, passes


# НАСТРОЙКИ
sizes = [1000, 2000, 4000, 8000, 16000, 32000, 64000, 128000]
num_runs_per_size = 20

data = defaultdict(list)  # size → список кортежей (time, swaps, passes)

print("Запуск тестов...\n")

for size in sizes:
    print(f"Размер массива: {size:6d}  ", end="")
    times = []
    swaps_list = []
    passes_list = []

    for run in range(num_runs_per_size):
        # Генерация массива
        arr = [random.uniform(-1.0, 1.0) for _ in range(size)]

        start = time.perf_counter()
        swaps, passes = bubble_sort_with_metrics(arr)
        elapsed = time.perf_counter() - start

        times.append(elapsed)
        swaps_list.append(swaps)
        passes_list.append(passes)

        data[size].append((elapsed, swaps, passes))

    print(f"готово (ср. время: {np.mean(times):.4f} сек)")

# АНАЛИЗ
best_times = []
worst_times = []
avg_times = []
avg_swaps = []
avg_passes = []

for size in sizes:
    t = [x[0] for x in data[size]]
    s = [x[1] for x in data[size]]
    p = [x[2] for x in data[size]]

    best_times.append(min(t))
    worst_times.append(max(t))
    avg_times.append(np.mean(t))
    avg_swaps.append(np.mean(s))
    avg_passes.append(np.mean(p))

# Подбор константы c для O(c·N²) — чтобы график был выше худшего случая
max_worst = max(worst_times)
max_n = max(sizes)
c = (max_worst / (max_n ** 2)) * 1.8  # подбираем так, чтобы было заметно выше

o_n2 = [c * n ** 2 for n in sizes]

# ПОСТРОЕНИЕ ГРАФИКОВ

plt.style.use('seaborn-v0_8')

# График 1: Худший случай + O(c N²)
plt.figure(figsize=(10, 6))
plt.plot(sizes, worst_times, 'o-', label='Худшее время', linewidth=2)
plt.plot(sizes, o_n2, '--', label=f'O({c:.1e} · N²)', linewidth=2)
plt.xlabel('Размер массива N')
plt.ylabel('Время, секунды')
plt.title('Худшее время выполнения и асимптотика O(N²)')
plt.legend()
plt.grid(True)
plt.savefig('graph1_worst_O.png', dpi=300, bbox_inches='tight')
plt.close()

# График 2: Лучший, средний, худший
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

# График 3: Среднее количество обменов
plt.figure(figsize=(10, 6))
plt.plot(sizes, avg_swaps, 'o-', color='purple')
plt.xlabel('Размер массива N')
plt.ylabel('Количество обменов')
plt.title('Среднее количество операций обмена')
plt.grid(True)
plt.savefig('graph3_swaps.png', dpi=300, bbox_inches='tight')
plt.close()

# График 4: Среднее количество проходов
plt.figure(figsize=(10, 6))
plt.plot(sizes, avg_passes, 'o-', color='green')
plt.xlabel('Размер массива N')
plt.ylabel('Количество проходов')
plt.title('Среднее количество проходов по массиву')
plt.grid(True)
plt.savefig('graph4_passes.png', dpi=300, bbox_inches='tight')
plt.close()

# Сохранение сырых данных
with open('raw_data.json', 'w') as f:
    json.dump({str(k): v for k, v in data.items()}, f, indent=2)

print("\nВсё готово! Графики сохранены в папке с программой.")