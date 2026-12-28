from typing import override

import pytest

from libascii import Color, Game, Grid
from libascii.camera import Camera
from libascii.renderers import HeadlessRenderer


def _make_renderer() -> HeadlessRenderer:
    return HeadlessRenderer(10, 8, "test", Color("black"), Color("white"), 60)


class CountingRenderer(HeadlessRenderer):
    def __init__(self) -> None:
        super().__init__(10, 8, "test", Color("black"), Color("white"), 60)
        self.render_calls = 0
        self.regions: list[tuple[int, int, int, int] | None] = []

    @override
    def render(
        self,
        grid: Grid,
        camera: Camera | None = None,
        region: tuple[int, int, int, int] | None = None,
    ) -> None:
        self.render_calls += 1
        self.regions.append(region)
        super().render(grid, camera=camera, region=region)


class RecordingRenderer(HeadlessRenderer):
    def __init__(self) -> None:
        super().__init__(4, 3, "test", Color("black"), Color("white"), 60)
        self.events: list[str] = []

    @override
    def render(
        self,
        grid: Grid,
        camera: Camera | None = None,
        region: tuple[int, int, int, int] | None = None,
    ) -> None:
        self.events.append("render")
        super().render(grid, camera=camera, region=region)


class FailingRenderer(HeadlessRenderer):
    def __init__(self) -> None:
        super().__init__(10, 8, "test", Color("black"), Color("white"), 60)

    @override
    def start(self) -> None:
        msg = "start failed"
        raise RuntimeError(msg)


class KeyPumpingHeadless(HeadlessRenderer):
    def __init__(self) -> None:
        super().__init__(10, 8, "test", Color("black"), Color("white"), 60)
        self.game: Game | None = None

    @override
    def update(self) -> None:
        if self.game is not None:
            self.game.action_map.key_down("jump")
        super().update()


def test_game_initial_state() -> None:
    renderer = _make_renderer()
    game = Game(width=10, height=8, renderer=renderer)
    assert game.width == 10
    assert game.height == 8
    assert game.title == "libascii game"
    assert game.fps == 60
    assert game.show_debug is False
    assert game.started is False


def test_game_show_debug_default_false() -> None:
    renderer = _make_renderer()
    game = Game(width=10, height=8, renderer=renderer)
    assert game.show_debug is False


def test_game_show_debug_toggle() -> None:
    renderer = _make_renderer()
    game = Game(width=10, height=8, renderer=renderer)
    game.show_debug = True
    assert game.show_debug is True
    game.show_debug = False
    assert game.show_debug is False


def test_game_refresh_skips_when_clean() -> None:
    renderer = CountingRenderer()
    game = Game(width=10, height=8, renderer=renderer)
    game.refresh()
    assert renderer.render_calls == 0


def test_game_refresh_renders_when_dirty() -> None:
    renderer = CountingRenderer()
    game = Game(width=10, height=8, renderer=renderer)
    game.set(0, 0, "X")
    game.refresh()
    assert renderer.render_calls == 1


def test_game_refresh_skips_second_call_without_mutation() -> None:
    renderer = CountingRenderer()
    game = Game(width=10, height=8, renderer=renderer)
    game.set(0, 0, "X")
    game.refresh()
    game.refresh()
    assert renderer.render_calls == 1


def test_game_refresh_passes_dirty_region() -> None:
    renderer = CountingRenderer()
    game = Game(width=10, height=8, renderer=renderer)
    game.set(3, 2, "X")
    game.refresh()
    assert renderer.render_calls == 1
    assert renderer.regions[-1] == (3, 2, 1, 1)


def test_game_refresh_includes_debug_line_in_region() -> None:
    renderer = CountingRenderer()
    game = Game(width=10, height=8, renderer=renderer)
    game.show_debug = True
    game.set(0, 0, "X")
    game.refresh()
    assert renderer.render_calls >= 1
    assert renderer.last_overlay is not None
    assert "FPS=" in renderer.last_overlay
    assert "Grid=" in renderer.last_overlay
    assert "Mouse=" in renderer.last_overlay
    assert game.get(0, 7) == (" ", None)


