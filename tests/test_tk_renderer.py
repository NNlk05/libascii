from __future__ import annotations

import threading
from collections.abc import Callable
from types import SimpleNamespace
from typing import Any, cast

import pytest

import libascii.renderers.tk as tk_renderer_module
from libascii import Camera, Color, Grid
from libascii.renderers.tk import TkRenderer


class FakeArea:
    def __init__(self) -> None:
        self.lines: list[str] = []
        self.ops: list[tuple[object, ...]] = []
        self.tags: list[tuple[str, str, str]] = []
        self.removed_tags: list[tuple[str, str, str]] = []
        self.active_tags: set[tuple[str, str, str]] = set()
        self.configured_tags: set[str] = set()
        self.bindings: dict[str, Any] = {}
        self.destroyed: bool = False
        self.config_values: dict[str, object] = {}
        self.index_result: str = "1.0"

    @property
    def text(self) -> str:
        return "\n".join(self.lines)

    def _parse_pos(self, spec: str) -> tuple[int, int | None]:
        line_s, _, col_s = spec.partition(".")
        line = int(line_s)
        if col_s == "end":
            return line, None
        return line, int(col_s)

    def delete(self, start: str, end: str) -> None:
        self.ops.append(("delete", start, end))
        if start == "1.0" and end == "end":
            self.lines.clear()
            return
        start_line, start_col = self._parse_pos(start)
        end_line, end_col = self._parse_pos(end)
        if not self.lines:
            return
        if start_line == end_line:
            idx = start_line - 1
            if idx < 0 or idx >= len(self.lines):
                return
            line = self.lines[idx]
            s_col = len(line) if start_col is None else start_col
            e_col = len(line) if end_col is None else end_col
            self.lines[idx] = line[:s_col] + line[e_col:]
            return
        s_idx = start_line - 1
        e_idx = end_line - 1
        if s_idx < 0 or e_idx >= len(self.lines) or s_idx > e_idx:
            return
        s_line = self.lines[s_idx]
        e_line = self.lines[e_idx]
        s_col = len(s_line) if start_col is None else start_col
        e_col = len(e_line) if end_col is None else end_col
        self.lines[s_idx : e_idx + 1] = [s_line[:s_col] + e_line[e_col:]]

    def insert(self, index: str, text: str) -> None:
        self.ops.append(("insert", index, text))
        if index == "1.0" and not self.lines:
            parts = text.split("\n")
            if text.endswith("\n"):
                parts = parts[:-1]
            self.lines[:] = parts
            return
        line_no, col_val = self._parse_pos(index)
        idx = line_no - 1
        while len(self.lines) <= idx:
            self.lines.append("")
        line = self.lines[idx]
        col = len(line) if col_val is None else col_val
        if col > len(line):
            col = len(line)
        self.lines[idx] = line[:col] + text + line[col:]

    def tag_config(self, tag: str, **kwargs: object) -> None:
        self.configured_tags.add(tag)
        self.ops.append(("tag_config", tag, tuple(sorted(kwargs.items()))))

    def tag_add(self, tag: str, start: str, end: str) -> None:
        entry = (tag, start, end)
        self.tags.append(entry)
        self.active_tags.add(entry)
        self.ops.append(("tag_add", tag, start, end))

    def tag_remove(self, tag: str, start: str, end: str) -> None:
        entry = (tag, start, end)
        self.removed_tags.append(entry)
        self.active_tags.discard(entry)
        self.ops.append(("tag_remove", tag, start, end))

    def config(self, **kwargs: object) -> None:
        self.config_values.update(kwargs)
        self.ops.append(("config", tuple(sorted(kwargs.items()))))

    def pack(self) -> None:
        pass

    def focus_set(self) -> None:
        self.ops.append(("focus_set",))

    def bind(self, event: str, callback: Callable[..., object]) -> None:
        self.bindings[event] = callback

    def destroy(self) -> None:
        self.destroyed = True

    def index(self, spec: str) -> str:
        return self.index_result


