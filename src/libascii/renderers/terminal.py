from __future__ import annotations

import atexit
import importlib
import os
import queue
import sys
import threading
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any, TextIO, cast, override

from .._renderers.base import Renderer
from .._utils.keymapping import expand_keybinding
from ..camera import Camera
from ..color import Color
from ..grid import Grid

try:
    colorama = importlib.import_module("colorama")
except ImportError:
    colorama = None


_NAMED_COLORS: dict[str, tuple[int, int, int]] = {
    "black": (0, 0, 0),
    "red": (255, 0, 0),
    "green": (0, 255, 0),
    "yellow": (255, 255, 0),
    "blue": (0, 0, 255),
    "magenta": (255, 0, 255),
    "cyan": (0, 255, 255),
    "white": (255, 255, 255),
    "gray": (128, 128, 128),
    "grey": (128, 128, 128),
    "bright_black": (85, 85, 85),
    "bright_red": (255, 85, 85),
    "bright_green": (85, 255, 85),
    "bright_yellow": (255, 255, 85),
    "bright_blue": (85, 85, 255),
    "bright_magenta": (255, 85, 255),
    "bright_cyan": (85, 255, 255),
    "bright_white": (255, 255, 255),
}

_CACHE_LIMIT = 4096
_LEVELS = (0, 95, 135, 175, 215, 255)
_COLOR_RGB_CACHE: dict[str, tuple[int, int, int] | None] = {}


def _color_to_rgb(value: str | None) -> tuple[int, int, int] | None:
    if value is None or value == "":
        return None
    if value in _COLOR_RGB_CACHE:
        return _COLOR_RGB_CACHE[value]
    if value.startswith("#"):
        hex_str = value[1:]
        if len(hex_str) == 3:
            hex_str = "".join(c + c for c in hex_str)
        if len(hex_str) != 6:
            msg = f"invalid hex color: {value}"
            raise ValueError(msg)
        try:
            result = (
                int(hex_str[0:2], 16),
                int(hex_str[2:4], 16),
                int(hex_str[4:6], 16),
            )
        except ValueError:
            msg = f"invalid hex color: {value}"
            raise ValueError(msg)
    else:
        result = _NAMED_COLORS.get(value.lower())
    if len(_COLOR_RGB_CACHE) >= _CACHE_LIMIT:
        _COLOR_RGB_CACHE.clear()
    _COLOR_RGB_CACHE[value] = result
    return result


def _build_xterm256_palette() -> list[tuple[int, int, int]]:
    palette: list[tuple[int, int, int]] = [
        (0, 0, 0),
        (128, 0, 0),
        (0, 128, 0),
        (128, 128, 0),
        (0, 0, 128),
        (128, 0, 128),
        (0, 128, 128),
        (192, 192, 192),
        (128, 128, 128),
        (255, 0, 0),
        (0, 255, 0),
        (255, 255, 0),
        (0, 0, 255),
        (255, 0, 255),
        (0, 255, 255),
        (255, 255, 255),
    ]
    for r in range(6):
        for g in range(6):
            for b in range(6):
                palette.append(
                    (
                        _LEVELS[r],
                        _LEVELS[g],
                        _LEVELS[b],
                    )
                )
    for i in range(24):
        gray = 8 + 10 * i
        palette.append((gray, gray, gray))
    return palette


_XTERM256_PALETTE = _build_xterm256_palette()

_XTERM256_CACHE: dict[tuple[int, int, int], int] = {}
_ESCAPE_CACHE: dict[tuple[Color | str, str, bool], str] = {}


def _nearest_xterm256(r: int, g: int, b: int) -> int:
    key = (r, g, b)
    if key in _XTERM256_CACHE:
        return _XTERM256_CACHE[key]
    best_index = 0
    best_dist = 255 * 255 * 3 + 1
    for i, (pr, pg, pb) in enumerate(_XTERM256_PALETTE):
        dr = r - pr
        dg = g - pg
        db = b - pb
        dist = dr * dr + dg * dg + db * db
        if dist < best_dist:
            best_dist = dist
            best_index = i
    if len(_XTERM256_CACHE) >= _CACHE_LIMIT:
        _XTERM256_CACHE.clear()
    _XTERM256_CACHE[key] = best_index
    return best_index


