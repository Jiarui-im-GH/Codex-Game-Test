import random
import tkinter as tk
from tkinter import messagebox


class MinesweeperGame:
    PRESETS = {
        "Beginner": (9, 9, 10),
        "Intermediate": (16, 16, 40),
        "Expert": (16, 30, 99),
    }

    NUMBER_COLORS = {
        1: "#0000FF",
        2: "#008000",
        3: "#FF0000",
        4: "#000080",
        5: "#800000",
        6: "#008080",
        7: "#000000",
        8: "#808080",
    }

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Minesweeper")
        self.root.configure(bg="#c0c0c0")

        self.timer_job = None
        self.current_level = "Beginner"

        self.create_menu()
        self.create_layout()
        self.start_new_game(self.current_level)

    def create_menu(self) -> None:
        menu_bar = tk.Menu(self.root)

        game_menu = tk.Menu(menu_bar, tearoff=0)
        game_menu.add_command(label="New", command=lambda: self.start_new_game(self.current_level))
        game_menu.add_separator()
        game_menu.add_command(label="Beginner", command=lambda: self.start_new_game("Beginner"))
        game_menu.add_command(
            label="Intermediate", command=lambda: self.start_new_game("Intermediate")
        )
        game_menu.add_command(label="Expert", command=lambda: self.start_new_game("Expert"))
        game_menu.add_separator()
        game_menu.add_command(label="Exit", command=self.root.destroy)

        menu_bar.add_cascade(label="Game", menu=game_menu)
        self.root.config(menu=menu_bar)

    def create_layout(self) -> None:
        self.outer = tk.Frame(self.root, bg="#c0c0c0", bd=6, relief="raised")
        self.outer.pack(padx=12, pady=12)

        self.top_panel = tk.Frame(self.outer, bg="#c0c0c0", bd=3, relief="sunken")
        self.top_panel.pack(fill="x", pady=(0, 8))

        self.mine_counter = tk.Label(
            self.top_panel,
            text="010",
            width=5,
            font=("Consolas", 18, "bold"),
            bg="#000000",
            fg="#FF0000",
            padx=6,
            pady=2,
        )
        self.mine_counter.pack(side="left", padx=6, pady=4)

        self.reset_button = tk.Button(
            self.top_panel,
            text="🙂",
            width=3,
            font=("Segoe UI Emoji", 16),
            bg="#c0c0c0",
            relief="raised",
            bd=3,
            command=lambda: self.start_new_game(self.current_level),
        )
        self.reset_button.pack(side="left", expand=True, pady=4)

        self.timer_counter = tk.Label(
            self.top_panel,
            text="000",
            width=5,
            font=("Consolas", 18, "bold"),
            bg="#000000",
            fg="#FF0000",
            padx=6,
            pady=2,
        )
        self.timer_counter.pack(side="right", padx=6, pady=4)

        self.board_frame = tk.Frame(self.outer, bg="#808080", bd=3, relief="sunken")
        self.board_frame.pack()

    def start_new_game(self, level_name: str) -> None:
        self.current_level = level_name
        self.rows, self.cols, self.mine_total = self.PRESETS[level_name]

        if self.timer_job is not None:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None

        self.seconds = 0
        self.flags_used = 0
        self.game_started = False
        self.game_over = False
        self.mines = set()

        self.revealed = [[False for _ in range(self.cols)] for _ in range(self.rows)]
        self.flagged = [[False for _ in range(self.cols)] for _ in range(self.rows)]
        self.adjacent = [[0 for _ in range(self.cols)] for _ in range(self.rows)]

        self.reset_button.config(text="🙂")
        self.update_counters()

        for child in self.board_frame.winfo_children():
            child.destroy()

        self.buttons = []
        for r in range(self.rows):
            row_buttons = []
            for c in range(self.cols):
                btn = tk.Button(
                    self.board_frame,
                    width=2,
                    height=1,
                    text="",
                    bg="#c0c0c0",
                    relief="raised",
                    bd=2,
                    font=("Segoe UI", 11, "bold"),
                    command=lambda rr=r, cc=c: self.on_left_click(rr, cc),
                )
                btn.grid(row=r, column=c)
                btn.bind("<Button-3>", lambda event, rr=r, cc=c: self.on_right_click(rr, cc))
                btn.bind("<Button-2>", lambda event, rr=r, cc=c: self.on_right_click(rr, cc))
                row_buttons.append(btn)
            self.buttons.append(row_buttons)

    def on_left_click(self, row: int, col: int) -> None:
        if self.game_over or self.flagged[row][col] or self.revealed[row][col]:
            return

        if not self.game_started:
            self.game_started = True
            self.place_mines((row, col))
            self.compute_adjacency()
            self.start_timer()

        if (row, col) in self.mines:
            self.show_mine_hit(row, col)
            self.lose_game()
            return

        self.reveal_area(row, col)
        self.check_win()

    def on_right_click(self, row: int, col: int) -> str:
        if self.game_over or self.revealed[row][col]:
            return "break"

        self.flagged[row][col] = not self.flagged[row][col]
        if self.flagged[row][col]:
            self.flags_used += 1
            self.buttons[row][col].config(text="⚑", fg="#CC0000")
        else:
            self.flags_used -= 1
            self.buttons[row][col].config(text="", fg="#000000")

        self.update_counters()
        self.check_win()
        return "break"

    def place_mines(self, safe_cell: tuple[int, int]) -> None:
        candidates = [
            (r, c)
            for r in range(self.rows)
            for c in range(self.cols)
            if (r, c) != safe_cell
        ]
        self.mines = set(random.sample(candidates, self.mine_total))

    def compute_adjacency(self) -> None:
        for r in range(self.rows):
            for c in range(self.cols):
                if (r, c) in self.mines:
                    self.adjacent[r][c] = -1
                    continue
                count = 0
                for rr, cc in self.neighbors(r, c):
                    if (rr, cc) in self.mines:
                        count += 1
                self.adjacent[r][c] = count

    def reveal_area(self, row: int, col: int) -> None:
        stack = [(row, col)]

        while stack:
            r, c = stack.pop()
            if self.revealed[r][c] or self.flagged[r][c]:
                continue

            self.revealed[r][c] = True
            btn = self.buttons[r][c]
            btn.config(relief="sunken", bd=1, state="disabled", bg="#d9d9d9")

            around = self.adjacent[r][c]
            if around > 0:
                btn.config(
                    text=str(around),
                    disabledforeground=self.NUMBER_COLORS.get(around, "#000000"),
                )
                continue

            for rr, cc in self.neighbors(r, c):
                if not self.revealed[rr][cc] and (rr, cc) not in self.mines:
                    stack.append((rr, cc))

    def lose_game(self) -> None:
        self.game_over = True
        self.reset_button.config(text="😵")
        self.stop_timer()

        for r in range(self.rows):
            for c in range(self.cols):
                btn = self.buttons[r][c]
                if (r, c) in self.mines:
                    if not self.flagged[r][c]:
                        btn.config(text="*", fg="#000000", bg="#f0f0f0")
                elif self.flagged[r][c]:
                    btn.config(text="X", fg="#AA0000")
                btn.config(state="disabled")

        messagebox.showinfo("Minesweeper", "Game over. Click the face to try again.")

    def show_mine_hit(self, row: int, col: int) -> None:
        btn = self.buttons[row][col]
        btn.config(text="*", fg="#000000", bg="#FF4040", relief="sunken", bd=1)

    def check_win(self) -> None:
        if self.game_over:
            return

        hidden_cells = 0
        for r in range(self.rows):
            for c in range(self.cols):
                if not self.revealed[r][c]:
                    hidden_cells += 1

        if hidden_cells != self.mine_total:
            return

        self.game_over = True
        self.reset_button.config(text="😎")
        self.stop_timer()

        for r, c in self.mines:
            if not self.flagged[r][c]:
                self.flagged[r][c] = True
                self.buttons[r][c].config(text="⚑", fg="#CC0000")

        self.flags_used = self.mine_total
        self.update_counters()
        messagebox.showinfo("Minesweeper", "You cleared the board!")

    def neighbors(self, row: int, col: int):
        for r in range(max(0, row - 1), min(self.rows, row + 2)):
            for c in range(max(0, col - 1), min(self.cols, col + 2)):
                if (r, c) != (row, col):
                    yield r, c

    def format_counter(self, value: int) -> str:
        value = max(-99, min(999, value))
        if value < 0:
            return f"-{abs(value):02d}"
        return f"{value:03d}"

    def update_counters(self) -> None:
        self.mine_counter.config(text=self.format_counter(self.mine_total - self.flags_used))
        self.timer_counter.config(text=self.format_counter(self.seconds))

    def start_timer(self) -> None:
        self.timer_job = self.root.after(1000, self.tick_timer)

    def tick_timer(self) -> None:
        if self.game_over:
            return

        self.seconds = min(self.seconds + 1, 999)
        self.update_counters()
        self.timer_job = self.root.after(1000, self.tick_timer)

    def stop_timer(self) -> None:
        if self.timer_job is not None:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None


if __name__ == "__main__":
    app_root = tk.Tk()
    app_root.resizable(False, False)
    MinesweeperGame(app_root)
    app_root.mainloop()
