"""Охота на лис. Оконный интерфейс для Windows."""
import tkinter as tk
from game import Game, Rules
from version import __version__

RULES = Rules()
BG, INK, GREEN = "#f6f4eb", "#163f38", "#216454"
ORANGE = "#c44b19"


def draw_fox(canvas, x, y, scale):
    """Рисуем мордочку лисы относительно центра клетки."""
    def polygon(color, *points):
        coords = [(x if i % 2 == 0 else y) + scale * n for i, n in enumerate(points)]
        canvas.create_polygon(*coords, fill=color)

    polygon("#ee6725", -16,-16, -5,-10, 5,-10, 16,-16, 14,4, 0,16, -14,4)
    polygon("#fff1d6", -14,4, -5,4, 0,10, 5,4, 14,4, 0,16)
    for dx in (-6, 6):
        polygon(INK, dx-2,-2, dx+2,-2, dx,2)
    polygon(INK, -3,10, 3,10, 0,14)


class Window:
    def __init__(self, root):
        self.root = root
        # Устанавливаем заголовок окна с номером версии.
        root.title(f"Охота на лис — {__version__}")
        root.configure(bg=BG)
        root.minsize(430, 510)
        side = min(650, root.winfo_screenheight() - 225)
        root.geometry(f"{side}x{side+120}")
        top = tk.Frame(root, bg=BG)
        top.pack(fill="x", padx=20, pady=(14, 4))
        logo = tk.Canvas(top, width=43, height=43, bg=BG, highlightthickness=0)
        logo.pack(side="left")
        draw_fox(logo, 20, 21, 1.2)
        tk.Label(top, text="Охота на лис", font=("Segoe UI", 17, "bold"),
                 fg=INK, bg=BG).pack(side="left", padx=5)
        tk.Button(top, text="Новая игра", command=self.restart, bg=GREEN,
                  fg="white", relief="flat", cursor="hand2", padx=12, pady=5,
                  font=("Segoe UI", 10, "bold")).pack(side="right")
        self.status = tk.Label(root, bg=BG, fg=INK, font=("Segoe UI", 11, "bold"))
        self.status.pack(anchor="w", padx=24)
        # Подсказка по управлению игрой.
        tk.Label(
            root,
            text="ЛКМ — открыть   •   ПКМ — ×   •   СКМ — группа ×   •   F2 — заново",
            bg=BG,
            fg="#46655f",
            font=("Segoe UI", 10)
        ).pack(side="bottom", pady=9)
        self.board = tk.Canvas(root, bg=BG, highlightthickness=0)
        self.board.pack(fill="both", expand=True, padx=12)
        self.board.bind("<Configure>", self.render)
        # Привязываем кнопки мыши к обработчику нажатий.
        self.board.bind("<Button-1>", self.click)  # Левая кнопка
        self.board.bind("<Button-2>", self.click)  # Средняя кнопка
        self.board.bind("<Button-3>", self.click)  # Правая кнопка

        # Отслеживаем перемещение курсора по игровому полю.
        self.board.bind("<Motion>", self.mouse_move)

        # Отслеживаем выход курсора за пределы холста.
        self.board.bind("<Leave>", self.mouse_leave)        
        root.bind("<F2>", self.restart)
        self.restart()

    def restart(self, event=None):
        """Начинает новую партию."""

        # Создаём новую игру.
        self.game = Game(RULES)

        # Пользовательские отметки на игровом поле.
        # Ключ — координаты клетки (строка, столбец).
        # Значение — символ отметки.
        self.marks = {}

        # Клетка, над которой находится курсор мыши.
        # None означает отсутствие подсветки.
        self.hovered_cell = None

        # Перерисовываем игровое поле.
        self.render()

    def layout(self):
        w, h = self.board.winfo_width(), self.board.winfo_height()
        step = max(1, (min(w, h) - 28) // RULES.size)
        length = step * RULES.size
        return (w-length+22)//2, (h-length+22)//2, step

    def mouse_move(self, event):
        """Обрабатывает перемещение курсора по игровому полю."""

        # Получаем положение игрового поля и размер клетки.
        x, y, step = self.layout()

        # Преобразуем координаты курсора в индексы строки и столбца.
        row = (event.y - y) // step
        col = (event.x - x) // step

        # Проверяем, находится ли курсор внутри игрового поля.
        if 0 <= row < RULES.size and 0 <= col < RULES.size:
            cell = (row, col)
        else:
            cell = None

        # Перерисовываем поле только при смене клетки.
        if cell != self.hovered_cell:
            self.hovered_cell = cell
            self.render()

    def mouse_leave(self, event):
        """Убирает подсветку при выходе курсора за пределы холста."""

        # Если подсветка активна, отключаем её.
        if self.hovered_cell is not None:
            self.hovered_cell = None
            self.render()


    def click(self, event):
        """Обрабатывает нажатия кнопок мыши на игровом поле."""

        # Получаем положение игрового поля и размер клетки.
        x, y, step = self.layout()

        # Преобразуем координаты курсора в индексы строки и столбца.
        row, col = (event.y - y) // step, (event.x - x) // step
        cell = row, col

        # Игнорируем нажатия за пределами игрового поля.
        if not (0 <= row < RULES.size and 0 <= col < RULES.size):
            return

        # После победы любые действия с полем запрещены.
        if self.game.won:
            return

        # Средняя кнопка мыши — групповая расстановка крестиков.
        if event.num == 2:

            # Получаем множество заведомо пустых клеток.
            empty_cells = self.game.confirmed_empty_cells(cell)

            # Устанавливаем крестики во всех полученных клетках.
            for position in empty_cells:
                self.marks[position] = "×"

        # Для остальных кнопок игнорируем открытые клетки.
        elif cell in self.game.opened:
            return

        # Левая кнопка мыши — открыть клетку.
        elif event.num == 1:
            if cell not in self.marks:
                self.game.probe(cell)

        # Правая кнопка мыши — отметить пустую клетку.
        elif event.num == 3:

            # Если отметка уже установлена, снимаем её.
            if cell in self.marks:
                del self.marks[cell]

            # Иначе устанавливаем отметку.
            else:
                self.marks[cell] = "×"

        # Перерисовываем игровое поле.
        self.render()

    def render(self, event=None):
        game, canvas = self.game, self.board
        message = "Победа! Все лисы найдены" if game.won else f"Найдено лис   {game.found} / {RULES.count}"
        self.status.config(text=f"{message}      •      Ходов   {len(game.opened)}",
                           fg=ORANGE if game.won else INK)
        canvas.delete("all")
        left, top, step = self.layout()
        if step < 5:
            return
        # Определяем множество клеток, подлежащих подсветке.
        if self.hovered_cell is not None:
            highlighted_cells = self.game.visible_cells(self.hovered_cell)
        else:
            highlighted_cells = set()
        for i in range(RULES.size):
            offset = (i + .5) * step
            for x, y in ((left+offset, top-13), (left-14, top+offset)):
                canvas.create_text(x, y, text=str(i+1), fill=GREEN, font=("Segoe UI", 10))
        for row in range(RULES.size):
            for col in range(RULES.size):
                cell = row, col
                result = game.opened.get(cell)
                x, y = left + col*step, top + row*step
                fill = "#d6e5db" if (row+col)%2 else "#cddfd4"
                label, color = "", INK
                if result:

                    # Определяем цвет фона открытой клетки.
                    fill = "#ffdfb8" if result.caught else "#ffffff"

                    # Сохраняем исходное числовое показание.
                    label = str(result.signal)

                    # Приглушаем числа, для которых уже найдены
                    # все видимые из данной клетки лисы.
                    if game.is_signal_resolved(cell):
                        color = "#879d96"
                    else:
                        color = GREEN
                elif cell in self.marks:

                    # Клетка, отмеченная игроком как пустая.
                    label = self.marks[cell]
                    color = "#8a9691"
                    fill = "#e8ece9"
                                # По умолчанию рамка у клетки отсутствует.
                outline = ""
                border_width = 0

                # Выделяем клетку непосредственно под курсором.
                if cell == self.hovered_cell:
                    outline = "#218c74"
                    border_width = 3

                # Подсвечиваем горизонталь, вертикаль и диагонали.
                elif cell in highlighted_cells:

                    # Открытая клетка с числовым показанием.
                    if result and not result.caught:
                        fill = "#e0f4fa"

                    # Клетка с найденной лисой.
                    elif result and result.caught:
                        fill = "#ffc98a"

                    # Клетка, отмеченная крестиком.
                    elif cell in self.marks:
                        fill = "#d5e5e9"

                    # Закрытая клетка без отметок.
                    else:
                        fill = "#a8dceb"

                # Рисуем клетку с учётом подсветки.
                canvas.create_rectangle(
                    x + 1,
                    y + 1,
                    x + step - 1,
                    y + step - 1,
                    fill=fill,
                    outline=outline,
                    width=border_width
                )
                cx, cy = x+step/2, y+step/2
                if result and result.caught:
                    draw_fox(canvas, cx, cy, step/48)
                    if result.caught > 1:
                        radius = step * .24
                        canvas.create_oval(cx-radius, cy-radius, cx+radius, cy+radius, fill=INK, width=0)
                        canvas.create_text(cx, cy, text=str(result.caught), fill="white",
                                           font=("Segoe UI", -int(step*.38), "bold"))
                elif label:
                    canvas.create_text(cx, cy, text=label, fill=color,
                                       font=("Segoe UI", -int(step*.45), "bold"))


if __name__ == "__main__":
    root = tk.Tk()
    Window(root)
    root.mainloop()