def _supports_truecolor(stream: object) -> bool:
    isatty = getattr(stream, "isatty", None)
    if isatty is None:
        return False
    try:
        if not isatty():
            return False
    except (AttributeError, OSError, ValueError):
        return False
    return os.environ.get("COLORTERM") in ("truecolor", "24bit")


def _color_escape(
    color: Color | str | None,
    mode: str,
    *,
    background: bool = False,
) -> str:
    if color is None:
        return ""
    cache_key = (color, mode, background)
    if cache_key in _ESCAPE_CACHE:
        return _ESCAPE_CACHE[cache_key]
    color_str = color.value if isinstance(color, Color) else color
    if color_str is None or color_str == "":
        result = ""
    else:
        rgb = _color_to_rgb(color_str)
        if rgb is None:
            result = ""
        else:
            r, g, b = rgb
            prefix = "48" if background else "38"
            if mode == "truecolor":
                result = f"\x1b[{prefix};2;{r};{g};{b}m"
            elif mode == "xterm256":
                result = f"\x1b[{prefix};5;{_nearest_xterm256(r, g, b)}m"
            else:
                result = ""
    if len(_ESCAPE_CACHE) >= _CACHE_LIMIT:
        _ESCAPE_CACHE.clear()
    _ESCAPE_CACHE[cache_key] = result
    return result


@dataclass(frozen=True)
class _KeyEvent:
    key: str
    modifiers: frozenset[str] = frozenset()


@dataclass(frozen=True)
class _MouseEvent:
    x: int
    y: int
    button: int
    pressed: bool


_CSI_LETTER_KEYS: dict[str, str] = {
    "A": "Up",
    "B": "Down",
    "C": "Right",
    "D": "Left",
    "H": "Home",
    "F": "End",
}

_CSI_TILDE_KEYS: dict[int, str] = {
    1: "Home",
    2: "Insert",
    3: "Delete",
    4: "End",
    5: "PageUp",
    6: "PageDown",
    7: "Home",
    8: "End",
    11: "F1",
    12: "F2",
    13: "F3",
    14: "F4",
    15: "F5",
    17: "F6",
    18: "F7",
    19: "F8",
    20: "F9",
    21: "F10",
    23: "F11",
    24: "F12",
}

_SS3_KEYS: dict[str, str] = {
    "A": "Up",
    "B": "Down",
    "C": "Right",
    "D": "Left",
    "H": "Home",
    "F": "End",
    "P": "F1",
    "Q": "F2",
    "R": "F3",
    "S": "F4",
}

_WINDOWS_SCANCODES: dict[int, bytes] = {
    0x48: b"\x1b[A",
    0x50: b"\x1b[B",
    0x4D: b"\x1b[C",
    0x4B: b"\x1b[D",
    0x47: b"\x1b[H",
    0x4F: b"\x1b[F",
    0x49: b"\x1b[5~",
    0x51: b"\x1b[6~",
    0x53: b"\x1b[3~",
    0x3B: b"\x1bOP",
    0x3C: b"\x1bOQ",
    0x3D: b"\x1bOR",
    0x3E: b"\x1bOS",
    0x3F: b"\x1b[15~",
    0x40: b"\x1b[17~",
    0x41: b"\x1b[18~",
    0x42: b"\x1b[19~",
    0x43: b"\x1b[20~",
    0x44: b"\x1b[21~",
    0x85: b"\x1b[23~",
    0x86: b"\x1b[24~",
}


def _decode_modifiers(code: int) -> frozenset[str]:
    if code <= 1:
        return frozenset()
    bits = code - 1
    modifiers: set[str] = set()
    if bits & 1:
        modifiers.add("shift")
    if bits & 2:
        modifiers.add("alt")
    if bits & 4:
        modifiers.add("ctrl")
    if bits & 8:
        modifiers.add("meta")
    return frozenset(modifiers)


def _parse_int_param(value: str, default: int) -> int | None:
    if value == "":
        return default
    if not value.isdigit():
        return None
    return int(value)


