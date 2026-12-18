import random
import sys


def find_pairs(d):
    """
    Возвращает список кортежей (k1, k2) — всех пар различных ключей словаря d,
    списки значений которых имеют хотя бы один общий элемент.

    Каждая пара встречается один раз (пары (1, 3) и (3, 1) не дублируются);
    ключи в паре идут в том порядке, в котором они расположены в словаре,
    пары упорядочены по позициям ключей. Ключ не образует пару сам с собой.

    Значения в списках должны быть хешируемыми (числа, строки, кортежи...).
    Повторы внутри одного списка на результат не влияют.
    """
    keys = list(d)

    # Обратный индекс: значение -> позиции ключей, у которых оно есть.
    index = {}
    for pos, key in enumerate(keys):
        for value in set(d[key]):          # set убирает повторы в списке
            index.setdefault(value, []).append(pos)

    # Все пары позиций ключей, делящих хотя бы одно значение.
    found = set()
    for positions in index.values():       # positions уже по возрастанию
        for i in range(len(positions)):
            for j in range(i + 1, len(positions)):
                found.add((positions[i], positions[j]))

    return [(keys[i], keys[j]) for i, j in sorted(found)]


# ---------------------------------------------------------------------------
# Проверка и запуск
# ---------------------------------------------------------------------------

def _brute_force(d):
    """Простой перебор всех пар — для сверки результатов в тестах."""
    keys = list(d)
    result = set()
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            if set(d[keys[i]]) & set(d[keys[j]]):
                result.add(frozenset((keys[i], keys[j])))
    return result


def _as_set(pairs):
    return set(frozenset(p) for p in pairs)


def run_tests():
    ok = True

    # (описание, словарь, ожидаемое множество пар)
    cases = [
        ("пример из условия",
         {1: [5, 6], 2: [7, 8], 3: [6, 8]},
         {frozenset((1, 3)), frozenset((2, 3))}),
        ("пустой словарь", {}, set()),
        ("один ключ", {1: [1, 2]}, set()),
        ("пустые списки", {1: [], 2: [], 3: [1]}, set()),
        ("нет общих", {1: [1], 2: [2], 3: [3]}, set()),
        ("все с общим элементом", {1: [0], 2: [0], 3: [0]},
         {frozenset((1, 2)), frozenset((1, 3)), frozenset((2, 3))}),
        ("повторы в списках", {1: [4, 4, 4], 2: [4], 3: [5, 5]},
         {frozenset((1, 2))}),
        ("строковые ключи", {"a": [1, 2], "b": [2], "c": [3]},
         {frozenset(("a", "b"))}),
        ("значения-кортежи и строки",
         {1: [(1, 2), "x"], 2: ["x"], 3: [(1, 2)], 4: ["y"]},
         {frozenset((1, 2)), frozenset((1, 3))}),
        ("общие пары через разные значения",
         {1: [1, 2], 2: [1, 2]},
         {frozenset((1, 2))}),  # пара не должна дублироваться
    ]
    for name, d, expected in cases:
        res = find_pairs(d)
        passed = _as_set(res) == expected and len(res) == len(expected)
        ok = ok and passed
        print("OK  " if passed else "FAIL", "%-34s -> %s" % (name, res))

    # Случайные тесты: сравнение с перебором.
    rnd = random.Random(12345)
    random_ok = True
    for _ in range(500):
        n_keys = rnd.randint(0, 12)
        d = {k: [rnd.randint(0, 15) for _ in range(rnd.randint(0, 5))]
             for k in range(n_keys)}
        res = find_pairs(d)
        if _as_set(res) != _brute_force(d) or len(res) != len(_as_set(res)):
            random_ok = False
            print("FAIL случайный тест:", d, res)
            break
    print("OK   500 случайных тестов совпали с перебором" if random_ok
          else "FAIL случайные тесты")
    ok = ok and random_ok

    print("\nВсе тесты пройдены." if ok else "\nЕсть ошибки!")
    return ok


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        sys.exit(0 if run_tests() else 1)

    d = {1: [5, 6], 2: [7, 8], 3: [6, 8]}
    print("Словарь:", d)
    print("Пары ключей с общим элементом:", find_pairs(d))


if __name__ == "__main__":
    main()
