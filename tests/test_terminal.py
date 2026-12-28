import os
from io import StringIO
from typing import TextIO, cast
from unittest.mock import patch

import pytest

from libascii import Camera, Color, Grid
from libascii.renderers import TerminalRenderer
from libascii.renderers.terminal import (
    _XTERM256_PALETTE,
    _InputParser,
    _KeyEvent,
    _MouseEvent,
)


class FakeStream:
    def __init__(self) -> None:
        self._buffer = StringIO()
        self._isatty = False

    def write(self, text: str) -> int:
        return self._buffer.write(text)

    def isatty(self) -> bool:
        return self._isatty

    def getvalue(self) -> str:
        return self._buffer.getvalue()


def _make_renderer(
    stream: FakeStream | StringIO,
    *,
    width: int = 3,
    height: int = 1,
    use_color: bool = False,
    fps: int = 60,
) -> TerminalRenderer:
    return TerminalRenderer(
        width,
        height,
        "test",
        Color("black"),
        Color("white"),
        fps,
        use_color=use_color,
        stream=cast(TextIO, stream),
    )


def test_terminal_render_plain_text_no_ansi() -> None:
    stream = FakeStream()
    renderer = _make_renderer(stream, width=3, height=2)
    grid = Grid(3, 2)
    grid.set(0, 0, "A", Color("red"))
    grid.set(1, 0, "B", Color("green"))
    grid.set(2, 0, "C", None)
    renderer.render(grid)
    output = stream.getvalue()
    assert "\x1b" not in output
    assert "ABC\r\n" in output
    assert output == "ABC\r\n   \r\n"


def test_terminal_render_truecolor() -> None:
    stream = FakeStream()
    stream._isatty = True
    renderer = TerminalRenderer(
        3,
        1,
        "test",
        Color("black"),
        Color("white"),
        60,
        use_color=True,
        stream=cast(TextIO, stream),
    )
    grid = Grid(3, 1)
    grid.set(0, 0, "A", Color("#FF0000"))
    with patch.dict(os.environ, {"COLORTERM": "truecolor"}):
        renderer.render(grid)
    output = stream.getvalue()
    assert "\x1b[38;2;255;0;0m" in output


def test_terminal_render_xterm256_downsample() -> None:
    stream = FakeStream()
    stream._isatty = True
    renderer = _make_renderer(stream, width=3, height=1, use_color=True)
    grid = Grid(3, 1)
    grid.set(0, 0, "A", Color("#FF0000"))
    with patch.dict(os.environ, {"COLORTERM": ""}):
        renderer.render(grid)
    output = stream.getvalue()
    assert "\x1b[38;5;" in output
    assert "\x1b[38;2;" not in output


def test_terminal_cell_run_grouping() -> None:
    stream = FakeStream()
    stream._isatty = True
    renderer = _make_renderer(stream, width=5, height=1, use_color=True)
    grid = Grid(5, 1)
    grid.set(0, 0, "A", Color("red"))
    grid.set(1, 0, "B", Color("red"))
    grid.set(2, 0, "C", Color("blue"))
    grid.set(3, 0, "D", Color("red"))
    grid.set(4, 0, "E", Color("red"))
    with patch.dict(os.environ, {"COLORTERM": ""}):
        renderer.render(grid)
    output = stream.getvalue()
    red_count = output.count("\x1b[38;5;9m")
    assert red_count == 2


def test_terminal_none_color_no_escape() -> None:
    stream = FakeStream()
    stream._isatty = True
    renderer = _make_renderer(stream, width=3, height=1, use_color=True)
    grid = Grid(3, 1)
    grid.set(0, 0, "A", Color("red"))
    grid.set(1, 0, "B", None)
    grid.set(2, 0, "C", Color("red"))
    with patch.dict(os.environ, {"COLORTERM": ""}):
        renderer.render(grid)
    output = stream.getvalue()
    assert output.count("\x1b[38;5;9m") == 2


def test_terminal_start_produces_no_output() -> None:
    stream = FakeStream()
    renderer = _make_renderer(stream, width=3, height=2, use_color=False)
    renderer.start()
    output = stream.getvalue()
    assert "\r\n" not in output
    assert "   " not in output
    renderer.stop()