def _parse_csi_key(chunk: bytes) -> _KeyEvent | None:
    if len(chunk) < 3:
        return None
    if chunk[0] != 0x1B or chunk[1] != 0x5B:
        return None
    final_byte = chunk[-1]
    if not 0x40 <= final_byte <= 0x7E:
        return None
    if chunk[2] in (0x3C, 0x4D):
        return None
    try:
        body = chunk[2:-1].decode("ascii")
    except UnicodeDecodeError:
        return None
    final = chr(final_byte)
    if final == "~":
        parts = body.split(";")
        if not parts or parts[0] == "" or not parts[0].isdigit():
            return None
        key = _CSI_TILDE_KEYS.get(int(parts[0]))
        if key is None:
            return None
        modifier_code = 1
        if len(parts) >= 2:
            parsed = _parse_int_param(parts[1], 1)
            if parsed is None:
                return None
            modifier_code = parsed
        return _KeyEvent(key, _decode_modifiers(modifier_code))
    if final == "Z":
        params = body.split(";") if body != "" else []
        modifier_code = 1
        if len(params) >= 2:
            parsed = _parse_int_param(params[1], 1)
            if parsed is None:
                return None
            modifier_code = parsed
        elif len(params) == 1 and params[0] not in ("", "1"):
            parsed = _parse_int_param(params[0], 1)
            if parsed is None:
                return None
            modifier_code = parsed
        mods = _decode_modifiers(modifier_code) | frozenset({"shift"})
        return _KeyEvent("Tab", mods)
    key = _CSI_LETTER_KEYS.get(final)
    if key is None:
        return None
    params = body.split(";") if body != "" else []
    modifier_code = 1
    if len(params) >= 2:
        parsed = _parse_int_param(params[1], 1)
        if parsed is None:
            return None
        modifier_code = parsed
    elif len(params) == 1 and body not in ("", "1"):
        parsed = _parse_int_param(body, 1)
        if parsed is None:
            return None
        modifier_code = parsed
    return _KeyEvent(key, _decode_modifiers(modifier_code))


def _parse_ss3_key(chunk: bytes) -> _KeyEvent | None:
    if len(chunk) < 3:
        return None
    if chunk[0] != 0x1B or chunk[1] != 0x4F:
        return None
    key = _SS3_KEYS.get(chr(chunk[2]))
    if key is None:
        return None
    return _KeyEvent(key)


def _parse_mouse_sgr(chunk: bytes) -> _MouseEvent | None:
    if len(chunk) < 6 or not chunk.startswith(b"\x1b[<"):
        return None
    final = chunk[-1]
    if final not in (0x4D, 0x6D):
        return None
    try:
        body = chunk[3:-1].decode("ascii")
    except UnicodeDecodeError:
        return None
    parts = body.split(";")
    if len(parts) != 3:
        return None
    try:
        raw_button = int(parts[0])
        x = int(parts[1]) - 1
        y = int(parts[2]) - 1
    except ValueError:
        return None
    pressed = final == 0x4D
    button = raw_button if (raw_button & 64) else (raw_button & 3)
    return _MouseEvent(
        x=max(0, x),
        y=max(0, y),
        button=button,
        pressed=pressed,
    )


def _parse_mouse_x10(chunk: bytes) -> _MouseEvent | None:
    if len(chunk) < 6 or chunk[:3] != b"\x1b[M":
        return None
    cb = chunk[3] - 32
    cx = chunk[4] - 32 - 1
    cy = chunk[5] - 32 - 1
    if (cb & 3) == 3:
        return _MouseEvent(
            x=max(0, cx),
            y=max(0, cy),
            button=0,
            pressed=False,
        )
    return _MouseEvent(
        x=max(0, cx),
        y=max(0, cy),
        button=cb & 3,
        pressed=True,
    )


def _utf8_length(byte: int) -> int:
    if 0xC2 <= byte <= 0xDF:
        return 2
    if 0xE0 <= byte <= 0xEF:
        return 3
    if 0xF0 <= byte <= 0xF4:
        return 4
    return 0


def _decode_plain(
    buf: bytearray,
    idx: int,
) -> tuple[int, _KeyEvent | None] | None:
    byte = buf[idx]
    if byte < 0x80:
        if byte == 0x03:
            return 1, _KeyEvent("c", frozenset({"ctrl"}))
        if byte == 0x00:
            return 1, _KeyEvent("space", frozenset({"ctrl"}))
        if byte in (0x0D, 0x0A):
            return 1, _KeyEvent("Return")
        if byte == 0x09:
            return 1, _KeyEvent("Tab")
        if byte in (0x7F, 0x08):
            return 1, _KeyEvent("Backspace")
        if byte == 0x20:
            return 1, _KeyEvent("space")
        if 0x21 <= byte <= 0x7E:
            char = chr(byte)
            if char.isupper():
                return 1, _KeyEvent(char.lower(), frozenset({"shift"}))
            return 1, _KeyEvent(char)
        return 1, None
    length = _utf8_length(byte)
    if length == 0:
        return 1, None
    if idx + length > len(buf):
        return None
    raw = bytes(buf[idx : idx + length])
    try:
        char = raw.decode("utf-8")
    except UnicodeDecodeError:
        return 1, None
    if len(char) != 1:
        return 1, None
    if char.isupper():
        return length, _KeyEvent(char.lower(), frozenset({"shift"}))
    return length, _KeyEvent(char)


