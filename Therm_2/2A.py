import math
import sys


def integrate(f, a, b, rel_eps=1e-6, method="mid", n0=8, max_n=2 ** 22):
    """
    Возвращает приближённое значение интеграла f(x) dx от a до b.

    rel_eps  — требуемая относительная точность (> 0);
    method   — "mid" (средние, по умолчанию), "left" или "right";
    n0       — начальное число прямоугольников;
    max_n    — предельное число прямоугольников (защита от зацикливания).

    Если интеграл равен нулю (или очень близок к нему), относительную
    точность достичь нельзя, поэтому дополнительно используется критерий
    относительно интеграла от |f|: err <= 1e-14 * ∫|f| dx.

    Исключения:
      ValueError   — неверные параметры или f вернула не конечное число;
      RuntimeError — точность не достигнута при n = max_n.
    """
    if rel_eps <= 0:
        raise ValueError("Относительная точность должна быть положительной")
    if n0 < 1:
        raise ValueError("n0 должно быть не меньше 1")
    if method == "mid":
        offset, p = 0.5, 2
    elif method == "left":
        offset, p = 0.0, 1
    elif method == "right":
        offset, p = 1.0, 1
    else:
        raise ValueError("method должен быть 'mid', 'left' или 'right'")

    if a == b:
        return 0.0
    if a > b:
        return -integrate(f, b, a, rel_eps, method, n0, max_n)

    def rect_sum(n):
        """Сумма площадей n прямоугольников и сумма площадей для |f|."""
        h = (b - a) / n
        s = 0.0
        s_abs = 0.0
        for i in range(n):
            y = f(a + (i + offset) * h)
            s += y
            s_abs += abs(y)
        return s * h, s_abs * h

    n = n0
    prev, _ = rect_sum(n)
    while n < max_n:
        n *= 2
        cur, abs_int = rect_sum(n)
        if not math.isfinite(cur):
            raise ValueError("Функция вернула не конечное значение")
        err = abs(cur - prev) / (2 ** p - 1)  # оценка погрешности (Рунге)
        if err <= rel_eps * abs(cur) or err <= 1e-14 * abs_int:
            return cur
        prev = cur

    raise RuntimeError(
        "Точность %g не достигнута при n = %d" % (rel_eps, max_n))


# ---------------------------------------------------------------------------
# Проверка и запуск
# ---------------------------------------------------------------------------

def run_tests():
    pi, e = math.pi, math.e
    # (описание, f, a, b, точное значение, rel_eps, method)
    cases = [
        ("x^2 на [0, 1]",        lambda x: x * x,    0.0, 1.0, 1.0 / 3.0, 1e-6, "mid"),
        ("sin x на [0, pi]",     math.sin,           0.0, pi,  2.0,       1e-8, "mid"),
        ("exp x на [0, 1]",      math.exp,           0.0, 1.0, e - 1.0,   1e-8, "mid"),
        ("1/x на [1, e]",        lambda x: 1.0 / x,  1.0, e,   1.0,       1e-8, "mid"),
        ("cos x на [0, pi/2]",   math.cos,           0.0, pi / 2, 1.0,    1e-6, "mid"),
        ("x^3 на [-1, 2]",       lambda x: x ** 3,  -1.0, 2.0, 15.0 / 4.0, 1e-6, "mid"),
        ("пределы наоборот",     lambda x: x * x,    1.0, 0.0, -1.0 / 3.0, 1e-6, "mid"),
        ("a == b",               math.sin,           2.0, 2.0, 0.0,       1e-6, "mid"),
        ("sin x на [-pi, pi]",   math.sin,          -pi,  pi,  0.0,       1e-6, "mid"),
        ("левые: x^2 на [0, 1]", lambda x: x * x,    0.0, 1.0, 1.0 / 3.0, 1e-4, "left"),
        ("правые: exp [0, 1]",   math.exp,           0.0, 1.0, e - 1.0,   1e-4, "right"),
    ]

    ok = True
    for name, f, a, b, exact, eps, method in cases:
        val = integrate(f, a, b, eps, method)
        if exact == 0.0:
            passed = abs(val) < 1e-9
        else:
            passed = abs(val - exact) <= eps * abs(exact)
        ok = ok and passed
        print("OK  " if passed else "FAIL",
              "%-24s %.12f (точно %.12f)" % (name, val, exact))

    # Проверка обработки ошибок.
    for bad in (lambda: integrate(math.sin, 0, 1, 0),
                lambda: integrate(math.sin, 0, 1, 1e-6, "foo")):
        try:
            bad()
            ok = False
            print("FAIL ожидалось исключение ValueError")
        except ValueError:
            print("OK   ValueError на неверных параметрах")

    print("\nВсе тесты пройдены." if ok else "\nЕсть ошибки!")
    return ok


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        sys.exit(0 if run_tests() else 1)

    print("Примеры (метод прямоугольников, относительная точность 1e-8):")
    print("  ∫ sin x dx, [0, pi]  = %.10f" % integrate(math.sin, 0, math.pi, 1e-8))
    print("  ∫ x^2 dx,   [0, 3]   = %.10f" % integrate(lambda x: x * x, 0, 3, 1e-8))
    print("  ∫ exp x dx, [0, 1]   = %.10f" % integrate(math.exp, 0, 1, 1e-8))


if __name__ == "__main__":
    main()
