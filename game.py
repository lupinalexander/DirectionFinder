"""Правила игры. Координаты внутри программы начинаются с нуля."""
from collections import Counter
from dataclasses import dataclass
import random

Cell = tuple[int, int]


@dataclass(frozen=True)
class Rules:
    size: int = 10
    count: int = 8
    allow_groups: bool = True

    def __post_init__(self):
        if self.size < 1 or self.count < 1:
            raise ValueError("Размер поля и число лис должны быть положительными")
        if not self.allow_groups and self.count > self.size ** 2:
            raise ValueError("Недостаточно клеток для всех лис")


@dataclass(frozen=True)
class Result:
    caught: int
    signal: int


class Game:
    def __init__(self, rules=Rules(), *, positions=None):
        self.rules = rules
        # Фиксированная расстановка пригодится для тестов и учебных партий.
        if positions is None:
            cells = range(rules.size ** 2)
            if rules.allow_groups:
                indices = random.choices(cells, k=rules.count)
            else:
                indices = random.sample(cells, rules.count)
            positions = [divmod(i, rules.size) for i in indices]

        # Значение счётчика показывает, сколько лис находится в клетке.
        self._foxes = Counter(positions)
        if self._foxes.total() != rules.count:
            raise ValueError("Неверное число лис")
        if not rules.allow_groups and len(self._foxes) != rules.count:
            raise ValueError("Несколько лис в одной клетке")
        for cell in self._foxes:
            self._check(cell)
        self.opened: dict[Cell, Result] = {}

    def _check(self, cell):
        row, col = cell
        if not (0 <= row < self.rules.size and 0 <= col < self.rules.size):
            raise ValueError("Клетка за пределами поля")

    @property
    def found(self):
        return sum(result.caught for result in self.opened.values())

    @property
    def won(self):
        return self.found == self.rules.count

    def visible_cells(self, cell: Cell) -> set[Cell]:
        """Возвращает множество клеток, видимых из заданной клетки."""

        # Проверяем корректность координат.
        self._check(cell)

        row, col = cell
        size = self.rules.size

        # Множество видимых клеток.
        visible = set()

        # Перебираем все восемь направлений.
        for dr, dc in (
            (-1, -1),  # Вверх-влево
            (-1,  0),  # Вверх
            (-1,  1),  # Вверх-вправо
            ( 0, -1),  # Влево
            ( 0,  1),  # Вправо
            ( 1, -1),  # Вниз-влево
            ( 1,  0),  # Вниз
            ( 1,  1),  # Вниз-вправо
        ):
            # Начинаем с соседней клетки.
            r = row + dr
            c = col + dc

            # Двигаемся до границы игрового поля.
            while 0 <= r < size and 0 <= c < size:
                visible.add((r, c))

                r += dr
                c += dc

        return visible

    def is_signal_resolved(self, cell: Cell) -> bool:
        """Проверяет, найдены ли все лисы, видимые из числовой клетки."""

        # Проверяем корректность координат.
        self._check(cell)

        # Получаем результат открытия выбранной клетки.
        result = self.opened.get(cell)

        # Закрытая клетка или клетка с найденной лисой
        # не содержит доступного игроку числового показания.
        if result is None or result.caught > 0:
            return False

        # Получаем множество всех видимых клеток.
        visible = self.visible_cells(cell)

        # Подсчитываем количество уже найденных лис
        # на горизонтали, вертикали и обеих диагоналях.
        found = sum(
            self.opened[position].caught
            for position in visible
            if position in self.opened
        )

        # Сравниваем количество найденных лис
        # с исходным показанием клетки.
        return found == result.signal

    def confirmed_empty_cells(self, cell: Cell) -> set[Cell]:
        """Возвращает множество заведомо пустых закрытых клеток."""

        # Если найдены не все видимые лисы,
        # оснований для групповой расстановки отметок нет.
        if not self.is_signal_resolved(cell):
            return set()

        # Получаем множество всех видимых клеток.
        visible = self.visible_cells(cell)

        # Исключаем все ранее открытые клетки.
        return visible.difference(self.opened)

    def probe(self, cell):
        """Повторное открытие возвращает тот же ответ и не добавляет ход."""
        self._check(cell)
        if cell in self.opened:
            return self.opened[cell]
        if self.won:
            raise RuntimeError("Партия завершена")

        row, col = cell
        signal = 0
        for (r, c), number in self._foxes.items():
            # На диагонали смещения по обеим осям равны по модулю.
            # Сама клетка учитывается отдельно в поле caught.
            if (r, c) != cell and (r == row or c == col or abs(r-row) == abs(c-col)):
                signal += number
        result = Result(self._foxes[cell], signal)
        self.opened[cell] = result
        return result