class _InputParser:
    _ESC_TIMEOUT = 0.05

    def __init__(self) -> None:
        self._pending: bytearray = bytearray()
        self._esc_time: float | None = None

    def feed(self, data: bytes, now: float) -> list[_KeyEvent | _MouseEvent]:
        if data:
            self._pending.extend(data)
        events: list[_KeyEvent | _MouseEvent] = []
        while True:
            pending = self._pending
            if not pending:
                self._esc_time = None
                break
            if len(pending) == 1 and pending[0] == 0x1B:
                if self._esc_time is None:
                    self._esc_time = now
                if now - self._esc_time >= self._ESC_TIMEOUT:
                    events.append(_KeyEvent("Escape"))
                    pending.clear()
                    self._esc_time = None
                    continue
                break
            self._esc_time = None
            if pending[0] == 0x1B:
                second = pending[1]
                if second == 0x1B:
                    events.append(_KeyEvent("Escape"))
                    del pending[0]
                    self._esc_time = now
                    continue
                if second == 0x5B:
                    complete, event = self._consume_csi()
                    if not complete:
                        break
                    if event is not None:
                        events.append(event)
                    continue
                if second == 0x4F:
                    if len(pending) < 3:
                        break
                    chunk = bytes(pending[:3])
                    event = _parse_ss3_key(chunk)
                    del pending[:3]
                    if event is not None:
                        events.append(event)
                    continue
                outcome = _decode_plain(pending, 1)
                if outcome is None:
                    break
                consumed, event = outcome
                del pending[: 1 + consumed]
                if event is not None:
                    events.append(
                        _KeyEvent(
                            event.key,
                            event.modifiers | frozenset({"alt"}),
                        )
                    )
                continue
            outcome = _decode_plain(pending, 0)
            if outcome is None:
                break
            consumed, event = outcome
            del pending[:consumed]
            if event is not None:
                events.append(event)
        return events

    def _consume_csi(
        self,
    ) -> tuple[bool, _KeyEvent | _MouseEvent | None]:
        pending = self._pending
        if len(pending) < 3:
            return False, None
        third = pending[2]
        if third == 0x3C:
            idx = 3
            while idx < len(pending):
                byte = pending[idx]
                if 0x40 <= byte <= 0x7E:
                    chunk = bytes(pending[: idx + 1])
                    del pending[: idx + 1]
                    return True, _parse_mouse_sgr(chunk)
                if not 0x20 <= byte <= 0x3F:
                    del pending[:1]
                    return True, None
                idx += 1
            return False, None
        if third == 0x4D:
            if len(pending) < 6:
                return False, None
            chunk = bytes(pending[:6])
            del pending[:6]
            return True, _parse_mouse_x10(chunk)
        idx = 2
        while idx < len(pending):
            byte = pending[idx]
            if 0x40 <= byte <= 0x7E:
                chunk = bytes(pending[: idx + 1])
                del pending[: idx + 1]
                return True, _parse_csi_key(chunk)
            if not 0x20 <= byte <= 0x3F:
                del pending[:1]
                return True, None
            idx += 1
        return False, None


