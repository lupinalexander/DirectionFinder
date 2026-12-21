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