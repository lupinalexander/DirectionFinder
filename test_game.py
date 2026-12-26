import unittest
from game import Game, Rules, Result


class GameTests(unittest.TestCase):
    def test_lines(self):
        positions = [(0,0), (4,4), (0,4), (4,0), (2,0), (4,2), (1,0)]
        game = Game(Rules(5,7), positions=positions)
        self.assertEqual(game.probe((2,2)), Result(0,6))

    def test_group(self):
        game = Game(Rules(5,3), positions=[(1,1), (1,1), (3,3)])
        self.assertEqual(game.probe((0,0)).signal, 3)
        self.assertEqual(game.probe((1,1)).caught, 2)
        game.probe((1,1))
        self.assertEqual(len(game.opened), 2)
        self.assertEqual(game.found, 2)
        self.assertFalse(game.won)
        self.assertEqual(game.probe((4,4)).signal, 3)
        game.probe((3,3))
        self.assertTrue(game.won)
        with self.assertRaises(RuntimeError):
            game.probe((0,1))

    def test_zero(self):
        self.assertEqual(Game(Rules(3,1), positions=[(1,2)]).probe((0,0)), Result(0,0))

    def test_invalid(self):
        for args in [(0,1), (3,0), (2,5,False)]:
            with self.assertRaises(ValueError):
                Rules(*args)
        with self.assertRaises(ValueError):
            Game().probe((-1,0))

    def test_unique(self):
        game = Game(Rules(2,4,False))
        for cell in [(0,0),(0,1),(1,0),(1,1)]:
            self.assertEqual(game.probe(cell).caught, 1)
        self.assertTrue(game.won)

    def test_all_in_one(self):
        game = Game(Rules(1,8))
        self.assertEqual(game.probe((0,0)).caught, 8)
        self.assertTrue(game.won)

    def test_visible_cells_corner(self):
        """Проверяем видимость из угловой клетки поля 10×10."""

        game = Game(Rules(10, 8))

        visible = game.visible_cells((0, 0))

        # 9 клеток по горизонтали.
        # 9 клеток по вертикали.
        # 9 клеток по диагонали.
        self.assertEqual(len(visible), 27)

        # Исходная клетка не должна входить в результат.
        self.assertNotIn((0, 0), visible)

    def test_visible_cells_center(self):
        """Проверяем видимость из центра поля 5×5."""

        game = Game(Rules(5, 1))

        visible = game.visible_cells((2, 2))

        # По две клетки в каждом из восьми направлений.
        self.assertEqual(len(visible), 16)

        # Проверяем точный состав множества.
        expected = {
            (0, 0), (0, 2), (0, 4),
            (1, 1), (1, 2), (1, 3),
            (2, 0), (2, 1), (2, 3), (2, 4),
            (3, 1), (3, 2), (3, 3),
            (4, 0), (4, 2), (4, 4)
        }

        self.assertEqual(visible, expected)

    def test_visible_cells_single(self):
        """Проверяем видимость на поле размером 1×1."""

        game = Game(Rules(1, 1))

        visible = game.visible_cells((0, 0))

        # Других клеток на поле нет.
        self.assertEqual(visible, set())

    def test_visible_cells_invalid(self):
        """Проверяем обработку координат за пределами поля."""

        game = Game(Rules(10, 8))

        with self.assertRaises(ValueError):
            game.visible_cells((-1, 0))

        with self.assertRaises(ValueError):
            game.visible_cells((10, 10))        

    def test_confirmed_empty_zero(self):
        """Проверяем определение пустых клеток при показании 0."""

        # Лиса находится вне линий видимости верхней левой клетки.
        game = Game(Rules(3, 1), positions=[(1, 2)])

        game.probe((0, 0))

        expected = {
            (0, 1), (0, 2),
            (1, 0), (2, 0),
            (1, 1), (2, 2)
        }

        self.assertEqual(game.confirmed_empty_cells((0, 0)), expected)

    def test_confirmed_empty_partial(self):
        """Проверяем ситуацию, когда найдены не все видимые лисы."""

        game = Game(Rules(5, 3), positions=[
            (0, 3), (3, 3), (1, 2)
        ])

        # Из верхней левой клетки видны две лисы.
        game.probe((0, 0))

        # Находим только одну из них.
        game.probe((0, 3))

        # Оснований для групповой расстановки отметок пока нет.
        self.assertEqual(game.confirmed_empty_cells((0, 0)), set())

    def test_confirmed_empty_complete(self):
        """Проверяем ситуацию, когда найдены все видимые лисы."""

        game = Game(Rules(3, 3), positions=[
            (0, 2), (2, 2), (1, 2)
        ])

        # Из верхней левой клетки видны две лисы.
        game.probe((0, 0))

        # Находим обеих видимых лис.
        game.probe((0, 2))
        game.probe((2, 2))

        # Остальные видимые клетки заведомо пусты.
        expected = {
            (0, 1), (1, 0), (2, 0), (1, 1)
        }

        self.assertEqual(game.confirmed_empty_cells((0, 0)), expected)

    def test_confirmed_empty_group(self):
        """Проверяем учёт нескольких лис в одной клетке."""

        game = Game(Rules(3, 3), positions=[
            (2, 2), (2, 2), (1, 2)
        ])

        # Из верхней левой клетки видны две лисы.
        game.probe((0, 0))

        # Одним ходом находим обеих лис.
        game.probe((2, 2))

        expected = {
            (0, 1), (0, 2),
            (1, 0), (2, 0),
            (1, 1)
        }

        self.assertEqual(game.confirmed_empty_cells((0, 0)), expected)

    def test_confirmed_empty_unavailable(self):
        """Проверяем закрытую клетку и клетку с найденной лисой."""

        game = Game(Rules(5, 2), positions=[
            (0, 0), (3, 4)
        ])

        # Клетка ещё не открыта.
        self.assertEqual(game.confirmed_empty_cells((0, 0)), set())

        # Открываем клетку с лисой.
        game.probe((0, 0))

        # Групповая расстановка по клетке с лисой недоступна.
        self.assertEqual(game.confirmed_empty_cells((0, 0)), set())

    def test_signal_resolved_zero(self):
        """Проверяем, что нулевое показание сразу считается закрытым."""

        game = Game(Rules(3, 1), positions=[(1, 2)])

        game.probe((0, 0))

        self.assertTrue(game.is_signal_resolved((0, 0)))

    def test_signal_resolved_single(self):
        """Проверяем закрытие единицы после обнаружения лисы."""

        game = Game(Rules(3, 2), positions=[
            (0, 2), (1, 2)
        ])

        # Открываем клетку с показанием 1.
        game.probe((0, 0))

        # Лиса ещё не найдена.
        self.assertFalse(game.is_signal_resolved((0, 0)))

        # Находим видимую лису.
        game.probe((0, 2))

        # Теперь показание должно считаться закрытым.
        self.assertTrue(game.is_signal_resolved((0, 0)))

    def test_signal_resolved_multiple(self):
        """Проверяем последовательное обнаружение нескольких лис."""

        game = Game(Rules(5, 4), positions=[
            (0, 3), (3, 0), (4, 4), (1, 2)
        ])

        # Открываем клетку с показанием 3.
        game.probe((0, 0))

        self.assertFalse(game.is_signal_resolved((0, 0)))

        # Находим первую видимую лису.
        game.probe((0, 3))
        self.assertFalse(game.is_signal_resolved((0, 0)))

        # Находим вторую видимую лису.
        game.probe((3, 0))
        self.assertFalse(game.is_signal_resolved((0, 0)))

        # Находим третью видимую лису.
        game.probe((4, 4))
        self.assertTrue(game.is_signal_resolved((0, 0)))

        # При этом сама партия ещё не завершена.
        self.assertFalse(game.won)

    def test_signal_resolved_group(self):
        """Проверяем закрытие показания при нахождении группы лис."""

        game = Game(Rules(3, 3), positions=[
            (2, 2), (2, 2), (1, 2)
        ])

        game.probe((0, 0))

        self.assertFalse(game.is_signal_resolved((0, 0)))

        # Одним ходом находим двух лис.
        game.probe((2, 2))

        self.assertTrue(game.is_signal_resolved((0, 0)))

    def test_signal_resolved_unavailable(self):
        """Проверяем неоткрытую клетку и клетку с найденной лисой."""

        game = Game(Rules(5, 2), positions=[
            (0, 0), (3, 4)
        ])

        # Клетка ещё не открыта.
        self.assertFalse(game.is_signal_resolved((0, 0)))

        # Открываем клетку с лисой.
        game.probe((0, 0))

        # Клетка с лисой не является числовой.
        self.assertFalse(game.is_signal_resolved((0, 0)))