class FakeRoot:
    def __init__(self) -> None:
        self.titles: list[str] = []
        self.protocols: dict[str, Callable[[], None]] = {}
        self.update_calls: int = 0
        self.destroyed: bool = False
        self.update_error: Exception | None = None

    def title(self, title: str) -> None:
        self.titles.append(title)

    def protocol(self, name: str, callback: Callable[[], None]) -> None:
        self.protocols[name] = callback

    def update(self) -> None:
        if self.update_error is not None:
            raise self.update_error
        self.update_calls += 1

    def destroy(self) -> None:
        self.destroyed = True


def _make_renderer() -> TkRenderer:
    return TkRenderer(4, 2, "test", Color("black"), Color("white"), 60)


def _attach_area(renderer: TkRenderer) -> FakeArea:
    area = FakeArea()
    renderer.area = cast(Any, area)
    renderer._running = True
    return area


def _install_fake_tk(
    monkeypatch: pytest.MonkeyPatch,
) -> tuple[list[FakeRoot], list[FakeArea]]:
    roots: list[FakeRoot] = []
    areas: list[FakeArea] = []
    tk_module = tk_renderer_module.tk

    def make_root() -> FakeRoot:
        root = FakeRoot()
        roots.append(root)
        return root

    def make_text(_root: object, **_kwargs: object) -> FakeArea:
        area = FakeArea()
        areas.append(area)
        return area

    monkeypatch.setattr(tk_module, "Tk", make_root)
    monkeypatch.setattr(tk_module, "Text", make_text)
    return roots, areas


@pytest.mark.parametrize(
    "kwargs",
    [
        {"width": 0},
        {"width": -1},
        {"width": True},
        {"width": 1.5},
        {"height": 0},
        {"height": -2},
        {"height": False},
        {"height": 2.5},
        {"fps": 0},
        {"fps": -1},
        {"fps": True},
        {"fps": 60.0},
        {"font_size": 0},
        {"font_size": -1},
        {"font_size": False},
        {"font_size": 10.0},
    ],
)
def test_constructor_validates_inputs(kwargs: dict[str, Any]) -> None:
    params: dict[str, Any] = {
        "width": 4,
        "height": 2,
        "title": "test",
        "default_bg": Color("black"),
        "default_fg": Color("white"),
        "fps": 60,
    }
    params.update(kwargs)
    with pytest.raises(ValueError):
        TkRenderer(**cast(Any, params))


def test_constructor_valid_does_not_create_tk_root() -> None:
    renderer = _make_renderer()
    assert renderer.root is None
    assert renderer.area is None
    assert renderer.is_running is False
    assert renderer.width == 4
    assert renderer.height == 2
    assert renderer.font_size == 10
    custom = TkRenderer(4, 2, "test", Color("black"), Color("white"), 60, 14)
    assert custom.font_size == 14
    assert custom.root is None
    assert custom.area is None


def test_view_geometry_without_and_with_camera() -> None:
    renderer = _make_renderer()
    grid = Grid(5, 4)
    assert renderer._view_geometry(grid, None) == (0, 0, 5, 4)
    camera = Camera(3, 2, 5, 4)
    camera.set_offset(1, 2)
    assert renderer._view_geometry(grid, camera) == (1, 2, 3, 2)


def test_view_rows_without_and_with_camera() -> None:
    renderer = _make_renderer()
    grid = Grid(3, 2)
    red = Color("red")
    blue = Color("blue")
    grid.set(0, 0, "A", red)
    grid.set(1, 0, "B")
    grid.set(2, 1, "C", blue)
    rows, colors = renderer._view_rows(grid, None)
    assert rows == [["A", "B", " "], [" ", " ", "C"]]
    assert colors == [[red, None, None], [None, None, blue]]
    camera = Camera(2, 2, 3, 2)
    camera.set_offset(1, 0)
    rows, colors = renderer._view_rows(grid, camera)
    assert rows == [["B", " "], [" ", "C"]]
    assert colors == [[None, None], [None, blue]]


