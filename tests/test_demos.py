from __future__ import annotations

import importlib.util
from pathlib import Path
import types

from libascii import Color
from libascii.renderers import HeadlessRenderer

DEMOS_DIR = Path(__file__).resolve().parent.parent / "demos"


def _load_demo(name: str) -> types.ModuleType:
    path = DEMOS_DIR / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"_demo_{name}", path)
    assert spec is not None
    loader = spec.loader
    assert loader is not None
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


def _headless(width: int, height: int, fps: int) -> HeadlessRenderer:
    return HeadlessRenderer(
        width, height, "test", Color("black"), Color("white"), fps
    )


def test_snake_constructs_and_spawns_food_in_bounds() -> None:
    snake = _load_demo("snake")
    game = snake.SnakeGame(renderer=_headless(40, 20, 10))
    assert game.food is not None
    food = game.food
    assert 1 <= food[1] < 20
    assert 0 <= food[0] < 40
    assert food not in game.snake


def test_snake_full_board_sets_won_state() -> None:
    snake = _load_demo("snake")
    game = snake.SnakeGame(width=2, height=2, renderer=_headless(2, 2, 10))
    game.snake = [(0, 1), (1, 1)]
    game._spawn_food()
    assert game.food is None
    assert game.won is True
    assert game.game_over is True
    tiny = snake.SnakeGame(width=1, height=1, renderer=_headless(1, 1, 10))
    assert tiny.food is None
    assert tiny.won is True
    assert tiny.game_over is True


def test_snake_moving_into_vacating_tail_is_allowed() -> None:
    snake = _load_demo("snake")
    game = snake.SnakeGame(renderer=_headless(40, 20, 10))
    game.snake = [(1, 1), (2, 1), (2, 2), (1, 2)]
    game.direction = snake.DOWN
    game.food = None
    game._direction_queue = []
    game._tick()
    assert game.game_over is False
    assert game.snake[0] == (1, 2)
    assert len(game.snake) == 4


def test_snake_direction_queue_rejects_reverse_and_limits() -> None:
    snake = _load_demo("snake")
    game = snake.SnakeGame(renderer=_headless(40, 20, 10))
    game.direction = snake.RIGHT
    game._direction_queue = []
    game._queue_direction(snake.LEFT)
    assert game._direction_queue == []
    game._queue_direction(snake.RIGHT)
    assert game._direction_queue == []
    game._queue_direction(snake.UP)
    assert game._direction_queue == [snake.UP]
    game._queue_direction(snake.DOWN)
    assert game._direction_queue == [snake.UP]
    game._queue_direction(snake.LEFT)
    assert game._direction_queue == [snake.UP, snake.LEFT]
    game._queue_direction(snake.LEFT)
    assert game._direction_queue == [snake.UP, snake.LEFT]
    game._queue_direction(snake.RIGHT)
    assert game._direction_queue == [snake.UP, snake.LEFT]
    assert len(game._direction_queue) <= 2


def test_snake_small_board_render_no_crash() -> None:
    snake = _load_demo("snake")
    for width, height, won in ((2, 2, False), (4, 2, True)):
        game = snake.SnakeGame(
            width=width,
            height=height,
            renderer=_headless(width, height, 10),
        )
        game.game_over = True
        game.won = won
        game._render()


def test_snake_uses_key_down_callbacks() -> None:
    snake = _load_demo("snake")
    game = snake.SnakeGame(renderer=_headless(40, 20, 10))
    bindings = [
        binding for binding, _ in game.game.renderer._key_down_bindings
    ]
    for key in ("Up", "Down", "Left", "Right"):
        assert key in bindings
    assert game.game.action_map.bound_actions() == []


def test_gameoflife_initial_toggle_and_render_no_index_error() -> None:
    life = _load_demo("gameoflife")
    game = life.GameOfLife(renderer=_headless(32, 16, 4))
    assert game.cx == 20
    assert game.cy == 15
    assert game.camera.offset == (13, 8)
    game.toggle_cell()
    game.render()
    dx = 2 * (game.cx - game.camera.offset[0])
    dy = game.cy - game.camera.offset[1]
    assert game.game.get(dx, dy)[0] == life.CURSOR_FILLED
    assert game.game.get(dx + 1, dy)[0] == life.CURSOR_FILLED
    game.toggle_cell()
    game.render()
    assert game.game.get(dx, dy)[0] == life.CURSOR_OUTLINE
    assert game.game.get(dx + 1, dy)[0] == life.CURSOR_OUTLINE
    game.set_cell(28, 15, life.ALIVE)
    game.render()
    assert game.game.get(30, 7)[0] == life.ALIVE
    assert game.game.get(31, 7)[0] == life.ALIVE


def test_gameoflife_pause_freezes_simulation_and_particles() -> None:
    life = _load_demo("gameoflife")
    game = life.GameOfLife(renderer=_headless(32, 16, 4))
    game.particles.emit(1.0, 1.0, 0.0, 0.0, life=1.0)
    particle = game.particles.particles[0]
    initial_life = particle.life
    game.paused = True
    generation = game.generation
    game.tick()
    assert game.generation == generation
    assert particle.life == initial_life
    game.render()
    assert particle.life == initial_life
    game.paused = False
    game.tick()
    assert game.generation == generation + 1
    assert particle.life < initial_life