def test_terminal_render_empty_grid() -> None:
    stream = FakeStream()
    renderer = _make_renderer(stream, width=3, height=2, use_color=False)
    renderer.start()
    grid = Grid(3, 2)
    renderer.render(grid)
    output = stream.getvalue()
    assert "   \r\n   \r\n" in output
    renderer.stop()


def test_terminal_set_title() -> None:
    renderer = TerminalRenderer(
        3, 2, "old", Color("black"), Color("white"), 60, stream=StringIO()
    )
    renderer.set_title("new")
    assert renderer.title == "new"


def test_terminal_set_size() -> None:
    renderer = TerminalRenderer(
        3, 2, "test", Color("black"), Color("white"), 60, stream=StringIO()
    )
    renderer.set_size(10, 5)
    assert renderer.width == 10
    assert renderer.height == 5


def test_terminal_set_fps_validates_positive() -> None:
    renderer = TerminalRenderer(
        3, 2, "test", Color("black"), Color("white"), 60, stream=StringIO()
    )
    with pytest.raises(ValueError):
        renderer.set_fps(0)


def test_terminal_no_tkinter_import() -> None:
    import pathlib

    terminal_path = (
        pathlib.Path(__file__).resolve().parent.parent
        / "src"
        / "libascii"
        / "renderers"
        / "terminal.py"
    )
    source = terminal_path.read_text()
    assert "tkinter" not in source


def test_terminal_binding_mixin_methods() -> None:
    renderer = TerminalRenderer(
        3, 2, "test", Color("black"), Color("white"), 60, stream=StringIO()
    )
    assert hasattr(renderer, "on_key_down")
    assert hasattr(renderer, "on_key_up")
    assert hasattr(renderer, "on_frame")
    assert hasattr(renderer, "on_mouse_down")
    assert hasattr(renderer, "on_mouse_up")


def test_terminal_named_color() -> None:
    stream = FakeStream()
    stream._isatty = True
    renderer = _make_renderer(stream, width=3, height=1, use_color=True)
    grid = Grid(3, 1)
    grid.set(0, 0, "A", Color("red"))
    with patch.dict(os.environ, {"COLORTERM": ""}):
        renderer.render(grid)
    output = stream.getvalue()
    assert "\x1b[38;5;9m" in output


def test_terminal_hex_color_truecolor() -> None:
    stream = FakeStream()
    stream._isatty = True
    renderer = TerminalRenderer(
        3,
        1,
        "test",
        Color("black"),
        Color("white"),
        60,
        use_color=True,
        stream=cast(TextIO, stream),
    )
    grid = Grid(3, 1)
    grid.set(0, 0, "A", Color("#123456"))
    with patch.dict(os.environ, {"COLORTERM": "truecolor"}):
        renderer.render(grid)
    output = stream.getvalue()
    assert "\x1b[38;2;18;52;86m" in output


def test_terminal_non_tty_suppresses_all_escapes() -> None:
    stream = FakeStream()
    stream._isatty = False
    renderer = _make_renderer(stream, width=3, height=1, use_color=True)
    grid = Grid(3, 1)
    grid.set(0, 0, "A", Color("red"))
    grid.set(1, 0, "B", Color("blue"))
    grid.set(2, 0, "C", None)
    renderer.render(grid)
    output = stream.getvalue()
    assert "\x1b" not in output
    assert "ABC" in output
    assert output == "ABC\r\n"


def test_terminal_stop_moves_cursor_below_rendered_view() -> None:
    stream = FakeStream()
    stream._isatty = True
    renderer = _make_renderer(stream, width=3, height=2, use_color=True)
    grid = Grid(3, 2)
    with patch.dict(os.environ, {"COLORTERM": "truecolor"}):
        renderer.render(grid)
    before = len(stream.getvalue())
    renderer.stop()
    tail = stream.getvalue()[before:]
    assert "\x1b[3;1H" in tail
    assert tail.endswith("\r\n")


def test_terminal_stop_uses_camera_viewport_height() -> None:
    stream = FakeStream()
    stream._isatty = True
    renderer = _make_renderer(stream, width=3, height=2, use_color=True)
    grid = Grid(3, 2)
    camera = Camera(3, 4, 3, 2)
    with patch.dict(os.environ, {"COLORTERM": "truecolor"}):
        renderer.render(grid, camera=camera)
    before = len(stream.getvalue())
    renderer.stop()
    tail = stream.getvalue()[before:]
    assert "\x1b[5;1H" in tail