class _InputDriver:
    def __init__(
        self,
        fps_getter: Callable[[], int],
        events: queue.Queue[_KeyEvent | _MouseEvent],
        stream: TextIO,
    ) -> None:
        self._fps_getter = fps_getter
        self._events = events
        self._stream = stream
        self._parser = _InputParser()
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()
        self._old_settings: list[Any] | None = None
        self._old_windows_mode: int | None = None
        self._mouse_enabled = False
        self._atexit_registered = False
        self.error: BaseException | None = None

    def start(self) -> None:
        if self._thread is not None:
            return
        self._setup_terminal()
        self._stop_event.clear()
        self.error = None
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        try:
            thread = self._thread
            if thread is not None:
                thread.join(2.0)
                if thread.is_alive():
                    msg = "terminal input driver did not stop"
                    raise RuntimeError(msg)
                self._thread = None
        finally:
            self._restore_and_unregister()

    def _restore_and_unregister(self) -> None:
        try:
            self._restore_terminal()
        finally:
            if self._atexit_registered:
                atexit.unregister(self._restore_unix)
                self._atexit_registered = False

    def _setup_terminal(self) -> None:
        if os.name == "nt":
            self._setup_windows()
        else:
            self._setup_unix()

    def _setup_unix(self) -> None:
        import termios
        import tty

        if not sys.stdin.isatty():
            return
        fd = sys.stdin.fileno()
        try:
            self._old_settings = list(termios.tcgetattr(fd))
        except termios.error:
            self._old_settings = None
            return
        try:
            tty.setcbreak(fd)
        except termios.error:
            self._restore_unix()
            return
        if not self._atexit_registered:
            atexit.register(self._restore_unix)
            self._atexit_registered = True
        self._enable_mouse_reporting()

    def _setup_windows(self) -> None:
        try:
            ctypes_mod = importlib.import_module("ctypes")
            windll = getattr(ctypes_mod, "windll", None)
            if windll is None:
                return
            kernel32 = getattr(windll, "kernel32", None)
            if kernel32 is None:
                return
            handle = kernel32.GetStdHandle(-10)
            c_uint32 = getattr(ctypes_mod, "c_uint32")
            byref = getattr(ctypes_mod, "byref")
            mode = c_uint32()
            if kernel32.GetConsoleMode(handle, byref(mode)):
                self._old_windows_mode = int(mode.value)
                new_mode = int(mode.value) & ~0x0002 & ~0x0004
                kernel32.SetConsoleMode(handle, new_mode)
        except OSError:
            pass

    def _restore_terminal(self) -> None:
        if os.name == "nt":
            self._restore_windows()
        else:
            self._restore_unix()

    def _restore_unix(self) -> None:
        self._disable_mouse_reporting()
        settings = self._old_settings
        self._old_settings = None
        if settings is None:
            return
        try:
            import termios

            fd = sys.stdin.fileno()
            termios.tcsetattr(
                fd,
                termios.TCSADRAIN,
                cast(Any, settings),
            )
        except (OSError, ValueError):
            pass

    def _restore_windows(self) -> None:
        old_mode = self._old_windows_mode
        self._old_windows_mode = None
        if old_mode is None:
            return
        try:
            ctypes_mod = importlib.import_module("ctypes")
            windll = getattr(ctypes_mod, "windll", None)
            if windll is None:
                return
            kernel32 = getattr(windll, "kernel32", None)
            if kernel32 is None:
                return
            handle = kernel32.GetStdHandle(-10)
            kernel32.SetConsoleMode(handle, old_mode)
        except OSError:
            pass

    def _enable_mouse_reporting(self) -> None:
        if self._mouse_enabled:
            return
        self._mouse_enabled = True
        try:
            self._stream.write("\x1b[?1000h\x1b[?1006h")
            flush = getattr(self._stream, "flush", None)
            if flush is not None:
                flush()
        except OSError:
            pass

    def _disable_mouse_reporting(self) -> None:
        if not self._mouse_enabled:
            return
        self._mouse_enabled = False
        try:
            self._stream.write("\x1b[?1006l\x1b[?1000l")
            flush = getattr(self._stream, "flush", None)
            if flush is not None:
                flush()
        except OSError:
            pass

    def _run(self) -> None:
        try:
            while not self._stop_event.is_set():
                timeout = 1.0 / max(1, self._fps_getter())
                data = self._read_bytes(timeout)
                now = time.monotonic()
                if data is None or len(data) == 0:
                    events = self._parser.feed(b"", now)
                else:
                    events = self._parser.feed(data, now)
                for event in events:
                    self._events.put(event)
        except BaseException as exc:
            self.error = exc
        finally:
            self._stop_event.set()

    def _read_bytes(self, timeout: float) -> bytes | None:
        if os.name == "nt":
            return self._read_windows(timeout)
        return self._read_unix(timeout)

    def _read_unix(self, timeout: float) -> bytes | None:
        import select

        if not sys.stdin.isatty():
            time.sleep(timeout)
            return None
        try:
            fd = sys.stdin.fileno()
            ready, _, _ = select.select([fd], [], [], timeout)
        except (OSError, ValueError):
            return None
        if not ready:
            return None
        try:
            return os.read(fd, 1024)
        except (OSError, ValueError):
            return None

    def _read_windows(self, timeout: float) -> bytes | None:
        msvcrt_mod = importlib.import_module("msvcrt")
        kbhit = getattr(msvcrt_mod, "kbhit", None)
        getch = getattr(msvcrt_mod, "getch", None)
        if kbhit is None or getch is None:
            return None
        deadline = time.monotonic() + max(0.0, timeout)
        while True:
            if kbhit():
                try:
                    ch = getch()
                except OSError:
                    return None
                raw = _to_bytes(ch)
                if len(raw) == 0:
                    return None
                if raw[0] in (0x00, 0xE0):
                    try:
                        second = getch()
                    except OSError:
                        return raw
                    second_raw = _to_bytes(second)
                    if len(second_raw) == 0:
                        return raw
                    mapped = _WINDOWS_SCANCODES.get(second_raw[0])
                    if mapped is not None:
                        return mapped
                    return raw + second_raw
                return raw
            if time.monotonic() >= deadline:
                return None
            time.sleep(0.01)


