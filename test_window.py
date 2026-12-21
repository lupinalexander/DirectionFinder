import tkinter as tk
import unittest
from main import Window, RULES
from game import Game


class WindowTests(unittest.TestCase):
    def test_play(self):
        try:
            root = tk.Tk()
        except tk.TclError as error:
            if "display" in str(error) and rootless_platform():
                self.skipTest(str(error))
            raise
        self.addCleanup(root.destroy)
        ui = Window(root)
        root.update()
        ui.game = Game(RULES, positions=[(0,0)] * RULES.count)
        x, y, step = ui.layout()

        def click(button):
            ui.board.event_generate(f"<Button-{button}>", x=x+step//2, y=y+step//2)

        click(3)
        click(1)
        self.assertFalse(ui.game.opened)
        click(3)
        click(1)
        self.assertTrue(ui.game.won)
        ui.restart()
        self.assertFalse(ui.game.opened)


def rootless_platform():
    import sys
    return sys.platform.startswith("linux")
