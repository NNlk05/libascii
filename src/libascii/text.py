from __future__ import annotations

from .color import Color
from .grid import Grid


def wrap(text: str, width: int) -> list[str]:
    if width <= 0:
        msg = f"width must be positive, got {width!r}"
        raise ValueError(msg)
    if text == "":
        return []
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    result: list[str] = []
    for paragraph in normalized.split("\n"):
        if paragraph == "":
            result.append("")
            continue
        indent_len = len(paragraph) - len(paragraph.lstrip(" \t"))
        indent = paragraph[:indent_len]
        words = paragraph[indent_len:].split()
        if not words:
            result.append(indent[:width])
            continue
        if len(indent) >= width:
            result.append(indent[:width])
            indent = ""
        current = indent
        current_has_word = False
        lines: list[str] = []
        for word in words:
            pending = word
            while pending:
                separator = 1 if current_has_word else 0
                remaining = width - len(current) - separator
                if remaining <= 0:
                    lines.append(current)
                    current = ""
                    current_has_word = False
                    continue
                if len(pending) <= remaining:
                    if current_has_word:
                        current += " "
                    current += pending
                    current_has_word = True
                    pending = ""
                elif not current_has_word and current == "":
                    lines.append(pending[:width])
                    pending = pending[width:]
                else:
                    if (
                        current_has_word
                        and len(pending) <= width - len(current) - 1
                    ):
                        current += " " + pending
                        current_has_word = True
                        pending = ""
                    else:
                        lines.append(current)
                        current = ""
                        current_has_word = False
        if current_has_word or current != "":
            lines.append(current)
        if not lines:
            lines.append("")
        result.extend(lines)
    return result


def align(line: str, width: int, mode: str = "left") -> str:
    if width <= 0:
        msg = f"width must be positive, got {width!r}"
        raise ValueError(msg)
    if mode not in ("left", "right", "center"):
        msg = f"unknown align mode: {mode!r}"
        raise ValueError(msg)
    if len(line) >= width:
        return line[:width]
    padding = width - len(line)
    if mode == "left":
        return line + " " * padding
    if mode == "right":
        return " " * padding + line
    left = padding // 2
    right = padding - left
    return " " * left + line + " " * right


def draw_text(
    grid: Grid,
    x: int,
    y: int,
    lines: str | list[str],
    color: Color | None = None,
    align_mode: str = "left",
) -> None:
    if align_mode not in ("left", "right", "center"):
        msg = f"unknown align mode: {align_mode!r}"
        raise ValueError(msg)
    if isinstance(lines, str):
        normalized = lines.replace("\r\n", "\n").replace("\r", "\n")
        lines = normalized.split("\n")
    if not (0 <= y < grid.height) or x >= grid.width:
        msg = (
            f"coordinates ({x}, {y}) out of bounds for grid "
            f"{grid.width}x{grid.height}"
        )
        raise IndexError(msg)
    cells: list[tuple[int, int, str, Color | None]] = []
    for row, line in enumerate(lines):
        gy = y + row
        if not 0 <= gy < grid.height:
            continue
        if x < 0:
            available_width = grid.width
        else:
            available_width = grid.width - x
        if available_width <= 0:
            continue
        if len(line) >= available_width:
            visible_line = line[:available_width]
            offset = 0
        else:
            visible_line = line
            padding = available_width - len(line)
            if align_mode == "left":
                offset = 0
            elif align_mode == "right":
                offset = padding
            else:
                offset = padding // 2
        for col, ch in enumerate(visible_line):
            gx = x + offset + col
            if 0 <= gx < grid.width:
                cells.append((gx, gy, ch, color))
    if cells:
        grid.set_many(cells)
