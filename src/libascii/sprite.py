from __future__ import annotations

import math
import os

from .color import Color
from .grid import Grid, validate_glyph


def _mirror[T](
    rows: list[list[T]],
    flip_h: bool,
    flip_v: bool,
) -> list[list[T]]:
    if not flip_h and not flip_v:
        return rows
    result = rows
    if flip_v:
        result = result[::-1]
    if flip_h:
        result = [row[::-1] for row in result]
    return result


class Sprite:
    __slots__ = (
        "_frames",
        "_colors",
        "_fps",
        "loop",
        "flip_h",
        "flip_v",
        "_frame_duration",
        "_frame_index",
        "_elapsed",
        "_playing",
        "_finished",
        "_cached_chars",
        "_cached_flip_h",
        "_cached_flip_v",
        "_cached_frame_index",
        "_cached_colors",
        "_cached_colors_flip_h",
        "_cached_colors_flip_v",
        "_cached_colors_frame_index",
    )

    def __init__(
        self,
        frames: list[list[list[str]]],
        fps: int,
        loop: bool = True,
        colors: list[list[list[Color | None]]] | None = None,
    ) -> None:
        if not frames:
            msg = "frames must not be empty"
            raise ValueError(msg)
        height = len(frames[0])
        width = len(frames[0][0]) if height > 0 else 0
        if width <= 0 or height <= 0:
            msg = "frames must not be empty"
            raise ValueError(msg)
        for frame in frames:
            if len(frame) != height:
                msg = "all frames must have the same dimensions"
                raise ValueError(msg)
            for row in frame:
                if len(row) != width:
                    msg = "all frames must have the same dimensions"
                    raise ValueError(msg)
                for cell in row:
                    validate_glyph(cell, "sprite cell")
        if colors is not None:
            if len(colors) != len(frames):
                msg = "colors must match frames"
                raise ValueError(msg)
            for frame_colors, frame in zip(colors, frames):
                if len(frame_colors) != len(frame):
                    msg = "colors must match frames"
                    raise ValueError(msg)
                for color_row, char_row in zip(frame_colors, frame):
                    if len(color_row) != len(char_row):
                        msg = "colors must match frames"
                        raise ValueError(msg)
                    for color in color_row:
                        if color is not None and not isinstance(color, Color):
                            msg = "colors must be Color or None"
                            raise ValueError(msg)
        self._frames = [[list(row) for row in frame] for frame in frames]
        self._colors = (
            None
            if colors is None
            else [[list(row) for row in frame] for frame in colors]
        )
        self._fps = 0
        self._frame_duration = 0.0
        self.fps = fps
        self.loop = loop
        self.flip_h = False
        self.flip_v = False
        self._frame_index = 0
        self._elapsed = 0.0
        self._playing = False
        self._finished = False
        self._cached_chars: list[list[str]] | None = None
        self._cached_flip_h = self.flip_h
        self._cached_flip_v = self.flip_v
        self._cached_frame_index = self._frame_index
        self._cached_colors: list[list[Color | None]] | None = None
        self._cached_colors_flip_h = self.flip_h
        self._cached_colors_flip_v = self.flip_v
        self._cached_colors_frame_index = self._frame_index

    @property
    def frames(self) -> list[list[list[str]]]:
        return [[list(row) for row in frame] for frame in self._frames]

    @property
    def colors(self) -> list[list[list[Color | None]]] | None:
        if self._colors is None:
            return None
        return [[list(row) for row in frame] for frame in self._colors]

    @property
    def current_frame(self) -> int:
        return self._frame_index

    @property
    def is_playing(self) -> bool:
        return self._playing

    @property
    def finished(self) -> bool:
        return self._finished

    @property
    def fps(self) -> int:
        return self._fps

    @fps.setter
    def fps(self, value: int) -> None:
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            msg = "fps must be a positive integer"
            raise ValueError(msg)
        self._fps = value
        self._frame_duration = 1.0 / value

    def play(self) -> None:
        if self._finished:
            self._frame_index = 0
            self._elapsed = 0.0
            self._finished = False
        self._playing = True

    def pause(self) -> None:
        self._playing = False

    def stop(self) -> None:
        self._playing = False
        self._frame_index = 0
        self._elapsed = 0.0
        self._finished = False

    def update(self, dt: float) -> None:
        if (
            not isinstance(dt, (int, float))
            or isinstance(dt, bool)
            or not math.isfinite(dt)
        ):
            msg = "dt must be a finite number"
            raise ValueError(msg)
        if not self._playing:
            return
        if dt <= 0:
            return
        self._elapsed += float(dt)
        frame_duration = self._frame_duration
        frames_advanced = int(self._elapsed / frame_duration + 1e-9)
        if frames_advanced <= 0:
            return
        self._elapsed -= frames_advanced * frame_duration
        if self._elapsed < 0:
            self._elapsed = 0.0
        self._frame_index += frames_advanced
        if self._frame_index >= len(self._frames):
            if self.loop:
                self._frame_index %= len(self._frames)
            else:
                self._frame_index = len(self._frames) - 1
                self._playing = False
                self._finished = True

    def _current_chars(self) -> list[list[str]]:
        if (
            self._cached_chars is not None
            and self.flip_h == self._cached_flip_h
            and self.flip_v == self._cached_flip_v
            and self._frame_index == self._cached_frame_index
        ):
            return self._cached_chars
        self._cached_chars = _mirror(
            self._frames[self._frame_index],
            self.flip_h,
            self.flip_v,
        )
        self._cached_flip_h = self.flip_h
        self._cached_flip_v = self.flip_v
        self._cached_frame_index = self._frame_index
        return self._cached_chars

    def _current_colors(
        self,
    ) -> list[list[Color | None]] | None:
        if self._colors is None:
            return None
        if (
            self._cached_colors is not None
            and self.flip_h == self._cached_colors_flip_h
            and self.flip_v == self._cached_colors_flip_v
            and self._frame_index == self._cached_colors_frame_index
        ):
            return self._cached_colors
        self._cached_colors = _mirror(
            self._colors[self._frame_index],
            self.flip_h,
            self.flip_v,
        )
        self._cached_colors_flip_h = self.flip_h
        self._cached_colors_flip_v = self.flip_v
        self._cached_colors_frame_index = self._frame_index
        return self._cached_colors

    def draw(self, grid: Grid, x: int, y: int) -> None:
        chars = self._current_chars()
        colors = self._current_colors()
        grid.blit_rows(x, y, chars, colors)

    @staticmethod
    def from_xpm_string(
        data: str,
        fps: int | None = None,
        loop: bool | None = None,
    ) -> Sprite:
        lines = [line.rstrip("\r") for line in data.split("\n")]
        index = 0
        (
            width,
            height,
            num_colors,
            num_frames,
            index,
        ) = _parse_xpm_header(lines, index)
        color_map, index = _parse_xpm_color_map(lines, index, num_colors)
        index = _skip_blank_lines(lines, index)
        frames: list[list[list[str]]] = []
        frame_colors: list[list[list[Color | None]]] = []
        for _ in range(num_frames):
            grid_chars, grid_colors, index = _parse_xpm_frame(
                lines, index, width, height, color_map
            )
            frames.append(grid_chars)
            frame_colors.append(grid_colors)
            index = _skip_blank_lines(lines, index)
        meta_fps, meta_loop, index = _parse_xpm_metadata(lines, index)
        resolved_fps = (
            fps
            if fps is not None
            else (meta_fps if meta_fps is not None else 10)
        )
        resolved_loop = (
            loop
            if loop is not None
            else (meta_loop if meta_loop is not None else True)
        )
        return Sprite(
            frames,
            fps=resolved_fps,
            loop=resolved_loop,
            colors=frame_colors,
        )

    @staticmethod
    def from_xpm_file(
        path: str | os.PathLike[str],
        fps: int | None = None,
        loop: bool | None = None,
    ) -> Sprite:
        with open(path, encoding="utf-8") as handle:
            data = handle.read()
        return Sprite.from_xpm_string(data, fps=fps, loop=loop)

    def to_xpm_string(self) -> str:
        if not self._frames:
            msg = "sprite has no frames"
            raise ValueError(msg)
        height = len(self._frames[0])
        width = len(self._frames[0][0]) if height > 0 else 0
        num_frames = len(self._frames)
        for frame in self._frames:
            for row in frame:
                for cell in row:
                    validate_glyph(cell, "sprite cell")
        color_map = _build_xpm_color_map(self)
        num_colors = len(color_map)
        lines: list[str] = []
        _append_xpm_header(lines, width, height, num_colors, num_frames, 1)
        _append_xpm_colors(lines, color_map)
        _append_xpm_frames(lines, self._frames, num_frames)
        lines.append(f"; fps={self._fps} loop={str(self.loop).lower()}")
        return "\n".join(lines)


