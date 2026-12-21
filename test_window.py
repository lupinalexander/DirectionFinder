import sys
import tkinter as tk
import unittest

from main import Window, RULES
from game import Game


class WindowTests(unittest.TestCase):
    """Тестирование графического интерфейса игры."""

    def setUp(self):
        """Подготавливаем новое игровое окно перед каждым тестом."""

        try:
            self.root = tk.Tk()
        except tk.TclError as error:
            if "display" in str(error) and sys.platform.startswith("linux"):
                self.skipTest(str(error))
            raise

        # Закрываем окно после завершения теста.
        self.addCleanup(self.root.destroy)

        # Создаём игровой интерфейс.
        self.ui = Window(self.root)
        self.root.update()

    def click(self, button, row=0, col=0):
        """Имитируем нажатие кнопки мыши в центре заданной клетки."""

        # Получаем положение игрового поля и размер клетки.
        x, y, step = self.ui.layout()

        # Вычисляем координаты центра клетки.
        center_x = x + col * step + step // 2
        center_y = y + row * step + step // 2

        # Генерируем событие нажатия кнопки мыши.
        self.ui.board.event_generate(
            f"<Button-{button}>",
            x=center_x,
            y=center_y
        )

    def test_play(self):
        """Проверяем обнаружение всех лис и завершение партии."""

        # Размещаем всех лис в верхней левой клетке.
        self.ui.game = Game(
            RULES,
            positions=[(0, 0)] * RULES.count
        )

        # Устанавливаем отметку и пытаемся открыть клетку.
        self.click(3)
        self.click(1)
        self.assertFalse(self.ui.game.opened)

        # Снимаем отметку и открываем клетку.
        self.click(3)
        self.click(1)

        # Все лисы должны быть найдены.
        self.assertTrue(self.ui.game.won)

        # Проверяем начало новой партии.
        self.ui.restart()
        self.assertFalse(self.ui.game.opened)
        self.assertFalse(self.ui.game.won)

    def test_marks(self):
        """Проверяем установку и снятие отметок пустых клеток."""

        # Используем верхнюю левую клетку.
        cell = (0, 0)

        # В начале игры отметки отсутствуют.
        self.assertFalse(self.ui.marks)

        # Устанавливаем крестик правой кнопкой мыши.
        self.click(3)
        self.assertEqual(self.ui.marks[cell], "×")

        # Установка отметки не расходует ход.
        self.assertEqual(len(self.ui.game.opened), 0)

        # Левая кнопка не открывает отмеченную клетку.
        self.click(1)
        self.assertNotIn(cell, self.ui.game.opened)

        # Повторное нажатие ПКМ снимает отметку.
        self.click(3)
        self.assertNotIn(cell, self.ui.marks)

        # Теперь клетку можно открыть.
        self.click(1)
        self.assertIn(cell, self.ui.game.opened)

        # На открытой клетке нельзя установить отметку.
        self.click(3)
        self.assertNotIn(cell, self.ui.marks)

        # Начинаем новую игру.
        self.ui.restart()

        # Устанавливаем отметку и проверяем её сброс.
        self.click(3)
        self.assertIn(cell, self.ui.marks)

        self.ui.restart()
        self.assertFalse(self.ui.marks)

    def test_group_marks_zero(self):
        """Проверяем групповую расстановку крестиков по нулю."""

        # Размещаем всех лис вне линий видимости клетки (0, 0).
        self.ui.game = Game(
            RULES,
            positions=[(1, 2)] * RULES.count
        )

        # Открываем верхнюю левую клетку.
        self.click(1)

        # Проверяем, что получили ноль.
        self.assertEqual(self.ui.game.opened[(0, 0)].signal, 0)

        # Нажимаем среднюю кнопку мыши.
        self.click(2)

        # На поле 10×10 из угла видны 27 клеток.
        self.assertEqual(len(self.ui.marks), 27)

        # Проверяем, что все отметки являются крестиками.
        self.assertEqual(set(self.ui.marks.values()), {"×"})

        # Количество ходов не должно измениться.
        self.assertEqual(len(self.ui.game.opened), 1)

        # Повторное нажатие не должно снимать отметки.
        previous_marks = self.ui.marks.copy()
        self.click(2)
        self.assertEqual(self.ui.marks, previous_marks)

        # Проверяем возможность снять один крестик вручную.
        self.click(3, 0, 1)
        self.assertNotIn((0, 1), self.ui.marks)
        self.assertEqual(len(self.ui.marks), 26)

    def test_group_marks_nonzero(self):
        """Проверяем групповую расстановку по ненулевому показанию."""

        # Две лисы видны из верхней левой клетки.
        # Остальные находятся вне линий видимости.
        self.ui.game = Game(
            RULES,
            positions=[(0, 2)] * 2 + [(1, 2)] * (RULES.count - 2)
        )

        # Открываем верхнюю левую клетку.
        self.click(1)
        self.assertEqual(self.ui.game.opened[(0, 0)].signal, 2)

        # Пока лисы не найдены, крестики не устанавливаются.
        self.click(2)
        self.assertFalse(self.ui.marks)

        # Находим сразу двух лис.
        self.click(1, 0, 2)
        self.assertEqual(self.ui.game.found, 2)

        # Повторно нажимаем СКМ на клетку с двойкой.
        self.click(2)

        # Из 27 видимых клеток одна уже открыта.
        self.assertEqual(len(self.ui.marks), 26)

        # Клетка с найденными лисами не должна быть отмечена.
        self.assertNotIn((0, 2), self.ui.marks)

        # Групповая расстановка не расходует ход.
        self.assertEqual(len(self.ui.game.opened), 2)

    def test_hover(self):
        """Проверяем определение клетки под курсором мыши."""

        # Получаем координаты игрового поля.
        x, y, step = self.ui.layout()

        # Имитируем перемещение курсора в клетку (5, 4).
        self.ui.board.event_generate(
            "<Motion>",
            x=x + 4 * step + step // 2,
            y=y + 5 * step + step // 2
        )

        # Проверяем правильность определения координат.
        self.assertEqual(self.ui.hovered_cell, (5, 4))

        # Перемещение курсора не должно расходовать ходы.
        self.assertFalse(self.ui.game.opened)

        # Перемещение курсора не должно устанавливать отметки.
        self.assertFalse(self.ui.marks)

    def test_hover_leave(self):
        """Проверяем отключение подсветки при выходе курсора."""

        # Получаем координаты игрового поля.
        x, y, step = self.ui.layout()

        # Перемещаем курсор в верхнюю левую клетку.
        self.ui.board.event_generate(
            "<Motion>",
            x=x + step // 2,
            y=y + step // 2
        )

        self.assertEqual(self.ui.hovered_cell, (0, 0))

        # Перемещаем курсор за пределы игрового поля,
        # но остаёмся внутри холста.
        self.ui.board.event_generate(
            "<Motion>",
            x=0,
            y=0
        )

        self.assertIsNone(self.ui.hovered_cell)

        # Возвращаем курсор на игровое поле.
        self.ui.board.event_generate(
            "<Motion>",
            x=x + step // 2,
            y=y + step // 2
        )

        self.assertEqual(self.ui.hovered_cell, (0, 0))

        # Имитируем выход курсора за пределы холста.
        self.ui.board.event_generate("<Leave>")

        self.assertIsNone(self.ui.hovered_cell)        