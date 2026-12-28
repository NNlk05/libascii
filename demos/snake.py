import random

from libascii import Color, Game, Grid, ParticleSystem, draw_text
from libascii.renderers import Renderer

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

SNAKE_CHAR = "#"
FOOD_CHAR = "*"
SNAKE_COLOR = Color("green")
FOOD_COLOR = Color("red")
SCORE_COLOR = Color("white")
GAME_OVER_COLOR = Color("white")


def _sync_grid(target: Grid, source: Grid) -> None:
    cells: list[tuple[int, int, str, Color | None]] = []
    for y in range(target.height):
        target_chars = target.row_chars(y)
        target_colors = target.row_colors(y)
        source_chars = source.row_chars(y)
        source_colors = source.row_colors(y)
        for x in range(target.width):
            if (
                target_chars[x] != source_chars[x]
                or target_colors[x] != source_colors[x]
            ):
                cells.append((x, y, source_chars[x], source_colors[x]))
    if cells:
        target.set_many_unchecked(cells)


class SnakeGame:
    def __init__(
        self,
        width: int = 40,
        height: int = 20,
        fps: int = 10,
        renderer: Renderer | None = None,
    ) -> None:
        self.game = Game(
            width=width,
            height=height,
            title="Snake",
            fps=fps,
            renderer=renderer,
        )
        self._buffer = Grid(width, height)
        self.snake: list[tuple[int, int]] = [(5, 5), (4, 5), (3, 5)]
        self.direction = RIGHT
        self.food: tuple[int, int] | None = None
        self.score = 0
        self.game_over = False
        self.won = False
        self._direction_queue: list[tuple[int, int]] = []
        self.particles = ParticleSystem()
        self._bind_keys()
        self._spawn_food()

    def _bind_keys(self) -> None:
        self.game.on_key_down("Up", lambda _: self._queue_direction(UP))
        self.game.on_key_down("Down", lambda _: self._queue_direction(DOWN))
        self.game.on_key_down("Left", lambda _: self._queue_direction(LEFT))
        self.game.on_key_down("Right", lambda _: self._queue_direction(RIGHT))

    def _queue_direction(self, direction: tuple[int, int]) -> None:
        last = (
            self._direction_queue[-1]
            if self._direction_queue
            else self.direction
        )
        if direction == last or direction == (-last[0], -last[1]):
            return
        self._direction_queue.append(direction)
        del self._direction_queue[:-2]

    def _spawn_food(self) -> None:
        free_cells = [
            (x, y)
            for y in range(1, self.game.height)
            for x in range(self.game.width)
            if (x, y) not in self.snake
        ]
        if not free_cells:
            self.food = None
            self.won = True
            self.game_over = True
            return
        self.food = random.choice(free_cells)

    def _explode(self, x: int, y: int, color: Color) -> None:
        for _ in range(6):
            self.particles.emit(
                x + 0.5,
                y + 0.5,
                random.uniform(-1, 1),
                random.uniform(-1, 1),
                life=random.uniform(0.3, 0.7),
                char="*",
                color=color,
            )

    def _tick(self) -> None:
        if not self.game_over:
            if self._direction_queue:
                direction = self._direction_queue.pop(0)
                if direction != (
                    -self.direction[0],
                    -self.direction[1],
                ):
                    self.direction = direction
            head_x, head_y = self.snake[0]
            dir_x, dir_y = self.direction
            new_head = (head_x + dir_x, head_y + dir_y)
            eating = self.food is not None and new_head == self.food
            body = self.snake if eating else self.snake[:-1]
            if (
                new_head[0] < 0
                or new_head[0] >= self.game.width
                or new_head[1] < 0
                or new_head[1] >= self.game.height
                or new_head in body
            ):
                self.game_over = True
                self._explode(head_x, head_y, GAME_OVER_COLOR)
            else:
                self.snake.insert(0, new_head)
                if eating:
                    self.score += 10
                    self._explode(new_head[0], new_head[1], FOOD_COLOR)
                    self._spawn_food()
                else:
                    self.snake.pop()
        self.particles.update(1.0 / self.game.fps)
        self._render()

    def _render(self) -> None:
        self._buffer.clear()
        if self.food is not None:
            self._buffer.set(self.food[0], self.food[1], FOOD_CHAR, FOOD_COLOR)
        self.particles.draw(self._buffer)
        for segment in self.snake:
            if (
                0 <= segment[0] < self.game.width
                and 0 <= segment[1] < self.game.height
            ):
                self._buffer.set(
                    segment[0], segment[1], SNAKE_CHAR, SNAKE_COLOR
                )
        draw_text(
            self._buffer,
            0,
            0,
            [f"Score: {self.score}"],
            color=SCORE_COLOR,
        )
        if self.game_over:
            text = "YOU WIN" if self.won else "GAME OVER"
            x = max(0, (self.game.width - len(text)) // 2)
            y = max(1, min(self.game.height - 1, self.game.height // 2))
            y = min(max(0, y), self.game.height - 1)
            draw_text(
                self._buffer,
                x,
                y,
                [text],
                color=GAME_OVER_COLOR,
            )
        _sync_grid(self.game.grid, self._buffer)

    def run(self) -> None:
        self.game.run(self._tick)


if __name__ == "__main__":
    SnakeGame().run()