def _skip_blank_lines(lines: list[str], index: int) -> int:
    while index < len(lines) and lines[index] == "":
        index += 1
    return index


def _parse_xpm_header(
    lines: list[str], index: int
) -> tuple[int, int, int, int, int]:
    index = _skip_blank_lines(lines, index)
    if index >= len(lines):
        msg = "xpm header is missing"
        raise ValueError(msg)
    header = lines[index].split()
    index += 1
    if len(header) not in (4, 5):
        msg = f"xpm header must have 4 or 5 fields, got {len(header)}"
        raise ValueError(msg)
    try:
        width = int(header[0])
        height = int(header[1])
        num_colors = int(header[2])
        if len(header) == 4:
            num_frames = 1
            cpp = int(header[3])
        else:
            num_frames = int(header[3])
            cpp = int(header[4])
    except ValueError:
        msg = "xpm header fields must be integers"
        raise ValueError(msg) from None
    if width <= 0 or height <= 0:
        msg = "xpm width and height must be positive"
        raise ValueError(msg)
    if num_colors < 0:
        msg = "xpm color count must be non-negative"
        raise ValueError(msg)
    if num_frames <= 0:
        msg = "xpm frame count must be positive"
        raise ValueError(msg)
    if cpp != 1:
        msg = (
            "xpm chars-per-pixel must be 1; multi-character cells "
            "are not supported"
        )
        raise ValueError(msg)
    return width, height, num_colors, num_frames, index


