"""
Задача 4А.

Класс башни (Tower) для игры TowerDefense из примеров лекций.

В лекции башня создаётся как Tower(2, 3, 4, 5), монстр — как
Monster(x, y, health) с методами hurt(dh) и get_health(). Здесь принято:

    Tower(x, y, radius, damage, reload=1)

    x, y    — координаты башни;
    radius  — радиус стрельбы;
    damage  — урон за один выстрел;
    reload  — перезарядка: башня стреляет не чаще раза в reload шагов игры.

Башня стреляет по ближайшему живому монстру в радиусе действия.
Башне от монстра нужны только поля x, y и методы get_health() и hurt(dh)
(утиная типизация), поэтому подойдёт любой класс монстра с таким
интерфейсом. Класс Monster ниже — минимальная заглушка по лекции,
нужная только для демонстрации и тестов.

"""

import sys


class Monster:
    """Минимальный монстр по лекции — только для демонстрации и тестов."""

    def __init__(self, x, y, health):
        self.x = x
        self.y = y
        self.h = health

    def hurt(self, dh):
        self.h -= dh

    def get_health(self):
        return self.h

    def move(self, dx, dy):
        self.x += dx
        self.y += dy

    def __str__(self):
        return "x={}, y={}, h={}".format(self.x, self.y, self.h)

    def __repr__(self):
        return "Monster({}, {}, {})".format(self.x, self.y, self.h)


class Tower:
    """Башня: стоит на месте и стреляет по монстрам в радиусе действия."""

    def __init__(self, x, y, radius, damage, reload=1):
        if radius < 0:
            raise ValueError("Радиус стрельбы не может быть отрицательным")
        if damage < 0:
            raise ValueError("Урон не может быть отрицательным")
        if not isinstance(reload, int) or reload < 1:
            raise ValueError("Перезарядка — целое число шагов, не меньше 1")

        self.x = x
        self.y = y
        self.radius = radius
        self.damage = damage
        self.reload = reload
        # Сколько шагов осталось до готовности к выстрелу
        # (по конвенции Python — «приватное» поле).
        self._cooldown = 0

    # ---- геометрия ------------------------------------------------------

    def distance_sq(self, obj):
        """Квадрат расстояния до объекта с полями x и y (без корня)."""
        dx = obj.x - self.x
        dy = obj.y - self.y
        return dx * dx + dy * dy

    def in_range(self, target):
        """Находится ли цель в радиусе стрельбы (граница включается)."""
        return self.distance_sq(target) <= self.radius * self.radius

    # ---- стрельба -------------------------------------------------------

    def is_ready(self):
        """Готова ли башня выстрелить (перезарядка закончилась)."""
        return self._cooldown == 0

    def select_target(self, monsters):
        """
        Выбирает цель из итерируемого набора монстров: ближайшего живого
        в радиусе стрельбы; при равных расстояниях — с меньшим здоровьем,
        при полном равенстве — первого в наборе. Нет цели -> None.
        """
        best = None
        best_key = None
        for m in monsters:
            if m.get_health() <= 0 or not self.in_range(m):
                continue
            key = (self.distance_sq(m), m.get_health())
            if best is None or key < best_key:
                best, best_key = m, key
        return best

    def shoot(self, monster):
        """
        Выстрел по конкретному монстру. Выстрел состоится, только если башня
        готова, монстр жив и находится в радиусе. Возвращает True, если
        выстрел произведён (монстр получил урон), иначе False.
        """
        if (not self.is_ready()
                or monster.get_health() <= 0
                or not self.in_range(monster)):
            return False
        monster.hurt(self.damage)
        self._cooldown = self.reload
        return True

    def step(self, monsters):
        """
        Один шаг игры: перезарядка продвигается на единицу; если башня
        готова, она стреляет по выбранной цели. Возвращает монстра,
        по которому был произведён выстрел, или None.
        """
        if self._cooldown > 0:
            self._cooldown -= 1
        if not self.is_ready():
            return None
        target = self.select_target(monsters)
        if target is not None and self.shoot(target):
            return target
        return None

    # ---- представление --------------------------------------------------

    def print(self, file=None):
        """Вывод башни в файл (по умолчанию stdout), как print(FILE*) в лекции."""
        print(str(self), file=file if file is not None else sys.stdout)

    def __str__(self):
        return "Tower at ({}, {}): radius={}, damage={}, reload={}".format(
            self.x, self.y, self.radius, self.damage, self.reload)

    def __repr__(self):
        return "Tower({}, {}, {}, {}, {})".format(
            self.x, self.y, self.radius, self.damage, self.reload)


# ---------------------------------------------------------------------------
# Проверка и запуск
# ---------------------------------------------------------------------------

