import struct
import math
import time
import random
import string
import matplotlib.pyplot as plt
from collections import Counter


# Реализация алгоритма

def md5_manual(message):
    """
    Реализация MD5.
    Использует итеративную последовательную схему обработки блоков.
    """
    # Константы для перемешивания данных (T[i])
    T = [int(0x100000000 * abs(math.sin(i + 1))) & 0xFFFFFFFF for i in range(64)]

    # Начальные значения регистров (A, B, C, D)
    A, B, C, D = 0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476

    # Подготовка данных
    if isinstance(message, str):
        message = message.encode('utf-8')

    orig_len_bits = (len(message) * 8) & 0xFFFFFFFFFFFFFFFF
    message += b'\x80'  # Добавляем бит '1' согласно алгоритму
    while (len(message) * 8) % 512 != 448:
        message += b'\x00'
    message += struct.pack('<Q', orig_len_bits)

    # Обработка сообщения блоками по 512 бит (64 байта)
    for i in range(0, len(message), 64):
        chunk = message[i:i + 64]
        X = list(struct.unpack('<16I', chunk))

        # Сохраняем текущие значения регистров перед раундами
        a, b, c, d = A, B, C, D

        # 64 шага перемешивания (4 раунда по 16 шагов)
        for j in range(64):
            if j <= 15:
                f = (b & c) | ((~b) & d)
                g = j
                s = [7, 12, 17, 22][j % 4]
            elif j <= 31:
                f = (d & b) | ((~d) & c)
                g = (5 * j + 1) % 16
                s = [5, 9, 14, 20][j % 4]
            elif j <= 47:
                f = b ^ c ^ d
                g = (3 * j + 5) % 16
                s = [4, 11, 16, 23][j % 4]
            else:
                f = c ^ (b | (~d))
                g = (7 * j) % 16
                s = [6, 10, 15, 21][j % 4]

            # Математическая трансформация блока[cite: 1]
            temp = (a + f + T[j] + X[g]) & 0xFFFFFFFF
            # Циклический сдвиг влево
            rotated = ((temp << s) | (temp >> (32 - s))) & 0xFFFFFFFF
            # Обновление регистров
            a, d, c, b = d, c, b, (b + rotated) & 0xFFFFFFFF

        # Добавление результата к накопленным значениям
        A = (A + a) & 0xFFFFFFFF
        B = (B + b) & 0xFFFFFFFF
        C = (C + c) & 0xFFFFFFFF
        D = (D + d) & 0xFFFFFFFF

    # Формирование итогового 16-ного хеша[cite: 1]
    return '{:08x}{:08x}{:08x}{:08x}'.format(
        struct.unpack('<I', struct.pack('>I', A))[0],
        struct.unpack('<I', struct.pack('>I', B))[0],
        struct.unpack('<I', struct.pack('>I', C))[0],
        struct.unpack('<I', struct.pack('>I', D))[0]
    )


# Вспомогательные функции для тестов

def random_string(length):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


def modify_string(s, count):
    """Изменение случайных символов для проверки лавинного эффекта[cite: 1]."""
    s_list = list(s)
    indices = random.sample(range(len(s)), count)
    for idx in indices:
        s_list[idx] = random.choice(string.printable.replace(s_list[idx], ''))
    return "".join(s_list)


def max_common_sub(s1, s2):
    """Поиск длины одинаковой последовательности символов в хешах[cite: 1]."""
    n, m = len(s1), len(s2)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    res = 0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if s1[i - 1] == s2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
                res = max(res, dp[i][j])
    return res


# Запуск

def run_lab():
    # ТЕСТ 1: Лавинный эффект
    print("Запуск Теста 1: Анализ лавинного эффекта...")
    diff_counts = [1, 2, 4, 8, 16]
    max_lens_y = []
    for d in diff_counts:
        current_max = 0
        for _ in range(1000):
            s1 = random_string(128)
            s2 = modify_string(s1, d)
            h1, h2 = md5_manual(s1), md5_manual(s2)
            current_max = max(current_max, max_common_sub(h1, h2))
        max_lens_y.append(current_max)

    # ТЕСТ 2: Поиск коллизий
    print("Запуск Теста 2: Поиск коллизий...")
    collision_data = []
    for i in range(2, 7):
        N = 10 ** i
        hashes = [md5_manual(random_string(256)) for _ in range(N)]
        counts = Counter(hashes)
        total_duplicates = sum(v - 1 for v in counts.values() if v > 1)
        collision_data.append((N, total_duplicates))
        print(f"  Обработано N=10^{i}")

    # ТЕСТ 3: Скорость
    print("Запуск Теста 3: Оценка скорости...")
    lengths = [64, 128, 256, 512, 1024, 2048, 4096, 8192]
    times_y = []
    for l in lengths:
        start = time.time()
        for _ in range(1000):
            md5_manual(random_string(l))
        times_y.append((time.time() - start) / 1000)

    # Визуализация
    plt.figure(figsize=(14, 6))

    # Левый график
    plt.subplot(1, 2, 1)
    plt.plot(diff_counts, max_lens_y, marker='o', color='b')
    plt.title("Тест 1: Лавинный эффект")
    plt.xlabel("Количество отличий в строках")
    plt.ylabel("Макс. длина общей подстроки в хешах")
    plt.grid(True)

    # Правый график
    plt.subplot(1, 2, 2)
    plt.plot(lengths, times_y, marker='s', linestyle='--', color='r')
    plt.title("Тест 3: Скорость хеширования")
    plt.xlabel("Длина входной строки (символы)")
    plt.ylabel("Среднее время расчета (сек)")
    plt.grid(True)

    plt.tight_layout()
    plt.show()

    # Вывод таблицы
    print("\nРезультаты Теста 2 (Коллизии):")
    print(f"{'N генераций':<15} | {'Наличие/Кол-во коллизий'}")
    print("-" * 45)
    for n, count in collision_data:
        status = "Да" if count > 0 else "Нет"
        print(f"{n:<15} | {status} ({count})")


if __name__ == "__main__":
    run_lab()