def _to_bytes(ch: object) -> bytes:
    if isinstance(ch, bytes):
        return ch
    if isinstance(ch, bytearray):
        return bytes(ch)
    if isinstance(ch, str):
        return ch.encode("latin-1")
    if isinstance(ch, int):
        return bytes((ch,))
    msg = f"unsupported key input: {type(ch).__name__}"
    raise TypeError(msg)


def _validate_positive_int(name: str, value: int) -> None:
    if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
        msg = f"{name} must be a positive integer"
        raise ValueError(msg)


class TerminalRenderer(Renderer):
    def __init__(
        self,
        width: int,
        height: int,
        title: str,
        default_bg: Color,
        default_fg: Color,
        fps: int,
        use_color: bool = True,
        stream: TextIO | None = None,
    ) -> None:
        super().__init__()
        _validate_positive_int("width", width)
        _validate_positive_int("height", height)
        _validate_positive_int("fps", fps)
        self.width = width
        self.height = height
        self.title = title
        self.default_bg = default_bg
        self.default_fg = default_fg
        self._fps = fps
        self.use_color = use_color
        self.stream = stream if stream is not None else sys.stdout
        self._running = False
        self._colorama_initialized = False
        self._color_mode: str | None = None
        self._screen_cleared = False
        self._cursor_hidden = False
        self._input_driver: _InputDriver | None = None
        self._events: queue.Queue[_KeyEvent | _MouseEvent] = queue.Queue()
        self._last_camera: Camera | None = None
        self._last_grid_size: tuple[int, int] | None = None
        self._last_view_height = height

    def _is_tty(self) -> bool:
        isatty = getattr(self.stream, "isatty", None)
        if isatty is None:
            return False
        try:
            return bool(isatty())
        except (AttributeError, OSError, ValueError):
            return False

    def _init_colorama(self) -> None:
        if self._colorama_initialized:
            return
        self._colorama_initialized = True
        if colorama is None or os.name != "nt":
            return
        fix = getattr(colorama, "just_fix_windows_console", None)
        if fix is not None:
            fix()
            return
        init = getattr(colorama, "init", None)
        if init is not None:
            init()

    def _detect_mode(self) -> str:
        if not self.use_color or not self._is_tty():
            mode = "plain"
        elif _supports_truecolor(self.stream):
            mode = "truecolor"
        else:
            mode = "xterm256"
        self._color_mode = mode
        return mode

    def _cursor_allowed(self) -> bool:
        return self._is_tty() and self._detect_mode() != "plain"

    @override
    def start(self) -> None:
        if self._running:
            return
        self._screen_cleared = False
        self._events = queue.Queue()
        self._init_colorama()
        driver = _InputDriver(lambda: self._fps, self._events, self.stream)
        self._input_driver = driver
        try:
            driver.start()
            self._running = True
            self._hide_cursor()
            if self._is_tty() and self._detect_mode() != "plain":
                self.stream.write("\x1b[2J\x1b[H")
                self._flush()
                self._screen_cleared = True
        except BaseException:
            self._running = False
            self._screen_cleared = False
            self._show_cursor()
            driver.stop()
            if self._input_driver is driver:
                self._input_driver = None
            raise

    @override
    def stop(self) -> None:
        self._running = False
        self._show_cursor()
        if self._input_driver is not None:
            self._input_driver.stop()
            self._input_driver = None
        if (
            (self._screen_cleared or self._last_grid_size is not None)
            and self._is_tty()
            and self._detect_mode() != "plain"
        ):
            row = self._last_view_height + 1
            try:
                self.stream.write(f"\x1b[0m\x1b[{row};1H\r\n")
                self._flush()
            except OSError:
                pass

    @override
    def update(self) -> None:
        if not self._running:
            return
        driver = self._input_driver
        if driver is not None and driver.error is not None:
            error = driver.error
            driver.error = None
            raise error
        while True:
            try:
                event = self._events.get_nowait()
            except queue.Empty:
                break
            if isinstance(event, _KeyEvent):
                self._dispatch_key(event.key, event.modifiers)
            else:
                self._dispatch_mouse(
                    event.button,
                    event.x,
                    event.y,
                    event.pressed,
                )
        for callback in list(self._frame_bindings):
            callback()

    def _matching_callbacks(
        self,
        bindings: list[tuple[str, Callable[[str], None]]],
        key: str,
        modifiers: frozenset[str],
    ) -> list[Callable[[str], None]]:
        callbacks: list[Callable[[str], None]] = []
        for binding, callback in list(bindings):
            for mods, bound_key in expand_keybinding(binding):
                if mods == modifiers and bound_key == key:
                    callbacks.append(callback)
                    break
        return callbacks

    def _dispatch_key(self, key: str, modifiers: frozenset[str]) -> None:
        down = self._matching_callbacks(
            self._key_down_bindings, key, modifiers
        )
        for callback in down:
            callback(key)
        up = self._matching_callbacks(self._key_up_bindings, key, modifiers)
        for callback in up:
            callback(key)

    def _dispatch_mouse(
        self, button: int, x: int, y: int, pressed: bool
    ) -> None:
        if self._last_camera is not None:
            ox, oy = self._last_camera.offset
            x += ox
            y += oy
        if self._last_grid_size is not None:
            width, height = self._last_grid_size
            if x < 0 or y < 0 or x >= width or y >= height:
                return
        bindings = (
            list(self._mouse_down_bindings)
            if pressed
            else list(self._mouse_up_bindings)
        )
        for callback in bindings:
            callback((x, y))

    @override
    def render(
        self,
        grid: Grid,
        camera: Camera | None = None,
        region: tuple[int, int, int, int] | None = None,
    ) -> None:
        self._last_camera = camera
        self._last_grid_size = (grid.width, grid.height)
        if camera is None:
            self._last_view_height = grid.height
        else:
            self._last_view_height = camera.viewport_height
        mode = self._detect_mode()
        if region is None:
            self._render_full(grid, camera, mode)
        else:
            self._render_region(grid, region, mode, camera)

    def _render_full(
        self, grid: Grid, camera: Camera | None, mode: str
    ) -> None:
        filler = grid.filler
        rows: list[tuple[Sequence[str], Sequence[Color | None]]] = []
        if camera is None:
            width = grid.width
            height = grid.height
            for y in range(height):
                rows.append((grid.row_chars(y), grid.row_colors(y)))
        else:
            ox, oy = camera.offset
            width = camera.viewport_width
            height = camera.viewport_height
            for vy in range(height):
                chars_row: list[str] = [filler] * width
                colors_row: list[Color | None] = [None] * width
                world_y = oy + vy
                if 0 <= world_y < grid.height:
                    src_chars = grid.row_chars(world_y)
                    src_colors = grid.row_colors(world_y)
                    start = max(0, -ox)
                    end = min(width, grid.width - ox)
                    if end > start:
                        chars_row[start:end] = src_chars[ox + start : ox + end]
                        colors_row[start:end] = src_colors[
                            ox + start : ox + end
                        ]
                rows.append((chars_row, colors_row))
        lines = [
            self._row_runs(chars, colors, 0, width, mode)
            for chars, colors in rows
        ]
        body = "\r\n".join(lines) + "\r\n"
        if mode == "plain":
            result = body
        else:
            if not self._screen_cleared:
                prefix = "\x1b[2J\x1b[H"
                self._screen_cleared = True
            else:
                prefix = "\x1b[H"
            fg = _color_escape(self.default_fg, mode, background=False)
            bg = _color_escape(self.default_bg, mode, background=True)
            result = prefix + fg + bg + body + "\x1b[0m"
        self.stream.write(result)
        self._flush()

    def _render_region(
        self,
        grid: Grid,
        region: tuple[int, int, int, int],
        mode: str,
        camera: Camera | None = None,
    ) -> None:
        rx, ry, rw, rh = region
        ox = 0
        oy = 0
        color_mode = mode != "plain"
        if camera is not None:
            ox, oy = camera.offset
            vw = camera.viewport_width
            vh = camera.viewport_height
        else:
            vw = grid.width
            vh = grid.height
        left = max(rx, ox, 0)
        right = min(rx + rw, ox + vw, grid.width)
        top = max(ry, oy, 0)
        bottom = min(ry + rh, oy + vh, grid.height)
        if bottom <= top or right <= left:
            return
        parts: list[str] = []
        for y in range(top, bottom):
            if color_mode:
                parts.append(f"\x1b[{y - oy + 1};{left - ox + 1}H")
            parts.append(
                self._row_runs(
                    grid.row_chars(y),
                    grid.row_colors(y),
                    left,
                    right,
                    mode,
                )
            )
        result = "".join(parts)
        if color_mode:
            result += "\x1b[0m"
        self.stream.write(result)
        self._flush()

    def _row_runs(
        self,
        row_chars: Sequence[str],
        row_colors: Sequence[Color | None],
        x_start: int,
        x_end: int,
        mode: str,
    ) -> str:
        max_x = len(row_colors)
        x_start = max(0, min(x_start, max_x))
        x_end = max(0, min(x_end, max_x))
        if x_end < x_start:
            x_end = x_start
        if x_start >= x_end:
            return ""
        if mode == "plain":
            return "".join(row_chars[x_start:x_end])
        parts: list[str] = []
        x = x_start
        color = row_colors[x]
        escape = _color_escape(color, mode)
        while x < x_end:
            end = x + 1
            next_escape = escape
            while end < x_end:
                next_color = row_colors[end]
                if next_color == color:
                    end += 1
                    continue
                next_escape = _color_escape(next_color, mode)
                if next_escape != escape:
                    break
                color = next_color
                end += 1
            run_chars = (
                row_chars[x] if end == x + 1 else "".join(row_chars[x:end])
            )
            if escape:
                parts.append(escape)
            parts.append(run_chars)
            if escape:
                parts.append("\x1b[0m")
            x = end
            if x < x_end:
                color = row_colors[x]
                escape = next_escape
        return "".join(parts)

    def _flush(self) -> None:
        flush = getattr(self.stream, "flush", None)
        if flush is not None:
            flush()

    def _hide_cursor(self) -> None:
        if self._cursor_hidden:
            return
        if not self._cursor_allowed():
            return
        self._cursor_hidden = True
        try:
            self.stream.write("\x1b[?25l")
            self._flush()
        except OSError:
            pass

    def _show_cursor(self) -> None:
        if not self._cursor_hidden:
            return
        self._cursor_hidden = False
        if not self._cursor_allowed():
            return
        try:
            self.stream.write("\x1b[?25h")
            self._flush()
        except OSError:
            pass

    @override
    def render_overlay(self, text: str) -> None:
        mode = self._detect_mode()
        if mode == "plain":
            return
        if self._last_camera is not None:
            width = self._last_camera.viewport_width
            height = self._last_camera.viewport_height
        elif self._last_grid_size is not None:
            width, height = self._last_grid_size
        else:
            width = self.width
            height = self.height
        row = height - 1
        padded = text[:width].ljust(width)
        self.stream.write(f"\x1b[{row + 1};1H\x1b[0m{padded}\x1b[0m")
        self._flush()

    @override
    def set_title(self, title: str) -> None:
        self.title = title
        if self._is_tty() and self._detect_mode() != "plain":
            try:
                self.stream.write(f"\x1b]0;{title}\x07")
                self._flush()
            except OSError:
                pass

    @override
    def set_size(self, width: int, height: int) -> None:
        _validate_positive_int("width", width)
        _validate_positive_int("height", height)
        self.width = width
        self.height = height

    @override
    def set_fps(self, fps: int) -> None:
        _validate_positive_int("fps", fps)
        self._fps = fps