def test_game_toggle_debug_off_clears_overlay_before_grid_repaint() -> None:
    renderer = HeadlessRenderer(
        5, 3, "test", Color("black"), Color("white"), 60
    )
    game = Game(width=5, height=3, renderer=renderer)
    game.set(1, 1, "X")
    game.show_debug = True
    game.refresh()
    assert renderer.last_overlay is not None
    assert "FPS=" in renderer.last_overlay
    game.show_debug = False
    game.refresh()
    assert renderer.last_overlay == ""
    assert renderer.last_grid is game.grid
    assert game.grid.dirty is False
    assert game.get(1, 1) == ("X", None)
    assert game.get(0, 2) == (" ", None)


def test_game_fps_setter_invalid_raises() -> None:
    renderer = _make_renderer()
    game = Game(width=10, height=8, renderer=renderer)
    try:
        game.fps = 0
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for fps <= 0")


def test_game_fps_setter_valid() -> None:
    renderer = _make_renderer()
    game = Game(width=10, height=8, renderer=renderer)
    game.fps = 30
    assert game.fps == 30


def test_game_bind_action_and_pressed() -> None:
    renderer = _make_renderer()
    game = Game(width=10, height=8, renderer=renderer)
    game.bind_action("jump", "space")
    assert game.is_pressed("jump") is False


def test_game_draw_shape() -> None:
    from libascii.shapes import Rectangle

    renderer = _make_renderer()
    game = Game(width=5, height=5, renderer=renderer)
    rect = Rectangle(3, 3, fill="#", border="+")
    game.draw(rect)
    assert game.get(0, 0) == ("+", None)
    assert game.get(1, 1) == ("#", None)


def test_game_set_and_get() -> None:
    renderer = _make_renderer()
    game = Game(width=5, height=5, renderer=renderer)
    game.set(2, 2, "X", Color("red"))
    char, color = game.get(2, 2)
    assert char == "X"
    assert color == Color("red")


def test_game_clear_sets_dirty() -> None:
    renderer = _make_renderer()
    game = Game(width=5, height=5, renderer=renderer)
    game.set(0, 0, "X")
    game.refresh()
    assert game.grid.dirty is False
    game.set(1, 1, "Y")
    game.clear()
    assert game.grid.dirty is True


def test_game_text() -> None:
    renderer = _make_renderer()
    game = Game(width=10, height=5, renderer=renderer)
    game.text(2, 2, "hello", Color("blue"))
    for i, ch in enumerate("hello"):
        char, color = game.get(2 + i, 2)
        assert char == ch
        assert color == Color("blue")


def test_game_context_manager() -> None:
    renderer = _make_renderer()
    with Game(width=5, height=5, renderer=renderer) as game:
        assert game.started is True
        game.set(0, 0, "X")
        game.refresh()
    assert game.started is False
    assert game._running is False


def test_game_grid_dirty_after_set() -> None:
    renderer = _make_renderer()
    game = Game(width=5, height=5, renderer=renderer)
    assert game.grid.dirty is False
    game.set(0, 0, "X")
    assert game.grid.dirty is True


def test_game_action_bind_validation() -> None:
    renderer = _make_renderer()
    game = Game(width=10, height=8, renderer=renderer)
    with pytest.raises(ValueError):
        game.bind_action("bad", "ctrl")
    assert game.action_map.get_keybinding("bad") is None
    game.bind_action("jump", "space")
    assert game.action_map.get_keybinding("jump") == "space"
    assert len(renderer._key_down_bindings) == 1
    assert len(renderer._key_up_bindings) == 1
    down_callback = renderer._key_down_bindings[0][1]
    game.unbind_action("jump")
    assert game.action_map.get_keybinding("jump") is None
    assert renderer._key_down_bindings == []
    assert renderer._key_up_bindings == []
    down_callback("space")
    assert game.is_pressed("jump") is False


def test_game_release_all() -> None:
    renderer = _make_renderer()
    game = Game(width=10, height=8, renderer=renderer)
    game.bind_action("jump", "space")
    game.action_map.key_down("jump")
    assert game.is_pressed("jump") is True
    game.release_all()
    assert game.is_pressed("jump") is False
    assert game.action_map.get_keybinding("jump") == "space"


