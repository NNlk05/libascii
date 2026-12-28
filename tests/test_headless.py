from typing import Any, cast, override

import pytest

from libascii import Color, Game, Grid
from libascii.camera import Camera
from libascii.renderers import HeadlessRenderer


def _make_renderer() -> HeadlessRenderer:
    return HeadlessRenderer(5, 3, "test", Color("black"), Color("white"), 60)


def test_font_size_stored() -> None:
    assert _make_renderer().font_size == 10


@pytest.mark.parametrize(
    "kwargs",
    [
        {"width": 0},
        {"height": -1},
        {"fps": 0},
        {"font_size": 0},
        {"fps": True},
    ],
)
def test_constructor_validates_inputs(kwargs: dict[str, Any]) -> None:
    params: dict[str, Any] = {
        "width": 5,
        "height": 3,
        "title": "test",
        "default_bg": Color("black"),
        "default_fg": Color("white"),
        "fps": 60,
    }
    params.update(kwargs)
    with pytest.raises(ValueError):
        HeadlessRenderer(**cast(Any, params))


def test_render_records_camera_snapshot() -> None:
    renderer = _make_renderer()
    grid = Grid(5, 3)
    camera = Camera(4, 2, 10, 10)
    camera.set_offset(2, 3)
    renderer.render(grid, camera=camera)
    assert renderer.last_camera == ((2, 3), 4, 2)
    renderer.render(grid)
    assert renderer.last_camera is None


def test_render_overlay_records_text() -> None:
    renderer = _make_renderer()
    renderer.render_overlay("DBG")
    assert renderer.last_overlay == "DBG"
    renderer.render_overlay("")
    assert renderer.last_overlay == ""


def test_stop_clears_all_snapshots() -> None:
    renderer = _make_renderer()
    grid = Grid(5, 3)
    camera = Camera(4, 2, 10, 10)
    renderer.render(grid, camera=camera)
    renderer.render_overlay("DBG")
    renderer.start()
    renderer.stop()
    assert renderer.last_grid is None
    assert renderer.last_region is None
    assert renderer.last_camera is None
    assert renderer.last_overlay is None
    assert renderer.is_running is False


def test_is_running_property() -> None:
    renderer = _make_renderer()
    assert renderer.is_running is False
    renderer.start()
    assert renderer.is_running is True
    renderer.stop()
    assert renderer.is_running is False


def test_set_size_validates() -> None:
    renderer = _make_renderer()
    with pytest.raises(ValueError):
        renderer.set_size(0, 2)
    with pytest.raises(ValueError):
        renderer.set_size(2, -1)
    renderer.set_size(6, 4)
    assert renderer.width == 6
    assert renderer.height == 4


def test_update_frame_callbacks_only_when_running_and_propagates() -> None:
    renderer = _make_renderer()
    calls: list[int] = []
    renderer.on_frame(lambda: calls.append(1))
    renderer.update()
    assert calls == []
    renderer.start()
    renderer.update()
    assert calls == [1]

    calls.clear()
    renderer.start()

    def fail() -> None:
        raise RuntimeError("boom")

    renderer.on_frame(fail)
    with pytest.raises(RuntimeError, match="boom"):
        renderer.update()
    renderer.stop()
    renderer.update()
    assert calls == [1]


def test_update_multiple_callbacks_order_and_mutation() -> None:
    renderer = _make_renderer()
    calls: list[str] = []
    added = False
    c2_called = False

    def c3() -> None:
        calls.append("c3")

    def c1() -> None:
        nonlocal added
        if added:
            return
        added = True
        calls.append("c1")
        renderer.on_frame(c3)

    def c2() -> None:
        nonlocal c2_called
        if c2_called:
            return
        c2_called = True
        calls.append("c2")

    renderer.on_frame(c1)
    renderer.on_frame(c2)
    renderer.start()
    renderer.update()
    assert calls == ["c1", "c2"]
    renderer.update()
    assert calls == ["c1", "c2", "c3"]
    renderer.stop()


def test_start_stop() -> None:
    renderer = _make_renderer()
    renderer.start()
    assert renderer._running is True
    renderer.stop()
    assert renderer._running is False


def test_render_stores_last_grid() -> None:
    renderer = _make_renderer()
    grid = Grid(5, 3)
    renderer.render(grid)
    assert renderer.last_grid is grid


def test_set_title() -> None:
    renderer = _make_renderer()
    renderer.set_title("new title")
    assert renderer.title == "new title"


def test_set_size() -> None:
    renderer = _make_renderer()
    renderer.set_size(10, 7)
    assert renderer.width == 10
    assert renderer.height == 7


def test_set_fps() -> None:
    renderer = _make_renderer()
    renderer.set_fps(30)
    assert renderer._fps == 30


def test_set_fps_invalid_raises() -> None:
    renderer = _make_renderer()
    try:
        renderer.set_fps(0)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for fps <= 0")


def test_tick_invokes_frame_callbacks() -> None:
    renderer = _make_renderer()
    calls: list[int] = []
    renderer.on_frame(lambda: calls.append(1))
    renderer.start()
    renderer.tick()
    assert calls == [1]


def test_tick_when_not_running_does_not_invoke() -> None:
    renderer = _make_renderer()
    calls: list[int] = []
    renderer.on_frame(lambda: calls.append(1))
    renderer.tick()
    assert calls == []


def test_last_grid_after_game_refresh() -> None:
    renderer = _make_renderer()
    game = Game(width=5, height=3, renderer=renderer)
    game.set(0, 0, "X")
    game.refresh()
    assert renderer.last_grid is game.grid
    char, _ = renderer.last_grid.get(0, 0)
    assert char == "X"


def test_last_grid_after_direct_render() -> None:
    renderer = _make_renderer()
    grid = Grid(5, 3)
    grid.set(2, 1, "Z")
    renderer.render(grid)
    assert renderer.last_grid is grid
    char, _ = renderer.last_grid.get(2, 1)
    assert char == "Z"


def test_refresh_skips_render_when_clean() -> None:
    class CountingRenderer(HeadlessRenderer):
        def __init__(self) -> None:
            super().__init__(5, 3, "test", Color("black"), Color("white"), 60)
            self.render_calls = 0

        @override
        def render(
            self,
            grid: Grid,
            camera: Camera | None = None,
            region: tuple[int, int, int, int] | None = None,
        ) -> None:
            self.render_calls += 1
            super().render(grid, camera=camera, region=region)

    renderer = CountingRenderer()
    game = Game(width=5, height=3, renderer=renderer)
    game.set(0, 0, "X")
    game.refresh()
    assert renderer.render_calls == 1
    game.refresh()
    assert renderer.render_calls == 1

    game.set(1, 1, "Y")
    game.refresh()
    assert renderer.render_calls == 2