def test_terminal_plain_mode_no_cursor_escapes() -> None:
    for tty, use_color in ((False, True), (True, False)):
        stream = FakeStream()
        stream._isatty = tty
        renderer = _make_renderer(
            stream, width=3, height=2, use_color=use_color
        )
        renderer.start()
        grid = Grid(3, 2)
        grid.set(0, 0, "A", Color("red"))
        renderer.render(grid)
        renderer.stop()
        output = stream.getvalue()
        assert "\x1b" not in output
        assert "A" in output


def test_terminal_parser_coalesced_and_split_sequences() -> None:
    parser = _InputParser()
    assert parser.feed(b"ab", 0.0) == [_KeyEvent("a"), _KeyEvent("b")]
    split = _InputParser()
    assert split.feed(b"\x1b", 0.0) == []
    assert split.feed(b"[A", 0.01) == [_KeyEvent("Up")]
    ss3 = _InputParser()
    assert ss3.feed(b"\x1bO", 0.0) == []
    assert ss3.feed(b"P", 0.01) == [_KeyEvent("F1")]


def test_terminal_parser_modifiers_and_alt() -> None:
    parser = _InputParser()
    assert parser.feed(b"\x1b[1;5A", 0.0) == [
        _KeyEvent("Up", frozenset({"ctrl"}))
    ]
    assert parser.feed(b"\x1b[1;2B", 0.0) == [
        _KeyEvent("Down", frozenset({"shift"}))
    ]
    assert parser.feed(b"\x1b[Z", 0.0) == [
        _KeyEvent("Tab", frozenset({"shift"}))
    ]
    assert parser.feed(b"\x1b[3;5~", 0.0) == [
        _KeyEvent("Delete", frozenset({"ctrl"}))
    ]
    assert parser.feed(b"\x1b[15~", 0.0) == [_KeyEvent("F5")]
    assert parser.feed(b"\x1bx", 0.0) == [_KeyEvent("x", frozenset({"alt"}))]
    assert parser.feed(b"A", 0.0) == [_KeyEvent("a", frozenset({"shift"}))]
    assert parser.feed(b"\x03", 0.0) == [_KeyEvent("c", frozenset({"ctrl"}))]


def test_terminal_parser_utf8_and_escape_timeout() -> None:
    parser = _InputParser()
    assert parser.feed(b"\xc3", 0.0) == []
    assert parser.feed(b"\xa9", 0.01) == [_KeyEvent("é")]
    esc_parser = _InputParser()
    assert esc_parser.feed(b"\x1b", 0.0) == []
    assert esc_parser.feed(b"", 0.06) == [_KeyEvent("Escape")]


def test_terminal_parser_mouse_sgr_and_x10() -> None:
    sgr = _InputParser()
    assert sgr.feed(b"\x1b[<0;10;5M", 0.0) == [
        _MouseEvent(x=9, y=4, button=0, pressed=True)
    ]
    assert sgr.feed(b"\x1b[<0;10;5m", 0.0) == [
        _MouseEvent(x=9, y=4, button=0, pressed=False)
    ]
    assert sgr.feed(b"\x1b[<2;10;5M", 0.0) == [
        _MouseEvent(x=9, y=4, button=2, pressed=True)
    ]
    assert sgr.feed(b"\x1b[<2;10;5m", 0.0) == [
        _MouseEvent(x=9, y=4, button=2, pressed=False)
    ]
    assert sgr.feed(b"\x1b[<64;10;5M", 0.0) == [
        _MouseEvent(x=9, y=4, button=64, pressed=True)
    ]
    assert sgr.feed(b"\x1b[<64;10;5m", 0.0) == [
        _MouseEvent(x=9, y=4, button=64, pressed=False)
    ]
    x10 = _InputParser()
    press = b"\x1b[M" + bytes([32, 32 + 5, 32 + 3])
    assert x10.feed(press, 0.0) == [
        _MouseEvent(x=4, y=2, button=0, pressed=True)
    ]
    release = b"\x1b[M" + bytes([32 + 3, 32 + 5, 32 + 3])
    assert x10.feed(release, 0.0) == [
        _MouseEvent(x=4, y=2, button=0, pressed=False)
    ]


