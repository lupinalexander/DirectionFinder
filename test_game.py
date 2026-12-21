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