def run_tests():
    checks = []

    def check(name, cond):
        checks.append(cond)
        print("OK  " if cond else "FAIL", name)

    t = Tower(2, 3, 4, 5)
    check("конструктор Tower(2, 3, 4, 5) из лекции",
          (t.x, t.y, t.radius, t.damage, t.reload) == (2, 3, 4, 5, 1))

    # Радиус стрельбы
    t = Tower(0, 0, 5, 1)
    check("точка на границе радиуса — в зоне", t.in_range(Monster(3, 4, 1)))
    check("точка за границей — вне зоны", not t.in_range(Monster(4, 4, 1)))
    check("башня в той же точке — в зоне", t.in_range(Monster(0, 0, 1)))

    # Выбор цели
    t = Tower(0, 0, 10, 1)
    far, near, dead = Monster(5, 0, 10), Monster(2, 0, 10), Monster(1, 0, 0)
    out = Monster(50, 0, 10)
    check("цель — ближайший живой в радиусе",
          t.select_target([far, dead, out, near]) is near)
    check("нет живых в радиусе -> None", t.select_target([dead, out]) is None)
    check("пустой набор -> None", t.select_target([]) is None)
    a, b = Monster(3, 0, 8), Monster(0, 3, 4)
    check("при равных расстояниях — с меньшим здоровьем",
          t.select_target([a, b]) is b)

    # Выстрел
    t = Tower(0, 0, 5, 7)
    m = Monster(1, 1, 20)
    check("выстрел по монстру в зоне", t.shoot(m) and m.get_health() == 13)
    check("сразу после выстрела башня не готова",
          not t.is_ready() and not t.shoot(m) and m.get_health() == 13)
    check("нельзя стрелять по монстру вне зоны",
          not Tower(0, 0, 1, 7).shoot(Monster(5, 5, 20)))
    check("нельзя стрелять по мёртвому",
          not Tower(0, 0, 5, 7).shoot(Monster(1, 1, 0)))

    # Перезарядка при reload = 1: стреляет каждый шаг
    t, m = Tower(0, 0, 5, 1, reload=1), Monster(1, 0, 100)
    for _ in range(5):
        t.step([m])
    check("reload=1: 5 шагов -> 5 выстрелов", m.get_health() == 95)

    # Перезарядка при reload = 3: выстрелы на шагах 1, 4, 7
    t, m = Tower(0, 0, 5, 1, reload=3), Monster(1, 0, 100)
    shots = [t.step([m]) is m for _ in range(7)]
    check("reload=3: выстрелы на шагах 1, 4, 7",
          shots == [True, False, False, True, False, False, True])

    # Башня ждёт цель и стреляет сразу, как только она появилась
    t, m = Tower(0, 0, 2, 1, reload=2), Monster(10, 0, 5)
    t.step([m]); t.step([m])
    m.move(-9, 0)
    check("стреляет сразу при появлении цели в зоне",
          t.step([m]) is m and m.get_health() == 4)

    # Убийство и переключение на следующую цель
    t = Tower(0, 0, 5, 10)
    m1, m2 = Monster(1, 0, 10), Monster(2, 0, 10)
    t.step([m1, m2])
    check("монстр убит", m1.get_health() <= 0)
    t.step([m1, m2])
    check("после убийства — по следующему",
          m2.get_health() == 0 and t.step([m1, m2]) is None)

    # Представления
    t = Tower(2, 3, 4, 5, 2)
    check("repr воссоздаёт объект",
          (lambda c: (c.x, c.y, c.radius, c.damage, c.reload)
           == (2, 3, 4, 5, 2))(eval(repr(t), {"Tower": Tower})))
    check("str содержит параметры",
          str(t) == "Tower at (2, 3): radius=4, damage=5, reload=2")

    # Проверка параметров
    for args in [(0, 0, -1, 1), (0, 0, 1, -1), (0, 0, 1, 1, 0),
                 (0, 0, 1, 1, 1.5)]:
        try:
            Tower(*args)
            check("ValueError для %r" % (args,), False)
        except ValueError:
            check("ValueError для %r" % (args,), True)

    ok = all(checks)
    print("\nВсе тесты пройдены." if ok else "\nЕсть ошибки!")
    return ok


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        sys.exit(0 if run_tests() else 1)

    tower = Tower(0, 0, 3, 5, reload=2)
    monsters = [Monster(6, 0, 12), Monster(8, 0, 6)]
    print(tower)
    print("Монстры идут к башне по оси x (скорость 1 за шаг).\n")

    for step in range(1, 11):
        for m in monsters:
            if m.get_health() > 0:
                m.move(-1, 0)
        target = tower.step(monsters)
        state = ", ".join("{}(x={}, h={})".format(i, m.x, m.get_health())
                          for i, m in enumerate(monsters))
        print("шаг {:2}: {} | {}".format(
            step, "выстрел" if target else "   -   ", state))


if __name__ == "__main__":
    main()
