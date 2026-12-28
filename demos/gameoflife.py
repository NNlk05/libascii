from libascii import Camera, Color, Game, Grid, ParticleSystem, draw_text
from libascii.renderers import Renderer

ALIVE = "█"
DEAD = " "
CURSOR_OUTLINE = "○"
CURSOR_FILLED = "●"

ALIVE_COLOR = Color("white")
CURSOR_COLOR = Color("white")
BIRTH_COLOR = Color("green")
DEATH_COLOR = Color("red")
WHITE_COLOR = Color("white")

LOGICAL_WIDTH = 40
LOGICAL_HEIGHT = 30
DISPLAY_WIDTH = 32
DISPLAY_HEIGHT = 16
VIEW_WIDTH = DISPLAY_WIDTH // 2
VIEW_HEIGHT = DISPLAY_HEIGHT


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


class GameOfLife:
    def __init__(self, renderer: Renderer | None = None) -> None:
        self.cx = LOGICAL_WIDTH // 2
        self.cy = LOGICAL_HEIGHT // 2
        self.paused = False
        self.generation = 0
        self.game = Game(
            DISPLAY_WIDTH,
            DISPLAY_HEIGHT,
            "Conway's Game of Life",
            fps=4,
            renderer=renderer,
        )
        self.grid = Grid(LOGICAL_WIDTH, LOGICAL_HEIGHT, DEAD)
        self.camera = Camera(
            VIEW_WIDTH, VIEW_HEIGHT, LOGICAL_WIDTH, LOGICAL_HEIGHT
        )
        self.camera.follow(self.cx, self.cy)
        self.particles = ParticleSystem()
        self._buffer = Grid(DISPLAY_WIDTH, DISPLAY_HEIGHT)
        self._bind_keys()

    def _bind_keys(self) -> None:
        self.game.on_key_down("Up", lambda _: self.move_cursor(0, -1))
        self.game.on_key_down("Down", lambda _: self.move_cursor(0, 1))
        self.game.on_key_down("Left", lambda _: self.move_cursor(-1, 0))
        self.game.on_key_down("Right", lambda _: self.move_cursor(1, 0))
        self.game.on_key_down("w", lambda _: self.move_cursor(0, -1))
        self.game.on_key_down("s", lambda _: self.move_cursor(0, 1))
        self.game.on_key_down("a", lambda _: self.move_cursor(-1, 0))
        self.game.on_key_down("d", lambda _: self.move_cursor(1, 0))
        self.game.on_key_down("space", lambda _: self.toggle_cell())
        self.game.on_key_down("Return", lambda _: self.toggle_pause())

    def get_cell(self, x: int, y: int) -> str:
        state, _ = self.grid.get(x, y)
        return state

    def set_cell(self, x: int, y: int, state: str) -> None:
        self.grid.set(x, y, state)

    def move_cursor(self, dx: int, dy: int) -> None:
        self.cx = max(0, min(LOGICAL_WIDTH - 1, self.cx + dx))
        self.cy = max(0, min(LOGICAL_HEIGHT - 1, self.cy + dy))
        self.camera.follow(self.cx, self.cy)

    def toggle_cell(self) -> None:
        state = self.get_cell(self.cx, self.cy)
        self.set_cell(self.cx, self.cy, DEAD if state == ALIVE else ALIVE)

    def toggle_pause(self) -> None:
        self.paused = not self.paused

    def tick(self) -> None:
        if self.paused:
            return
        content = self.grid.content
        changes: list[tuple[int, int, str]] = []
        for y in range(LOGICAL_HEIGHT):
            row = content[y]
            for x in range(LOGICAL_WIDTH):
                neighbors = 0
                for ny in range(max(0, y - 1), min(LOGICAL_HEIGHT, y + 2)):
                    neighbor_row = content[ny]
                    for nx in range(max(0, x - 1), min(LOGICAL_WIDTH, x + 2)):
                        if nx == x and ny == y:
                            continue
                        if neighbor_row[nx] == ALIVE:
                            neighbors += 1
                alive = row[x] == ALIVE
                if alive and neighbors not in (2, 3):
                    changes.append((x, y, DEAD))
                elif not alive and neighbors == 3:
                    changes.append((x, y, ALIVE))
        ox, oy = self.camera.offset
        for x, y, state in changes:
            self.set_cell(x, y, state)
            display_x = 2 * (x - ox)
            display_y = y - oy
            if (
                0 <= display_x < DISPLAY_WIDTH
                and 0 <= display_y < DISPLAY_HEIGHT
            ):
                if state == ALIVE:
                    self.particles.emit(
                        display_x + 0.5,
                        display_y + 0.5,
                        life=0.5,
                        char="*",
                        color=BIRTH_COLOR,
                    )
                else:
                    self.particles.emit(
                        display_x + 0.5,
                        display_y + 0.5,
                        life=0.5,
                        char="x",
                        color=DEATH_COLOR,
                    )
        self.generation += 1
        self.particles.update(1.0 / self.game.fps)

    def render(self) -> None:
        self._buffer.clear()
        ox, oy = self.camera.offset
        for y in range(oy, min(oy + VIEW_HEIGHT, LOGICAL_HEIGHT)):
            for x in range(ox, min(ox + VIEW_WIDTH, LOGICAL_WIDTH)):
                if self.get_cell(x, y) == DEAD:
                    continue
                display_x = 2 * (x - ox)
                display_y = y - oy
                if (
                    0 <= display_x < DISPLAY_WIDTH
                    and 0 <= display_y < DISPLAY_HEIGHT
                ):
                    self._buffer.set(display_x, display_y, ALIVE, ALIVE_COLOR)
                if (
                    0 <= display_x + 1 < DISPLAY_WIDTH
                    and 0 <= display_y < DISPLAY_HEIGHT
                ):
                    self._buffer.set(
                        display_x + 1, display_y, ALIVE, ALIVE_COLOR
                    )
        cursor_x = 2 * (self.cx - ox)
        cursor_y = self.cy - oy
        on_cell = self.get_cell(self.cx, self.cy) == ALIVE
        cursor_char = CURSOR_FILLED if on_cell else CURSOR_OUTLINE
        if 0 <= cursor_y < DISPLAY_HEIGHT:
            for display_x in (cursor_x, cursor_x + 1):
                if 0 <= display_x < DISPLAY_WIDTH:
                    self._buffer.set(
                        display_x, cursor_y, cursor_char, CURSOR_COLOR
                    )
        self.particles.draw(self._buffer)
        draw_text(
            self._buffer,
            0,
            0,
            [f"Gen: {self.generation}"],
            color=WHITE_COLOR,
        )
        if self.paused:
            draw_text(
                self._buffer,
                0,
                DISPLAY_HEIGHT - 1,
                ["PAUSED"],
                color=WHITE_COLOR,
                align_mode="center",
            )
        _sync_grid(self.game.grid, self._buffer)

    def _frame(self) -> None:
        self.tick()
        self.render()

    def run(self) -> None:
        self.game.run(self._frame)


def main() -> None:
    GameOfLife().run()


if __name__ == "__main__":
    main()
