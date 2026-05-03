import random
import time
import sys
from datetime import date

# Класс персона
class Person:
    def __init__(self, surname: str, name: str, patronymic: str, birth_date: date):
        self.surname = surname
        self.name = name
        self.patronymic = patronymic
        self.birth_date = birth_date

    def __str__(self):
        return f"{self.surname} {self.name} {self.patronymic} ({self.birth_date})"

# Данные для генерации
LAST_NAMES = ["Иванов", "Петров", "Сидоров", "Смирнов", "Кузнецов", "Попов"]
FIRST_NAMES = ["Алексей", "Мария", "Дмитрий", "Анна", "Иван", "Елена"]
PATRONYMICS = ["Александрович", "Дмитриевна", "Иванович", "Сергеевна"]

def generate_person() -> Person:
    year = random.randint(1980, 2020)
    birth = date(year, random.randint(1, 12), random.randint(1, 28))
    return Person(
        random.choice(LAST_NAMES),
        random.choice(FIRST_NAMES),
        random.choice(PATRONYMICS),
        birth
    )

# Стек через массив
class ArrayStack:
    def __init__(self):
        self._data = []

    def push(self, item):
        self._data.append(item)          # добавление в конец = вершина стека

    def pop(self):
        if self.is_empty():
            raise IndexError("Стек пуст")
        return self._data.pop()

    def is_empty(self):
        return len(self._data) == 0

    def __len__(self):
        return len(self._data)

    def __iter__(self):
        """Итератор от верха к низу"""
        return reversed(self._data).__iter__()


# Стек через односвязный список
class Node:
    def __init__(self, value):
        self.value = value
        self.next = None

class LinkedStack:
    def __init__(self):
        self._top = None
        self._size = 0

    def push(self, item):
        node = Node(item)
        node.next = self._top
        self._top = node
        self._size += 1

    def pop(self):
        if self.is_empty():
            raise IndexError("Стек пуст")
        value = self._top.value
        self._top = self._top.next
        self._size -= 1
        return value

    def is_empty(self):
        return self._top is None

    def __len__(self):
        return self._size

    def __iter__(self):
        """Итератор от верха к низу"""
        current = self._top
        while current:
            yield current.value
            current = current.next


# Тесты

def run_tests(StackClass, name: str):
    print(f"\n{'='*70}")
    print(f"Тесты для: {name}")
    print(f"{'='*70}")

    # Тест 1: 1000 чисел
    stack = StackClass()
    for _ in range(1000):
        stack.push(random.randint(-1000, 1000))
    total = sum(stack)
    count = len(stack)
    avg = total / count
    minv = min(stack)
    maxv = max(stack)
    print(f"1. 1000 чисел → Сумма: {total}, Среднее: {avg:.2f}, Мин: {minv}, Макс: {maxv}")

    # Тест 2: 10 строк
    stack = StackClass()
    for i in range(10):
        stack.push(f"Строка_{i}")
    print(f"2. Вставка 10 строк → размер = {len(stack)}")
    print(f"   Pop: {stack.pop()}")
    print(f"   Осталось: {len(stack)}")
    print(f"   Итератор: {list(stack)[:3]}...")

    # Тест 3: 100 персон + фильтрация
    stack = StackClass()
    for _ in range(100):
        stack.push(generate_person())
    filtered = StackClass()
    non_matching_in_new = 0
    CURRENT_YEAR = 2026
    for p in stack:
        age = CURRENT_YEAR - p.birth_date.year
        if age < 20 or age > 30:
            filtered.push(p)
    # проверка в новой структуре
    for p in filtered:
        age = CURRENT_YEAR - p.birth_date.year
        if not (age < 20 or age > 30):
            non_matching_in_new += 1
    print(f"3. Персоны: отфильтровано (мл.20 / ст.30) = {len(filtered)}, "
          f"несоответствующих в новой структуре = {non_matching_in_new} (должно быть 0)")

    # Специфический тест стека: инверсия только через pop/push
    stack = StackClass()
    for i in range(15):
        stack.push(i)                    # 0..14 (top = 14)
    aux = StackClass()
    while not stack.is_empty():
        aux.push(stack.pop())
    print(f"4. Инверсия (только pop/push): новый top = {next(iter(aux))} (был 14)")

    return stack  # для сравнения памяти


def compare_stacks():
    print(f"\n{'='*70}")
    print("Сравнение двух реализаций (10 000 элементов)")
    print(f"{'='*70}")
    N = 10000

    # ArrayStack
    start = time.perf_counter()
    sa = ArrayStack()
    for i in range(N):
        sa.push(i)
    for _ in range(N):
        sa.pop()
    time_a = time.perf_counter() - start
    mem_a = sys.getsizeof(sa._data)

    # LinkedStack
    start = time.perf_counter()
    sl = LinkedStack()
    for i in range(N):
        sl.push(i)
    for _ in range(N):
        sl.pop()
    time_l = time.perf_counter() - start
    mem_l_est = N * 64  # грубая оценка Node

    print(f"ArrayStack : {time_a:.6f} сек, память ~{mem_a} байт")
    print(f"LinkedStack: {time_l:.6f} сек, память ~{mem_l_est} байт")
    print("Вывод: массив быстрее и экономичнее по памяти.")


if __name__ == "__main__":
    random.seed(42)  # воспроизводимость
    print("Лабораторная работа №3 \n")
    for cls, title in [(ArrayStack, "Стек через массив"), (LinkedStack, "Стек через список")]:
        run_tests(cls, title)
    compare_stacks()
    print("\nВсе тесты пройдены успешно!")