def test_gameoflife_toggles_bound_key_down() -> None:
    life = _load_demo("gameoflife")
    game = life.GameOfLife(renderer=_headless(32, 16, 4))
    bindings = dict(game.game.renderer._key_down_bindings)
    keys = (
        "space",
        "Return",
        "Up",
        "Down",
        "Left",
        "Right",
        "w",
        "s",
        "a",
        "d",
    )
    for key in keys:
        assert key in bindings
    before = game.get_cell(game.cx, game.cy)
    bindings["space"]("space")
    assert game.get_cell(game.cx, game.cy) != before
    paused = game.paused
    bindings["Return"]("Return")
    assert game.paused is not paused
    old_cx = game.cx
    bindings["a"]("a")
    assert game.cx == old_cx - 1


def test_gameoflife_move_cursor_clamps_and_camera_follows() -> None:
    life = _load_demo("gameoflife")
    game = life.GameOfLife(renderer=_headless(32, 16, 4))
    game.cx = 0
    game.cy = 0
    game.move_cursor(-1, -1)
    assert (game.cx, game.cy) == (0, 0)
    assert game.camera.offset == (0, 0)
    game.move_cursor(1000, 1000)
    assert (game.cx, game.cy) == (39, 29)
    assert game.camera.offset == (24, 14)
    game.move_cursor(-1000, -1000)
    assert (game.cx, game.cy) == (0, 0)
    assert game.camera.offset == (0, 0)


def test_tetris_headless_construct_bindings_and_tick() -> None:
    tetris = _load_demo("tetris")
    renderer = _headless(tetris.DISP_W, tetris.DISP_H, 10)
    game = tetris.Tetris(renderer=renderer)
    assert game.game.action_map.get_keybinding("hard_drop") == "space"
    assert game.piece_type in tetris.PIECE_NAMES
    height = len(game.board)
    width = len(game.board[0])
    for _ in range(5):
        game._tick()
    assert len(game.board) == height
    assert all(len(row) == width for row in game.board)
    assert height == tetris.BOARD_H
    assert width == tetris.BOARD_W
    game._render()
    assert game.game.get(0, 0)[0] == "#"
    assert game.game.get(tetris.BOARD_W + 1, tetris.BOARD_H + 1)[0] == "#"


def test_tetris_game_over_tick_keeps_board_and_no_crash() -> None:
    tetris = _load_demo("tetris")
    game = tetris.Tetris(renderer=_headless(tetris.DISP_W, tetris.DISP_H, 10))
    game.game_over = True
    game.board[0][0] = Color("red")
    game._tick()
    assert game.board[0][0] == Color("red")
    game._render()
    assert game.board[0][0] == Color("red")
    assert game.game.get(1, 1) == ("#", Color("red"))


def test_tetris_quit_handled_before_game_over() -> None:
    tetris = _load_demo("tetris")
    game = tetris.Tetris(renderer=_headless(tetris.DISP_W, tetris.DISP_H, 10))
    game.game.start()
    game.game_over = True
    game.game.action_map.key_down("quit")
    game.game.action_map.tick()
    game._tick()
    assert game.game.started is False
    assert game.game._running is False
    game.game.stop()


def test_tetris_valid_rejects_negative_y() -> None:
    tetris = _load_demo("tetris")
    game = tetris.Tetris(renderer=_headless(tetris.DISP_W, tetris.DISP_H, 10))
    assert game._valid([(0, -1)], 0, 0) is False
    assert game._valid([(0, 0)], 0, 0) is True


def test_tetris_lock_resets_drop_timer_and_guards_game_over() -> None:
    tetris = _load_demo("tetris")
    game = tetris.Tetris(renderer=_headless(tetris.DISP_W, tetris.DISP_H, 10))
    game.drop_timer = 0.9
    game._lock()
    assert game.drop_timer == 0.0
    game.game_over = True
    game.board[0][0] = Color("red")
    game.drop_timer = 0.37
    game._lock()
    assert game.board[0][0] == Color("red")
    assert game.drop_timer == 0.37


def test_tetris_rotation_uses_stored_type_and_kicks() -> None:
    tetris = _load_demo("tetris")
    game = tetris.Tetris(renderer=_headless(tetris.DISP_W, tetris.DISP_H, 10))
    game.piece_type = "I"
    game.rotation_index = 0
    game.piece_cells = list(tetris.PIECES["I"][0])
    game.piece_x = tetris.BOARD_W // 2 - 2
    game.piece_y = 0
    game._rotate()
    assert game.piece_type == "I"
    assert game.rotation_index == 1
    assert game._valid(game.piece_cells, game.piece_x, game.piece_y)
    game.rotation_index = 0
    game.piece_cells = list(tetris.PIECES["I"][0])
    game.piece_x = 0
    game.piece_y = 0
    game._rotate()
    assert game.piece_type == "I"
    assert game.rotation_index == 1
    assert game._valid(game.piece_cells, game.piece_x, game.piece_y)
    game.rotation_index = 1
    game.piece_cells = list(tetris.PIECES["I"][1])
    game.piece_x = tetris.BOARD_W - 2
    game.piece_y = 0
    game._rotate()
    assert game.rotation_index == 2
    assert game.piece_x == tetris.BOARD_W - 4
    assert game._valid(game.piece_cells, game.piece_x, game.piece_y)


def test_tetris_hard_drop_locks_and_resets() -> None:
    tetris = _load_demo("tetris")
    game = tetris.Tetris(renderer=_headless(tetris.DISP_W, tetris.DISP_H, 10))
    game._hard_drop()
    assert game.drop_timer == 0.0
    assert any(cell is not None for row in game.board for cell in row)