def test_terminal_palette_exact_levels() -> None:
    assert _XTERM256_PALETTE[16 + 36 * 1] == (95, 0, 0)
    assert _XTERM256_PALETTE[16 + 36 * 2] == (135, 0, 0)
    assert _XTERM256_PALETTE[16 + 36 * 3] == (175, 0, 0)
    assert _XTERM256_PALETTE[16 + 36 * 4] == (215, 0, 0)
    assert _XTERM256_PALETTE[16 + 36 * 5] == (255, 0, 0)
    assert _XTERM256_PALETTE[16 + 36 * 0 + 6 * 0 + 0] == (0, 0, 0)
    assert _XTERM256_PALETTE[232] == (8, 8, 8)
    assert _XTERM256_PALETTE[255] == (238, 238, 238)


def test_terminal_key_dispatch_modifiers_and_tap() -> None:
    renderer = _make_renderer(StringIO())
    events: list[str] = []

    def down_cb(key: str) -> None:
        events.append("down")

    def up_cb(key: str) -> None:
        events.append("up")

    def plain_cb(key: str) -> None:
        events.append("down")

    renderer.on_key_down("ctrl+c", down_cb)
    renderer.on_key_up("ctrl+c", up_cb)
    renderer.on_key_down("a", plain_cb)
    renderer.on_key_up("a", up_cb)
    renderer._dispatch_key("c", frozenset({"ctrl"}))
    assert events == ["down", "up"]
    events.clear()
    renderer._dispatch_key("c", frozenset())
    assert events == []
    renderer._dispatch_key("a", frozenset())
    assert events == ["down", "up"]
    calls: list[str] = []

    def cb2(key: str) -> None:
        calls.append(key)

    renderer.on_key_down("a or b", cb2)
    renderer._dispatch_key("a", frozenset())
    assert calls == ["a"]
    renderer.off_key_down("a or b", cb2)
    renderer._dispatch_key("b", frozenset())
    assert calls == ["a"]


def test_terminal_update_dispatch_and_frame_errors() -> None:
    renderer = _make_renderer(FakeStream(), width=3, height=2)
    order: list[str] = []

    def key_cb(key: str) -> None:
        order.append(f"key:{key}")

    def frame1() -> None:
        order.append("frame1")

    def frame2() -> None:
        order.append("frame2")

    renderer.on_key_down("a", key_cb)
    renderer.on_frame(frame1)
    renderer.on_frame(frame2)
    renderer.start()
    driver = renderer._input_driver
    assert driver is not None
    renderer._events.put(_KeyEvent("a"))
    renderer.update()
    assert order == ["key:a", "frame1", "frame2"]
    renderer.start()
    assert renderer._input_driver is driver

    def bad_frame() -> None:
        msg = "boom"
        raise RuntimeError(msg)

    renderer.on_frame(bad_frame)
    with pytest.raises(RuntimeError, match="boom"):
        renderer.update()
    renderer.stop()
    renderer.stop()
    assert renderer._input_driver is None
    assert not renderer.is_running
    renderer.start()
    restarted = renderer._input_driver
    assert restarted is not None
    assert restarted is not driver
    assert renderer.is_running
    renderer.stop()


def test_terminal_driver_error_propagates() -> None:
    renderer = _make_renderer(FakeStream(), width=3, height=2)
    renderer.start()
    driver = renderer._input_driver
    assert driver is not None
    driver.error = ValueError("bad")
    with pytest.raises(ValueError, match="bad"):
        renderer.update()
    assert driver.error is None
    renderer.update()
    renderer.stop()


def test_terminal_camera_viewport_larger_than_grid() -> None:
    grid = Grid(3, 2)
    grid.set(0, 0, "A")
    grid.set(1, 0, "B")
    grid.set(2, 0, "C")
    camera = Camera(6, 4, 3, 2)
    plain_stream = FakeStream()
    plain_renderer = _make_renderer(
        plain_stream, width=6, height=4, use_color=False
    )
    plain_renderer.render(grid, camera=camera)
    output = plain_stream.getvalue()
    assert output == "ABC   \r\n      \r\n      \r\n      \r\n"
    assert output.count("\r\n") == 4
    assert output.rfind("\r\n") == len(output) - 2
    lines = output.split("\r\n")
    assert len(lines) == 5
    assert len(lines[0]) == 6
    assert lines[0] == "ABC   "
    assert lines[2] == "      "
    assert lines[3] == "      "
    color_stream = FakeStream()
    color_stream._isatty = True
    color_renderer = _make_renderer(
        color_stream, width=6, height=4, use_color=True
    )
    with patch.dict(os.environ, {"COLORTERM": "truecolor"}):
        color_renderer.render(grid, camera=camera)
    color_output = color_stream.getvalue()
    assert "\x1b[38;2;255;255;255m" in color_output
    assert "\x1b[48;2;0;0;0m" in color_output
    assert "ABC   \r\n" in color_output
    assert color_output.count("\r\n") == 4


