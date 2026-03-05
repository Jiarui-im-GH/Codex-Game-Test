import random
import tkinter as tk


class SnakeGame:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Snake Game")
        self.cell_size = 20
        self.grid_width = 30
        self.grid_height = 30
        self.width_px = self.cell_size * self.grid_width
        self.height_px = self.cell_size * self.grid_height
        self.speed_ms = 120

        self.canvas = tk.Canvas(
            root,
            width=self.width_px,
            height=self.height_px,
            bg="#1e1e1e",
            highlightthickness=0,
        )
        self.canvas.pack()

        self.score_text_id = self.canvas.create_text(
            8,
            8,
            anchor="nw",
            fill="#f8f8f2",
            font=("Consolas", 14, "bold"),
            text="Score: 0",
        )
        self.game_over_text_id = None

        self.root.bind("<Up>", lambda _: self.set_direction((0, -1)))
        self.root.bind("<Down>", lambda _: self.set_direction((0, 1)))
        self.root.bind("<Left>", lambda _: self.set_direction((-1, 0)))
        self.root.bind("<Right>", lambda _: self.set_direction((1, 0)))
        self.root.bind("<r>", lambda _: self.restart())
        self.root.bind("<R>", lambda _: self.restart())

        self.after_id = None
        self.restart()

    def restart(self) -> None:
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

        self.score = 0
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.running = True

        mid_x = self.grid_width // 2
        mid_y = self.grid_height // 2
        self.snake = [(mid_x, mid_y), (mid_x - 1, mid_y), (mid_x - 2, mid_y)]
        self.food = self.spawn_food()

        self.canvas.delete("snake")
        self.canvas.delete("food")
        self.canvas.itemconfigure(self.score_text_id, text=f"Score: {self.score}")

        if self.game_over_text_id is not None:
            self.canvas.delete(self.game_over_text_id)
            self.game_over_text_id = None

        self.draw()
        self.tick()

    def set_direction(self, new_dir: tuple[int, int]) -> None:
        if not self.running:
            return
        dx, dy = self.direction
        ndx, ndy = new_dir
        if (dx + ndx, dy + ndy) == (0, 0):
            return
        self.next_direction = new_dir

    def spawn_food(self) -> tuple[int, int]:
        available = [
            (x, y)
            for x in range(self.grid_width)
            for y in range(self.grid_height)
            if (x, y) not in self.snake
        ]
        return random.choice(available)

    def tick(self) -> None:
        if not self.running:
            return

        self.direction = self.next_direction
        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        hit_wall = (
            new_head[0] < 0
            or new_head[0] >= self.grid_width
            or new_head[1] < 0
            or new_head[1] >= self.grid_height
        )
        hit_self = new_head in self.snake

        if hit_wall or hit_self:
            self.game_over()
            return

        self.snake.insert(0, new_head)
        if new_head == self.food:
            self.score += 1
            self.canvas.itemconfigure(self.score_text_id, text=f"Score: {self.score}")
            self.food = self.spawn_food()
        else:
            self.snake.pop()

        self.draw()
        self.after_id = self.root.after(self.speed_ms, self.tick)

    def draw(self) -> None:
        self.canvas.delete("snake")
        self.canvas.delete("food")

        fx, fy = self.food
        self.draw_cell(fx, fy, "#ff5555", "food")

        for index, (x, y) in enumerate(self.snake):
            color = "#50fa7b" if index == 0 else "#8be9fd"
            self.draw_cell(x, y, color, "snake")

    def draw_cell(self, x: int, y: int, color: str, tag: str) -> None:
        x1 = x * self.cell_size
        y1 = y * self.cell_size
        x2 = x1 + self.cell_size
        y2 = y1 + self.cell_size
        self.canvas.create_rectangle(
            x1 + 1,
            y1 + 1,
            x2 - 1,
            y2 - 1,
            fill=color,
            outline="",
            tags=tag,
        )

    def game_over(self) -> None:
        self.running = False
        self.game_over_text_id = self.canvas.create_text(
            self.width_px // 2,
            self.height_px // 2,
            fill="#f8f8f2",
            font=("Consolas", 20, "bold"),
            text=f"Game Over\nScore: {self.score}\nPress R to Restart",
            justify="center",
        )


def main() -> None:
    root = tk.Tk()
    SnakeGame(root)
    root.resizable(False, False)
    root.mainloop()


if __name__ == "__main__":
    main()