def test_view_rows_camera_viewport_larger_than_grid_pads() -> None:
    renderer = _make_renderer()
    grid = Grid(2, 2)
    red = Color("red")
    grid.set(0, 0, "A", red)
    grid.set(1, 0, "B")
    grid.set(0, 1, "C")
    grid.set(1, 1, "D")
    camera = Camera(4, 3, 2, 2)
    rows, colors = renderer._view_rows(grid, camera)
    assert rows == [
        ["A", "B", " ", " "],
        ["C", "D", " ", " "],
        [" ", " ", " ", " "],
    ]
    assert colors == [
        [red, None, None, None],
        [None, None, None, None],
        [None, None, None, None],
    ]


def test_render_full_and_clean_diff() -> None:
    renderer = _make_renderer()
    area = _attach_area(renderer)
    grid = Grid(3, 2)
    red = Color("red")
    grid.set(0, 0, "A", red)
    grid.set(1, 0, "B")
    grid.set(2, 0, "C")
    grid.set(0, 1, "D")
    grid.set(1, 1, "E")
    grid.set(2, 1, "F")
    renderer.render(grid)
    assert area.lines == ["ABC", "DEF"]
    assert ("red", "1.0", "1.1") in area.tags
    assert "red" in area.configured_tags
    assert renderer._row_cache == ["ABC", "DEF"]
    assert renderer._color_cache[0][0] == red
    area.ops.clear()
    grid.mark_clean()
    renderer.render(grid)
    assert area.lines == ["ABC", "DEF"]
    assert area.ops == []


def test_render_region_without_camera_updates_only_region_slice() -> None:
    renderer = _make_renderer()
    area = _attach_area(renderer)
    grid = Grid(4, 4)
    renderer.render(grid)
    area.ops.clear()
    render_key = renderer._render_key
    grid.set(1, 1, "X")
    renderer.render(grid, region=(1, 1, 2, 1))
    assert area.lines == [
        "    ",
        " X  ",
        "    ",
        "    ",
    ]
    assert area.lines[1] == " X  "
    assert renderer._row_cache[1] == " X  "
    assert renderer._render_key == render_key
    edit_ops = [op for op in area.ops if op[0] in {"delete", "insert"}]
    assert edit_ops == [
        ("delete", "2.1", "2.3"),
        ("insert", "2.1", "X "),
    ]


def test_render_region_with_camera_clips_and_translates() -> None:
    renderer = _make_renderer()
    area = _attach_area(renderer)
    grid = Grid(5, 5)
    grid.set(2, 2, "X", Color("red"))
    camera = Camera(3, 3, 5, 5)
    camera.set_offset(1, 1)
    renderer.render(grid, camera=camera)
    assert area.lines == ["   ", " X ", "   "]
    assert ("red", "2.1", "2.2") in area.tags
    area.ops.clear()
    grid.set(3, 3, "Y")
    renderer.render(grid, camera=camera, region=(3, 3, 1, 1))
    assert area.lines == ["   ", " X ", "  Y"]
    assert ("delete", "3.2", "3.3") in area.ops
    assert ("insert", "3.2", "Y") in area.ops
    area.ops.clear()
    renderer.render(grid, camera=camera, region=(4, 4, 1, 1))
    assert area.ops == []


def test_camera_offset_change_rebuilds_view() -> None:
    renderer = _make_renderer()
    area = _attach_area(renderer)
    grid = Grid(5, 4)
    for y in range(4):
        for x in range(5):
            grid.set(x, y, chr(ord("A") + y * 5 + x))
    camera = Camera(3, 3, 5, 4)
    camera.set_offset(1, 1)
    renderer.render(grid, camera=camera)
    assert area.lines == ["GHI", "LMN", "QRS"]
    area.ops.clear()
    old_key = renderer._render_key
    camera.set_offset(0, 0)
    renderer.render(grid, camera=camera, region=(0, 0, 1, 1))
    assert renderer._render_key != old_key
    assert area.lines == ["ABC", "FGH", "KLM"]
    assert renderer._row_cache == ["ABC", "FGH", "KLM"]
    assert ("delete", "1.0", "end") in area.ops
    assert ("insert", "1.0", "ABC\nFGH\nKLM\n") in area.ops