def test_game_camera_invalidates_dirty() -> None:
    renderer = CountingRenderer()
    camera = Camera(5, 4, 10, 10)
    game = Game(width=10, height=8, renderer=renderer, camera=camera)
    game.set(0, 0, "X")
    game.refresh()
    assert renderer.render_calls == 1
    camera.follow(9, 9)
    game.refresh()
    assert renderer.render_calls == 2
    assert renderer.regions[-1] == (0, 0, 10, 8)
    game.refresh()
    assert renderer.render_calls == 2


def test_game_camera_setter_marks_dirty_and_validates() -> None:
    renderer = _make_renderer()
    game = Game(width=10, height=8, renderer=renderer)
    camera = Camera(5, 4, 10, 10)
    game.camera = camera
    assert game.camera is camera
    assert game.grid.dirty is True
    game.refresh()
    assert game.grid.dirty is False
    game.set_camera(None)
    assert game.camera is None
    assert game.grid.dirty is True
    with pytest.raises(TypeError):
        setattr(game, "camera", "bad")


def test_game_title_property_updates_renderer() -> None:
    renderer = _make_renderer()
    game = Game(width=10, height=8, renderer=renderer)
    game.title = "new"
    assert game.title == "new"
    assert renderer.title == "new"


def test_game_width_height_resize_preserves_cells_and_size() -> None:
    renderer = _make_renderer()
    game = Game(width=5, height=5, renderer=renderer)
    game.set(1, 1, "X")
    game.width = 7
    assert game.width == 7
    assert game.grid.width == 7
    assert game.get(1, 1) == ("X", None)
    assert renderer.width == 7
    game.height = 3
    assert game.height == 3
    assert game.grid.height == 3
    assert game.get(1, 1) == ("X", None)
    assert renderer.height == 3
    with pytest.raises(ValueError):
        game.width = 0
    assert game.width == 7
    assert game.grid.width == 7
    assert renderer.width == 7


def test_game_font_size_validates() -> None:
    renderer = _make_renderer()
    game = Game(width=10, height=8, renderer=renderer)
    game.font_size = 14
    assert game.font_size == 14
    assert renderer.font_size == 14
    with pytest.raises(ValueError):
        game.font_size = 0
    assert game.font_size == 14


def test_game_off_wrappers_remove_callbacks() -> None:
    renderer = _make_renderer()
    game = Game(width=10, height=8, renderer=renderer)

    def on_key(_key: str) -> None:
        return None

    def on_mouse(_pos: tuple[int, int]) -> None:
        return None

    def on_frame_cb() -> None:
        return None

    game.on_key_down("space", on_key)
    assert ("space", on_key) in renderer._key_down_bindings
    game.off_key_down("space", on_key)
    assert ("space", on_key) not in renderer._key_down_bindings

    game.on_mouse_down(on_mouse)
    assert on_mouse in renderer._mouse_down_bindings
    game.off_mouse_down(on_mouse)
    assert on_mouse not in renderer._mouse_down_bindings

    game.on_frame(on_frame_cb)
    assert on_frame_cb in renderer._frame_bindings
    game.off_frame(on_frame_cb)
    assert on_frame_cb not in renderer._frame_bindings


def test_game_start_failure_rolls_back_flags() -> None:
    renderer = FailingRenderer()
    game = Game(width=10, height=8, renderer=renderer)
    with pytest.raises(RuntimeError):
        game.start()
    assert game.started is False
    assert game._running is False
    assert renderer._running is False


def test_game_run_order_and_final_refresh() -> None:
    renderer = RecordingRenderer()
    game = Game(width=4, height=3, renderer=renderer)

    def frame() -> None:
        game.set(0, 0, "X")
        renderer.events.append("frame")

    def callback() -> None:
        renderer.events.append("callback")
        game.stop()

    game.on_frame(frame)
    game.run(callback)
    assert renderer.events[0] == "frame"
    assert renderer.events[1] == "callback"
    assert game.started is False
    game.refresh()
    assert renderer.last_grid is game.grid
    assert game.grid.dirty is False


def test_game_run_callbacks_first_order_action_tick() -> None:
    renderer = KeyPumpingHeadless()
    game = Game(width=10, height=8, renderer=renderer)
    renderer.game = game
    game.bind_action("jump", "space")
    seen: list[bool] = []

    def callback() -> None:
        seen.append(game.was_pressed("jump"))

    game.on_frame(callback)
    game.start()
    renderer.update()
    assert seen == [True]
    game.stop()