def _parse_xpm_color_map(
    lines: list[str], index: int, num_colors: int
) -> tuple[dict[str, Color | None], int]:
    index = _skip_blank_lines(lines, index)
    color_map: dict[str, Color | None] = {}
    for _ in range(num_colors):
        if index >= len(lines):
            msg = "xpm color section is truncated"
            raise ValueError(msg)
        line = lines[index]
        index += 1
        if line == "":
            msg = "xpm color line is empty"
            raise ValueError(msg)
        char_key = line[0]
        color_text = line[1:].strip()
        if color_text == "":
            msg = "xpm color line is missing a color"
            raise ValueError(msg)
        if char_key in color_map:
            msg = f"duplicate xpm color key: {char_key!r}"
            raise ValueError(msg)
        color_map[char_key] = (
            None if color_text == "None" else Color(color_text)
        )
    return color_map, index


def _parse_xpm_frame(
    lines: list[str],
    index: int,
    width: int,
    height: int,
    color_map: dict[str, Color | None],
) -> tuple[list[list[str]], list[list[Color | None]], int]:
    grid_chars: list[list[str]] = []
    grid_colors: list[list[Color | None]] = []
    for _ in range(height):
        if index >= len(lines):
            msg = "xpm frame rows are truncated"
            raise ValueError(msg)
        line = lines[index]
        index += 1
        if len(line) != width:
            msg = (
                f"xpm row length mismatch: expected {width} "
                f"chars, got {len(line)}"
            )
            raise ValueError(msg)
        row_chars: list[str] = []
        row_colors: list[Color | None] = []
        for cell_x in range(width):
            cell_str = line[cell_x]
            if cell_str not in color_map:
                msg = f"xpm cell is not in the color map: {cell_str!r}"
                raise ValueError(msg)
            row_chars.append(cell_str)
            row_colors.append(color_map[cell_str])
        grid_chars.append(row_chars)
        grid_colors.append(row_colors)
    return grid_chars, grid_colors, index


def _parse_xpm_metadata(
    lines: list[str], index: int
) -> tuple[int | None, bool | None, int]:
    index = _skip_blank_lines(lines, index)
    fps: int | None = None
    loop: bool | None = None
    while index < len(lines):
        line = lines[index]
        index += 1
        if line.startswith("; "):
            for part in line[2:].split():
                if part.startswith("fps="):
                    try:
                        fps = int(part[4:])
                    except ValueError:
                        msg = "invalid xpm fps metadata"
                        raise ValueError(msg) from None
                elif part.startswith("loop="):
                    value = part[5:].lower()
                    if value == "true":
                        loop = True
                    elif value == "false":
                        loop = False
                    else:
                        msg = "invalid xpm loop metadata"
                        raise ValueError(msg)
            continue
        msg = "unexpected trailing xpm data"
        raise ValueError(msg)
    return fps, loop, index


def _build_xpm_color_map(
    sprite: Sprite,
) -> dict[str, Color | None]:
    color_map: dict[str, Color | None] = {}
    for frame_idx, frame in enumerate(sprite._frames):
        frame_colors = (
            sprite._colors[frame_idx] if sprite._colors is not None else None
        )
        for row_idx, row in enumerate(frame):
            for col_idx, cell in enumerate(row):
                color: Color | None = None
                if frame_colors is not None:
                    color = frame_colors[row_idx][col_idx]
                if cell in color_map and color_map[cell] != color:
                    msg = "xpm cell has conflicting colors across frames"
                    raise ValueError(msg)
                color_map[cell] = color
    return color_map


def _append_xpm_header(
    lines: list[str],
    width: int,
    height: int,
    num_colors: int,
    num_frames: int,
    cpp: int,
) -> None:
    lines.append(f"{width} {height} {num_colors} {num_frames} {cpp}")
    lines.append("")


def _append_xpm_colors(
    lines: list[str],
    color_map: dict[str, Color | None],
) -> None:
    for char, color in color_map.items():
        color_str = "None" if color is None else str(color)
        lines.append(f"{char} {color_str}")
    lines.append("")


def _append_xpm_frames(
    lines: list[str],
    frames: list[list[list[str]]],
    num_frames: int,
) -> None:
    for frame_idx, frame in enumerate(frames):
        for row in frame:
            lines.append("".join(row))
        if frame_idx < num_frames - 1:
            lines.append("")