def test_color_update_tags_and_removal() -> None:
    renderer = _make_renderer()
    area = _attach_area(renderer)
    grid = Grid(3, 2)
    grid.set(0, 0, "A", Color("red"))
    renderer.render(grid)
    assert ("red", "1.0", "1.1") in area.tags
    assert renderer._color_cache[0][0] == Color("red")
    area.tags.clear()
    area.removed_tags.clear()
    area.ops.clear()
    grid.set(0, 0, "A", Color("blue"))
    assert 0 in grid.dirty_color_rows
    renderer.render(grid, region=(0, 0, 1, 1))
    assert ("blue", "1.0", "1.1") in area.tags
    assert ("red", "1.0", "1.1") in area.removed_tags
    assert renderer._color_cache[0][0] == Color("blue")
    area.tags.clear()
    area.removed_tags.clear()
    grid.set(0, 0, "A", None)
    assert 0 in grid.dirty_color_rows
    renderer.render(grid, region=(0, 0, 1, 1))
    assert area.tags == []
    assert ("blue", "1.0", "1.1") in area.removed_tags
    assert renderer._color_cache[0][0] is None


def test_render_overlay_and_clear() -> None:
    renderer = _make_renderer()
    area = _attach_area(renderer)
    grid = Grid(4, 2)
    for x, char in enumerate("ABCD"):
        grid.set(x, 0, char)
    for x, char in enumerate("EFGH"):
        grid.set(x, 1, char)
    renderer.render(grid)
    assert area.lines == ["ABCD", "EFGH"]
    renderer.render_overlay("DBG")
    assert area.lines[-1] == "DBG "
    assert renderer._row_cache[-1] == "DBG "
    renderer.render_overlay("")
    assert area.lines[-1] == "    "
    assert renderer._row_cache[-1] == "    "
    grid.mark_all_dirty()
    renderer.render(grid)
    assert area.lines == ["ABCD", "EFGH"]
    assert renderer._row_cache == ["ABCD", "EFGH"]


def test_key_dispatch_matches_modifiers_and_multiple_callbacks() -> None:
    renderer = _make_renderer()
    renderer._running = True
    calls: list[str] = []

    def c1(key: str) -> None:
        calls.append(f"c1:{key}")

    def c2(key: str) -> None:
        calls.append(f"c2:{key}")

    def c3(key: str) -> None:
        calls.append(f"c3:{key}")

    def c4(key: str) -> None:
        calls.append(f"c4:{key}")

    renderer.on_key_down("a", c1)
    renderer.on_key_down("a", c2)
    renderer.on_key_down("ctrl+a", c3)
    renderer.on_key_down("shift+a", c4)
    event = cast(Any, SimpleNamespace(keysym="a", state=0))
    assert renderer._on_key_press(event) == "break"
    assert calls == ["c1:a", "c2:a"]
    calls.clear()
    event = cast(Any, SimpleNamespace(keysym="A", state=1))
    assert renderer._on_key_press(event) == "break"
    assert calls == ["c4:a"]
    calls.clear()
    event = cast(Any, SimpleNamespace(keysym="a", state=4))
    assert renderer._on_key_press(event) == "break"
    assert calls == ["c3:a"]
    calls.clear()
    renderer.off_key_down("a", c1)
    event = cast(Any, SimpleNamespace(keysym="a", state=0))
    assert renderer._on_key_press(event) == "break"
    assert calls == ["c2:a"]
    up_calls: list[str] = []

    def on_up(key: str) -> None:
        up_calls.append(key)

    renderer.on_key_up("a", on_up)
    event = cast(Any, SimpleNamespace(keysym="a", state=0))
    assert renderer._on_key_release(event) == "break"
    assert up_calls == ["a"]


