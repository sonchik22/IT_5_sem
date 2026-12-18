
import math
import sys

TWO_PI = 2.0 * math.pi


def solve_trig(a, b, c, eps=1e-9):
    """
    Возвращает отсортированный список всех решений уравнения
    a*sin(x) + b*cos(x) = c  на промежутке [0, 2*pi).

    Особые случаи:
      * решений нет                      -> []
      * решений бесконечно много (a = b = c = 0, т.е. 0 = 0) -> None

    eps — допуск для сравнения вещественных чисел.
    """
    r = math.hypot(a, b)

    # Вырожденный случай: a = b = 0, уравнение превращается в 0 = c.
    if r < eps:
        return None if abs(c) < eps else []

    s = c / r  # sin(x + phi) = s

    # |c| > R — решений нет.
    if abs(s) > 1.0 + eps:
        return []
    s = max(-1.0, min(1.0, s))  # убираем погрешность округления

    phi = math.atan2(b, a)

    if 1.0 - abs(s) < eps:
        # s = 1 или s = -1: на периоде одно решение x + phi = +-pi/2.
        bases = [math.copysign(math.pi / 2.0, s)]
    else:
        # Два решения на периоде: x + phi = t  и  x + phi = pi - t.
        t = math.asin(s)
        bases = [t, math.pi - t]

    roots = []
    for base in bases:
        x = (base - phi) % TWO_PI  # приводим к [0, 2*pi)
        if x >= TWO_PI:            # защита от x == 2*pi из-за округления
            x = 0.0
        roots.append(x)

    roots.sort()

    # Страховка от дубликатов (включая "склейку" 0 и 2*pi).
    unique = []
    for x in roots:
        if not unique or x - unique[-1] > eps:
            unique.append(x)
    if len(unique) > 1 and unique[0] + TWO_PI - unique[-1] <= eps:
        unique.pop()
    return unique


# ---------------------------------------------------------------------------
# Проверка и запуск
# ---------------------------------------------------------------------------

def run_tests():
    pi = math.pi
    # (a, b, c, ожидаемое количество решений; None — бесконечно много)
    cases = [
        (1, 0, 0, 2),             # sin x = 0
        (0, 1, 0, 2),             # cos x = 0
        (1, 1, math.sqrt(2), 1),  # касание: x = pi/4
        (3, 4, 5, 1),             # касание
        (1, 0, 1, 1),             # sin x = 1
        (-1, 0, 1, 1),            # -sin x = 1
        (0, 1, 1, 1),             # cos x = 1  -> x = 0
        (0, 1, -1, 1),            # cos x = -1 -> x = pi
        (1, 1, 1, 2),             # общий случай
        (2, -3, 0.5, 2),          # общий случай
        (1, 1, 3, 0),             # |c| > R
        (0, 0, 1, 0),             # 0 = 1
        (0, 0, 0, None),          # 0 = 0
    ]

    ok = True
    for a, b, c, expected in cases:
        res = solve_trig(a, b, c)
        if expected is None:
            passed = res is None
        else:
            passed = (
                res is not None
                and len(res) == expected
                and all(0.0 <= x < TWO_PI for x in res)
                and all(abs(a * math.sin(x) + b * math.cos(x) - c) < 1e-9
                        for x in res)
            )
        ok = ok and passed
        print("OK  " if passed else "FAIL", (a, b, c), "->", res)

    print("\nВсе тесты пройдены." if ok else "\nЕсть ошибки!")
    return ok


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        sys.exit(0 if run_tests() else 1)

    print("Уравнение a*sin(x) + b*cos(x) = c на [0, 2*pi)")
    try:
        a, b, c = map(float, input("Введите a, b, c через пробел: ")
                      .replace(",", ".").split())
    except ValueError:
        print("Ошибка: нужно ввести три числа.")
        return

    roots = solve_trig(a, b, c)
    if roots is None:
        print("Бесконечно много решений (любое x из [0, 2*pi)).")
    elif not roots:
        print("Решений нет.")
    else:
        for x in roots:
            print("x = %.10f  (= %.6f * pi)" % (x, x / math.pi))


if __name__ == "__main__":
    main()