def test_terminal_region_with_camera_translates_and_clips() -> None:
    grid = Grid(5, 5)
    grid.set(2, 2, "A", Color("red"))
    camera = Camera(3, 3, 5, 5)
    camera.set_offset(1, 1)
    stream = FakeStream()
    stream._isatty = True
    renderer = _make_renderer(stream, width=3, height=3, use_color=True)
    with patch.dict(os.environ, {"COLORTERM": "truecolor"}):
        renderer.render(grid, camera=camera, region=(2, 2, 1, 1))
    output = stream.getvalue()
    assert "\x1b[2;2H" in output
    assert "A" in output
    plain_stream = FakeStream()
    plain_renderer = _make_renderer(
        plain_stream, width=3, height=3, use_color=False
    )
    plain_renderer.render(grid, camera=camera, region=(2, 2, 1, 1))
    plain_output = plain_stream.getvalue()
    assert plain_output == "A"
    assert "\x1b" not in plain_output


def test_terminal_overlay_and_title_and_size_and_fps() -> None:
    stream = FakeStream()
    stream._isatty = True
    renderer = _make_renderer(stream, width=4, height=3, use_color=True)
    grid = Grid(4, 3)
    camera = Camera(4, 3, 4, 3)
    with patch.dict(os.environ, {"COLORTERM": "truecolor"}):
        renderer.render(grid, camera=camera)
        before = stream.getvalue()
        renderer.render_overlay("DBG")
        overlay = stream.getvalue()[len(before) :]
        assert "\x1b[3;1H" in overlay
        assert "DBG " in overlay
        before = stream.getvalue()
        renderer.render_overlay("")
        cleared = stream.getvalue()[len(before) :]
        assert "\x1b[3;1H" in cleared
        assert "    " in cleared
        assert "DBG" not in cleared
        before = stream.getvalue()
        renderer.set_title("Hi")
        title_output = stream.getvalue()[len(before) :]
        assert title_output == "\x1b]0;Hi\x07"
        assert renderer.title == "Hi"
    with pytest.raises(ValueError):
        renderer.set_size(0, 2)
    with pytest.raises(ValueError):
        renderer.set_fps(0)
    for width, height, fps in ((0, 2, 60), (2, 0, 60), (2, 2, 0)):
        with pytest.raises(ValueError):
            _make_renderer(FakeStream(), width=width, height=height, fps=fps)


def test_terminal_mouse_camera_translation_and_bounds() -> None:
    renderer = _make_renderer(StringIO())
    camera = Camera(3, 3, 5, 5)
    camera.set_offset(1, 2)
    renderer._last_camera = camera
    renderer._last_grid_size = (5, 5)
    down_calls: list[tuple[int, int]] = []
    up_calls: list[tuple[int, int]] = []

    def on_down(pos: tuple[int, int]) -> None:
        down_calls.append(pos)

    def on_up(pos: tuple[int, int]) -> None:
        up_calls.append(pos)

    renderer.on_mouse_down(on_down)
    renderer.on_mouse_up(on_up)
    renderer._dispatch_mouse(0, 1, 1, True)
    assert down_calls == [(2, 3)]
    assert up_calls == []
    renderer._dispatch_mouse(0, 10, 10, True)
    assert down_calls == [(2, 3)]
    renderer._dispatch_mouse(0, 1, 1, False)
    assert up_calls == [(2, 3)]
    assert down_calls == [(2, 3)]


def test_terminal_default_colors_emitted() -> None:
    stream = FakeStream()
    stream._isatty = True
    renderer = _make_renderer(stream, width=3, height=1, use_color=True)
    grid = Grid(3, 1)
    with patch.dict(os.environ, {"COLORTERM": "truecolor"}):
        renderer.render(grid)
    output = stream.getvalue()
    assert "\x1b[38;2;255;255;255m" in output
    assert "\x1b[48;2;0;0;0m" in output


def test_terminal_exposed_at_top_level() -> None:
    import libascii

    assert hasattr(libascii, "TerminalRenderer")
