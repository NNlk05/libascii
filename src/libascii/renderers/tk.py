from __future__ import annotations

import tkinter as tk
from collections.abc import Callable, Sequence
from typing import override

from ..camera import Camera
from ..color import Color
from ..grid import Grid
from .._utils.keymapping import expand_keybinding, normalize_key_name
from .._renderers.base import Renderer


def _validate_positive_int(name: str, value: int) -> None:
    if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
        msg = f"{name} must be a positive integer"
        raise ValueError(msg)


class TkRenderer(Renderer):
    def __init__(
        self,
        width: int,
        height: int,
        title: str,
        default_bg: Color,
        default_fg: Color,
        fps: int,
        font_size: int = 10,
    ) -> None:
        super().__init__()
        _validate_positive_int("width", width)
        _validate_positive_int("height", height)
        _validate_positive_int("fps", fps)
        _validate_positive_int("font_size", font_size)
        self.width = width
        self.height = height
        self.title = title
        self.default_bg = default_bg
        self.default_fg = default_fg
        self._fps = fps
        self.font_size = font_size

        self.root: tk.Tk | None = None
        self.area: tk.Text | None = None
        self._running = False

        self._tag_configured: set[str] = set()
        self._row_cache: list[str] = []
        self._color_cache: list[list[Color | None]] = []
        self._str_cache: dict[str | None, str] = {}
        self._render_key: tuple[object, ...] | None = None
        self._last_camera: Camera | None = None
        self._last_grid_size: tuple[int, int] | None = None

    @override
    def start(self) -> None:
        if self._running or self.root is not None:
            return
        root = tk.Tk()
        root.title(self.title)
        root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root = root
        area = tk.Text(
            root,
            width=self.width,
            height=self.height,
            font=("Courier", self.font_size),
            bg=str(self.default_bg),
            fg=str(self.default_fg),
            padx=0,
            pady=0,
            borderwidth=0,
            highlightthickness=0,
            wrap="none",
        )
        self.area = area
        area.pack()
        area.focus_set()
        self._tag_configured = set()
        self._row_cache = []
        self._color_cache = []
        self._str_cache = {}
        self._render_key = None
        self._last_camera = None
        self._last_grid_size = None

        area.bind("<B1-Motion>", self._prevent_selection)
        area.bind("<KeyPress>", self._on_key_press)
        area.bind("<KeyRelease>", self._on_key_release)
        area.bind("<Button-1>", self._on_mouse_down)
        area.bind("<ButtonRelease-1>", self._on_mouse_up)

        self._running = True
        self.render(self._empty_grid())

    def _on_close(self) -> None:
        self.stop()

    @override
    def stop(self) -> None:
        if not self._running and self.root is None:
            return
        self._running = False
        area = self.area
        self.area = None
        if area is not None:
            try:
                area.destroy()
            except tk.TclError:
                pass
        root = self.root
        self.root = None
        if root is not None:
            try:
                root.destroy()
            except tk.TclError:
                pass
        self._tag_configured = set()
        self._row_cache = []
        self._color_cache = []
        self._str_cache = {}
        self._render_key = None
        self._last_camera = None
        self._last_grid_size = None

    @override
    def update(self) -> None:
        root = self.root
        if root is not None:
            try:
                root.update()
            except tk.TclError:
                if self._running:
                    raise
                return
        if not self._running:
            return
        for callback in list(self._frame_bindings):
            callback()

    def _view_geometry(
        self, grid: Grid, camera: Camera | None
    ) -> tuple[int, int, int, int]:
        if camera is None:
            return 0, 0, grid.width, grid.height
        ox, oy = camera.offset
        return ox, oy, camera.viewport_width, camera.viewport_height

    def _view_rows(
        self, grid: Grid, camera: Camera | None
    ) -> tuple[list[list[str]], list[list[Color | None]]]:
        ox, oy, vw, vh = self._view_geometry(grid, camera)
        rows: list[list[str]] = []
        colors: list[list[Color | None]] = []
        for vy in range(vh):
            world_y = oy + vy
            if 0 <= world_y < grid.height:
                source_chars = grid.row_chars(world_y)
                source_colors = grid.row_colors(world_y)
                row_chars: list[str] = []
                row_colors: list[Color | None] = []
                for vx in range(vw):
                    world_x = ox + vx
                    if 0 <= world_x < grid.width:
                        row_chars.append(source_chars[world_x])
                        row_colors.append(source_colors[world_x])
                    else:
                        row_chars.append(grid.filler)
                        row_colors.append(None)
                rows.append(row_chars)
                colors.append(row_colors)
            else:
                rows.append([grid.filler] * vw)
                colors.append([None] * vw)
        return rows, colors

    @override
    def render(
        self,
        grid: Grid,
        camera: Camera | None = None,
        region: tuple[int, int, int, int] | None = None,
    ) -> None:
        if self.area is None:
            return
        self._last_camera = camera
        self._last_grid_size = (grid.width, grid.height)
        ox, oy, vw, vh = self._view_geometry(grid, camera)
        camera_state: tuple[object, ...] | None
        if camera is None:
            camera_state = None
        else:
            camera_state = (
                camera.offset,
                camera.viewport_width,
                camera.viewport_height,
                camera.world_width,
                camera.world_height,
            )
        render_key: tuple[object, ...] = (
            camera_state,
            grid.width,
            grid.height,
        )
        area = self.area
        if self._render_key != render_key:
            rows, colors = self._view_rows(grid, camera)
            row_strings = ["".join(row) for row in rows]
            area.delete("1.0", tk.END)
            area.insert("1.0", "\n".join(row_strings) + "\n")
            self._row_cache = row_strings
            self._color_cache = [[None] * vw for _ in range(vh)]
            all_rows = set(range(vh))
            self._apply_colors(
                colors,
                wiped_rows=all_rows,
                dirty_color_rows=all_rows,
            )
            if hasattr(area, "config"):
                try:
                    area.config(width=vw, height=vh)
                except tk.TclError:
                    pass
            self._render_key = render_key
            return
        rows, colors = self._view_rows(grid, camera)
        if region is None:
            wiped_rows: set[int] = set()
            for vy in range(vh):
                row_str = "".join(rows[vy])
                cached = (
                    self._row_cache[vy] if vy < len(self._row_cache) else None
                )
                if cached == row_str:
                    continue
                line = f"{vy + 1}."
                area.delete(f"{line}0", f"{line}end")
                area.insert(f"{line}0", row_str)
                if vy < len(self._row_cache):
                    self._row_cache[vy] = row_str
                else:
                    while len(self._row_cache) < vy:
                        self._row_cache.append("")
                    self._row_cache.append(row_str)
                wiped_rows.add(vy)
            self._apply_colors(
                colors,
                wiped_rows=wiped_rows,
                dirty_color_rows={
                    y - oy for y in grid.dirty_color_rows if 0 <= y - oy < vh
                },
            )
            return
        rx, ry, rw, rh = region
        left = max(rx, ox, 0)
        top = max(ry, oy, 0)
        right = min(rx + rw, ox + vw, grid.width)
        bottom = min(ry + rh, oy + vh, grid.height)
        if right <= left or bottom <= top:
            return
        vy_start = max(0, top - oy)
        vy_end = min(vh, bottom - oy)
        vx_start = max(0, left - ox)
        vx_end = min(vw, right - ox)
        wiped_rows = set()
        for vy in range(vy_start, vy_end):
            fresh_slice = "".join(rows[vy][vx_start:vx_end])
            cached_row = self._row_cache[vy]
            if cached_row[vx_start:vx_end] == fresh_slice:
                continue
            line = f"{vy + 1}."
            area.delete(f"{line}{vx_start}", f"{line}{vx_end}")
            area.insert(f"{line}{vx_start}", fresh_slice)
            self._row_cache[vy] = (
                cached_row[:vx_start] + fresh_slice + cached_row[vx_end:]
            )
            wiped_rows.add(vy)
        self._apply_colors(
            colors,
            start_row=vy_start,
            end_row=vy_end,
            wiped_rows=wiped_rows,
            dirty_color_rows={
                y - oy
                for y in grid.dirty_color_rows
                if top <= y < bottom and 0 <= y - oy < vh
            },
        )

    @override
    def render_overlay(self, text: str) -> None:
        if self.area is None:
            return
        if self._last_camera is not None:
            vw = self._last_camera.viewport_width
            vh = self._last_camera.viewport_height
        elif self._last_grid_size is not None:
            vw, vh = self._last_grid_size
        else:
            vw = self.width
            vh = self.height
        padded = text[:vw].ljust(vw)
        line = f"{vh}."
        area = self.area
        area.delete(f"{line}0", f"{line}end")
        area.insert(f"{line}0", padded)
        while len(self._row_cache) < vh:
            self._row_cache.append("")
        self._row_cache[vh - 1] = padded
        while len(self._color_cache) < vh:
            self._color_cache.append([None] * vw)
        self._color_cache[vh - 1] = [None] * vw

    def _color_str(self, color: Color | None) -> str:
        if color is None:
            return ""
        key = color.value
        if key not in self._str_cache:
            self._str_cache[key] = str(color)
        return self._str_cache[key]

    def _apply_colors(
        self,
        colors: Sequence[Sequence[Color | None]],
        start_row: int = 0,
        end_row: int | None = None,
        wiped_rows: set[int] | None = None,
        dirty_color_rows: set[int] | None = None,
    ) -> None:
        if self.area is None:
            return
        if end_row is None:
            end_row = len(colors)
        rows = len(colors)
        cols = len(colors[0]) if rows else 0
        shadow: list[list[Color | None]] = self._color_cache
        if len(shadow) != rows or any(len(row) != cols for row in shadow):
            resized: list[list[Color | None]] = [
                [None] * cols for _ in range(rows)
            ]
            shadow = resized
            self._color_cache = shadow
        use_shadow = rows > 0 and cols > 0
        area = self.area
        tag_ranges: dict[str, list[tuple[str, str]]] = {}
        for y in range(start_row, end_row):
            if y >= len(colors):
                break
            row = colors[y]
            row_wiped = wiped_rows is not None and y in wiped_rows
            if (
                not row_wiped
                and dirty_color_rows is not None
                and y not in dirty_color_rows
            ):
                continue
            shadow_row: list[Color | None] | None
            if use_shadow:
                if row_wiped:
                    shadow_row = [None] * len(row)
                    shadow[y] = shadow_row
                else:
                    shadow_row = shadow[y]
            else:
                shadow_row = None
            line_prefix = f"{y + 1}."
            x = 0
            row_len = len(row)
            while x < row_len:
                color = row[x]
                color_str = self._color_str(color)
                if not color_str:
                    if shadow_row is not None:
                        old = shadow_row[x]
                        if old is not None:
                            old_str = self._color_str(old)
                            if old_str:
                                area.tag_remove(
                                    old_str,
                                    f"{line_prefix}{x}",
                                    f"{line_prefix}{x + 1}",
                                )
                        shadow_row[x] = color
                    x += 1
                    continue
                changed = (
                    shadow_row is None or row_wiped or shadow_row[x] != color
                )
                start = x
                x += 1
                while x < row_len:
                    next_color = row[x]
                    next_str = self._color_str(next_color)
                    if next_str != color_str:
                        break
                    next_changed = (
                        shadow_row is None
                        or row_wiped
                        or shadow_row[x] != next_color
                    )
                    if next_changed != changed:
                        break
                    x += 1
                end = x
                if changed:
                    tag_ranges.setdefault(color_str, []).append(
                        (f"{line_prefix}{start}", f"{line_prefix}{end}")
                    )
                    if shadow_row is not None and not row_wiped:
                        for xx in range(start, end):
                            old = shadow_row[xx]
                            if old is not None and old != color:
                                old_str = self._color_str(old)
                                if old_str:
                                    area.tag_remove(
                                        old_str,
                                        f"{line_prefix}{xx}",
                                        f"{line_prefix}{xx + 1}",
                                    )
                if shadow_row is not None:
                    for xx in range(start, end):
                        shadow_row[xx] = row[xx]
                x = end
        for color_str, ranges in tag_ranges.items():
            if color_str not in self._tag_configured:
                area.tag_config(color_str, foreground=color_str)
                self._tag_configured.add(color_str)
            for start_idx, end_idx in ranges:
                area.tag_add(color_str, start_idx, end_idx)

    @override
    def set_title(self, title: str) -> None:
        self.title = title
        if self.root is not None:
            self.root.title(title)

    @override
    def set_size(self, width: int, height: int) -> None:
        _validate_positive_int("width", width)
        _validate_positive_int("height", height)
        self.width = width
        self.height = height
        self._row_cache = []
        self._color_cache = []
        self._render_key = None
        area = self.area
        if area is not None and hasattr(area, "config"):
            try:
                area.config(width=width, height=height)
            except tk.TclError:
                pass

    @override
    def set_fps(self, fps: int) -> None:
        _validate_positive_int("fps", fps)
        self._fps = fps

    @staticmethod
    def _prevent_selection(event: tk.Event[tk.Misc]) -> str:
        return "break"

    def _event_modifiers(self, event: tk.Event[tk.Misc]) -> frozenset[str]:
        state = int(getattr(event, "state", 0))
        modifiers: set[str] = set()
        if state & 0x1:
            modifiers.add("shift")
        if state & 0x4:
            modifiers.add("ctrl")
        if state & (0x8 | 0x20000):
            modifiers.add("alt")
        if state & (0x40 | 0x80):
            modifiers.add("meta")
        return frozenset(modifiers)

    def _event_key(
        self, event: tk.Event[tk.Misc]
    ) -> tuple[str, frozenset[str]]:
        keysym = str(event.keysym)
        modifiers = set(self._event_modifiers(event))
        if not keysym:
            return "", frozenset(modifiers)
        if len(keysym) == 1 and keysym.isalpha() and keysym.isupper():
            keysym = keysym.lower()
            modifiers.add("shift")
        return normalize_key_name(keysym), frozenset(modifiers)

    def _dispatch_key_event(
        self,
        event: tk.Event[tk.Misc],
        bindings: Sequence[tuple[str, Callable[[str], None]]],
    ) -> str:
        if not self._running:
            return "break"
        key, modifiers = self._event_key(event)
        if not key:
            return "break"
        for keybinding, callback in list(bindings):
            for bound_modifiers, bound_key in expand_keybinding(keybinding):
                if (bound_modifiers, bound_key) == (modifiers, key):
                    callback(key)
                    break
        return "break"

    def _on_key_press(self, event: tk.Event[tk.Misc]) -> str:
        return self._dispatch_key_event(event, self._key_down_bindings)

    def _on_key_release(self, event: tk.Event[tk.Misc]) -> str:
        return self._dispatch_key_event(event, self._key_up_bindings)

    def _mouse_coords(
        self, event: tk.Event[tk.Misc]
    ) -> tuple[int, int] | None:
        area = self.area
        if area is None:
            return None
        line, col = area.index(f"@{event.x},{event.y}").split(".")
        view_x = int(col)
        view_y = int(line) - 1
        if self._last_camera is not None:
            ox, oy = self._last_camera.offset
        else:
            ox = 0
            oy = 0
        world_x = view_x + ox
        world_y = view_y + oy
        if self._last_grid_size is not None:
            grid_width, grid_height = self._last_grid_size
            if not (0 <= world_x < grid_width and 0 <= world_y < grid_height):
                return None
        return (world_x, world_y)

    def _on_mouse_down(self, event: tk.Event[tk.Misc]) -> None:
        coords = self._mouse_coords(event)
        if coords is None:
            return
        for callback in list(self._mouse_down_bindings):
            callback(coords)

    def _on_mouse_up(self, event: tk.Event[tk.Misc]) -> None:
        coords = self._mouse_coords(event)
        if coords is None:
            return
        for callback in list(self._mouse_up_bindings):
            callback(coords)

    def _empty_grid(self) -> Grid:
        return Grid(self.width, self.height)