def test_mouse_down_translates_camera_and_ignores_out_of_bounds() -> None:
    renderer = _make_renderer()
    area = FakeArea()
    renderer.area = cast(Any, area)
    camera = Camera(3, 3, 5, 5)
    camera.set_offset(1, 1)
    renderer._last_camera = camera
    renderer._last_grid_size = (5, 5)
    calls: list[tuple[int, int]] = []

    def first(coords: tuple[int, int]) -> None:
        calls.append(coords)

    def second(coords: tuple[int, int]) -> None:
        calls.append(coords)

    renderer.on_mouse_down(first)
    area.index_result = "2.2"
    event = cast(Any, SimpleNamespace(x=1, y=1))
    renderer._on_mouse_down(event)
    assert calls == [(3, 2)]
    area.index_result = "9.9"
    renderer._on_mouse_down(event)
    assert calls == [(3, 2)]
    renderer.on_mouse_down(second)
    area.index_result = "2.2"
    renderer._on_mouse_down(event)
    assert calls == [(3, 2), (3, 2), (3, 2)]


def test_start_stop_restart_and_update_with_fake_tk(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    roots, areas = _install_fake_tk(monkeypatch)
    renderer = _make_renderer()
    renderer.start()
    assert renderer._running is True
    assert renderer.is_running is True
    assert renderer.root is roots[0]
    assert renderer.area is areas[0]
    root = roots[0]
    area = areas[0]
    assert root.titles == ["test"]
    assert "WM_DELETE_WINDOW" in root.protocols
    required = {
        "<KeyPress>",
        "<KeyRelease>",
        "<Button-1>",
        "<ButtonRelease-1>",
    }
    assert required <= set(area.bindings)
    assert "<Key>" not in area.bindings
    renderer.start()
    assert len(roots) == 1
    assert len(areas) == 1
    assert renderer.root is root
    calls: list[int] = []
    callback_threads: list[int] = []
    owner_thread = threading.get_ident()

    def frame() -> None:
        calls.append(1)
        callback_threads.append(threading.get_ident())

    renderer.on_frame(frame)
    renderer.update()
    assert root.update_calls == 1
    assert calls == [1]
    assert callback_threads == [owner_thread]

    def fail() -> None:
        raise RuntimeError("boom")

    renderer.on_frame(fail)
    with pytest.raises(RuntimeError, match="boom"):
        renderer.update()
    renderer.off_frame(fail)
    root.protocols["WM_DELETE_WINDOW"]()
    assert renderer._running is False
    assert renderer.root is None
    assert renderer.area is None
    assert area.destroyed is True
    assert root.destroyed is True
    renderer.stop()
    assert renderer._running is False
    assert renderer.root is None
    assert renderer.area is None
    renderer.start()
    assert renderer._running is True
    assert len(roots) == 2
    assert len(areas) == 2
    assert renderer.root is roots[1]
    assert renderer.area is areas[1]
    new_root = roots[1]
    calls.clear()
    callback_threads.clear()
    renderer.update()
    assert new_root.update_calls == 1
    assert calls == [1]
    assert callback_threads == [owner_thread]
    renderer.stop()


def test_update_when_window_closed_stops_callbacks(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    roots, areas = _install_fake_tk(monkeypatch)
    renderer = _make_renderer()
    calls: list[int] = []
    renderer.on_frame(lambda: calls.append(1))
    renderer.start()
    root = roots[0]
    renderer._running = False
    renderer.update()
    assert root.update_calls == 1
    assert calls == []
    root.update_error = tk_renderer_module.tk.TclError("closed")
    renderer.update()
    assert calls == []
    assert root.update_calls == 1
    renderer.stop()
    assert areas[0].destroyed is True
