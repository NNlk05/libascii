from typing import override

from .color import Color


def validate_glyph(char: str, label: str = "char") -> None:
    if not isinstance(char, str) or len(char) != 1 or not char.isprintable():
        msg = f"{label} must be a single printable character"
        raise ValueError(msg)


class Grid:
    __slots__ = (
        "_width",
        "_height",
        "_filler",
        "_content",
        "_colors",
        "_dirty_flags",
        "_dirty_count",
        "_dirty_cells_list",
        "_dirty_color_rows",
        "_fully_dirty",
        "_clean_chars",
        "_clean_colors",
    )

    def __init__(self, width: int, height: int, filler: str = " ") -> None:
        if (
            not isinstance(width, int)
            or isinstance(width, bool)
            or not isinstance(height, int)
            or isinstance(height, bool)
            or width <= 0
            or height <= 0
        ):
            msg = "width and height must be positive integers"
            raise ValueError(msg)
        validate_glyph(filler, "filler")
        self._width = width
        self._height = height
        self._filler = filler
        self._clean_chars: list[str] = [filler] * width
        self._clean_colors: list[Color | None] = [None] * width
        self._content: list[list[str]] = [
            list(self._clean_chars) for _ in range(height)
        ]
        self._colors: list[list[Color | None]] = [
            list(self._clean_colors) for _ in range(height)
        ]
        self._dirty_flags: list[list[bool]] = [
            [False] * width for _ in range(height)
        ]
        self._dirty_count: int = 0
        self._dirty_cells_list: list[tuple[int, int]] = []
        self._dirty_color_rows: set[int] = set()
        self._fully_dirty: bool = False

    @property
    def width(self) -> int:
        return self._width

    @property
    def height(self) -> int:
        return self._height

    @property
    def filler(self) -> str:
        return self._filler

    @property
    def content(self) -> tuple[tuple[str, ...], ...]:
        return tuple(tuple(row) for row in self._content)

    @property
    def colors(self) -> tuple[tuple[Color | None, ...], ...]:
        return tuple(tuple(row) for row in self._colors)

    def _check_row(self, y: int) -> None:
        if not 0 <= y < self._height:
            msg = (
                f"row {y} out of bounds for grid {self._width}x{self._height}"
            )
            raise IndexError(msg)

    def row_chars(self, y: int) -> tuple[str, ...]:
        self._check_row(y)
        return tuple(self._content[y])

    def row_colors(self, y: int) -> tuple[Color | None, ...]:
        self._check_row(y)
        return tuple(self._colors[y])

    @property
    def dirty(self) -> bool:
        return self._fully_dirty or self._dirty_count > 0

    @property
    def dirty_cells(self) -> frozenset[tuple[int, int]]:
        if self._fully_dirty:
            return frozenset(
                (x, y) for x in range(self._width) for y in range(self._height)
            )
        dirty_flags = self._dirty_flags
        return frozenset(
            (x, y) for x, y in self._dirty_cells_list if dirty_flags[y][x]
        )

    @property
    def dirty_color_rows(self) -> set[int]:
        return set(self._dirty_color_rows)

    def mark_clean(self) -> None:
        dirty_flags = self._dirty_flags
        if self._fully_dirty:
            for row in dirty_flags:
                for i in range(len(row)):
                    row[i] = False
        else:
            for x, y in self._dirty_cells_list:
                dirty_flags[y][x] = False
        self._dirty_cells_list.clear()
        self._dirty_color_rows.clear()
        self._dirty_count = 0
        self._fully_dirty = False

    def mark_all_dirty(self) -> None:
        width = self._width
        height = self._height
        self._dirty_flags = [[True] * width for _ in range(height)]
        self._dirty_cells_list = [
            (x, y) for y in range(height) for x in range(width)
        ]
        self._dirty_count = width * height
        self._dirty_color_rows = set(range(height))
        self._fully_dirty = True

    def mark_cells_clean(self, cells: list[tuple[int, int]]) -> None:
        height = self._height
        width = self._width
        dirty_flags = self._dirty_flags
        cleaned = False
        for x, y in cells:
            if 0 <= x < width and 0 <= y < height and dirty_flags[y][x]:
                dirty_flags[y][x] = False
                self._dirty_count -= 1
                cleaned = True
        if cleaned:
            self._dirty_cells_list[:] = [
                (x, y)
                for (x, y) in self._dirty_cells_list
                if dirty_flags[y][x]
            ]
            rows_with_dirty = {y for _, y in self._dirty_cells_list}
            if self._dirty_count == 0:
                self._dirty_color_rows.clear()
                self._fully_dirty = False
            else:
                self._dirty_color_rows = {
                    row
                    for row in self._dirty_color_rows
                    if row in rows_with_dirty
                }
                self._fully_dirty = self._dirty_count == width * height

    def dirty_regions(self) -> list[tuple[int, int, int, int]]:
        if self._fully_dirty:
            return [(0, 0, self._width, self._height)]
        if self._dirty_count == 0:
            return []
        rows: dict[int, list[int]] = {}
        dirty_flags = self._dirty_flags
        for x, y in self._dirty_cells_list:
            if not dirty_flags[y][x]:
                continue
            rows.setdefault(y, []).append(x)
        if not rows:
            return []
        regions: list[tuple[int, int, int, int]] = []
        for y in sorted(rows):
            xs = sorted(set(rows[y]))
            start_x = xs[0]
            prev_x = xs[0]
            for x in xs[1:]:
                if x == prev_x + 1:
                    prev_x = x
                    continue
                regions.append((start_x, y, prev_x - start_x + 1, 1))
                start_x = x
                prev_x = x
            regions.append((start_x, y, prev_x - start_x + 1, 1))
        return regions

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self._width and 0 <= y < self._height

    def _check_bounds(self, x: int, y: int) -> None:
        if not self.in_bounds(x, y):
            msg = (
                f"coordinates ({x}, {y}) out of bounds for grid "
                f"{self._width}x{self._height}"
            )
            raise IndexError(msg)

    def _mark_dirty_cell(self, x: int, y: int) -> None:
        if not self._dirty_flags[y][x]:
            self._dirty_flags[y][x] = True
            self._dirty_count += 1
            self._dirty_cells_list.append((x, y))
            if self._dirty_count == self._width * self._height:
                self._fully_dirty = True

    def set(
        self,
        x: int,
        y: int,
        char: str,
        color: Color | None = None,
    ) -> None:
        self._check_bounds(x, y)
        validate_glyph(char)
        old_color = self._colors[y][x]
        if self._content[y][x] == char and old_color == color:
            return
        self._content[y][x] = char
        self._colors[y][x] = color
        if old_color != color:
            self._dirty_color_rows.add(y)
        self._mark_dirty_cell(x, y)

    def _write_cells(
        self,
        cells: list[tuple[int, int, str, Color | None]],
        *,
        check_bounds: bool,
        validate: bool,
    ) -> None:
        width = self._width
        height = self._height
        if check_bounds:
            for x, y, _, _ in cells:
                if not (0 <= x < width and 0 <= y < height):
                    msg = (
                        f"coordinates ({x}, {y}) out of bounds for grid "
                        f"{width}x{height}"
                    )
                    raise IndexError(msg)
        if validate:
            for _, _, char, _ in cells:
                validate_glyph(char)
        content = self._content
        colors = self._colors
        for x, y, char, color in cells:
            old_color = colors[y][x]
            if content[y][x] == char and old_color == color:
                continue
            content[y][x] = char
            colors[y][x] = color
            if old_color != color:
                self._dirty_color_rows.add(y)
            self._mark_dirty_cell(x, y)

    def set_many(
        self, cells: list[tuple[int, int, str, Color | None]]
    ) -> None:
        self._write_cells(cells, check_bounds=True, validate=True)

    def set_many_unchecked(
        self, cells: list[tuple[int, int, str, Color | None]]
    ) -> None:
        self._write_cells(cells, check_bounds=False, validate=False)

    def set_text(
        self,
        x: int,
        y: int,
        text: str,
        color: Color | None = None,
    ) -> None:
        if not (0 <= y < self._height):
            msg = (
                f"coordinates ({x}, {y}) out of bounds for grid "
                f"{self._width}x{self._height}"
            )
            raise IndexError(msg)
        if text == "":
            return
        if x >= self._width:
            msg = (
                f"coordinates ({x}, {y}) out of bounds for grid "
                f"{self._width}x{self._height}"
            )
            raise IndexError(msg)
        for ch in text:
            validate_glyph(ch)
        text_len = len(text)
        if x + text_len <= 0:
            return
        x_start = max(0, x)
        x_end = min(self._width, x + text_len)
        cells = [
            (col, y, text[col - x], color) for col in range(x_start, x_end)
        ]
        self._write_cells(cells, check_bounds=False, validate=False)

    def blit_rows(
        self,
        x: int,
        y: int,
        chars: list[list[str]],
        colors: list[list[Color | None]] | None = None,
    ) -> None:
        height = len(chars)
        if height == 0:
            return
        width = len(chars[0])
        if width == 0:
            return
        for row in chars:
            for cell in row:
                validate_glyph(cell)
        grid_w = self._width
        grid_h = self._height
        if x >= grid_w or x + width <= 0:
            return
        if y >= grid_h or y + height <= 0:
            return
        x_start = max(0, x)
        x_end = min(grid_w, x + width)
        col_start = x_start - x
        col_end = x_end - x
        span = x_end - x_start
        y_start = max(0, y)
        y_end = min(grid_h, y + height)
        content = self._content
        grid_colors = self._colors
        cells: list[tuple[int, int, str, Color | None]] = []
        for gy in range(y_start, y_end):
            row_idx = gy - y
            row_chars = chars[row_idx][col_start:col_end]
            row_chars = (row_chars + [self._filler] * span)[:span]
            if colors is not None and row_idx < len(colors):
                src_colors = colors[row_idx]
                for offset in range(span):
                    gx = x_start + offset
                    local = col_start + offset
                    if local < len(src_colors):
                        cell_color = src_colors[local]
                    else:
                        cell_color = grid_colors[gy][gx]
                    cells.append((gx, gy, row_chars[offset], cell_color))
            else:
                for offset in range(span):
                    gx = x_start + offset
                    cells.append(
                        (
                            gx,
                            gy,
                            row_chars[offset],
                            grid_colors[gy][gx],
                        )
                    )
        self._write_cells(cells, check_bounds=False, validate=False)

    def get(self, x: int, y: int) -> tuple[str, Color | None]:
        self._check_bounds(x, y)
        return self._content[y][x], self._colors[y][x]

    def __getitem__(self, key: tuple[int, int]) -> tuple[str, Color | None]:
        x, y = key
        return self.get(x, y)

    def __setitem__(
        self,
        key: tuple[int, int],
        value: tuple[str, Color | None],
    ) -> None:
        x, y = key
        char, color = value
        self.set(x, y, char, color)

    def fill(
        self,
        char: str,
        color: Color | None = None,
        force: bool = False,
    ) -> None:
        validate_glyph(char)
        width = self._width
        height = self._height
        content = self._content
        colors = self._colors
        if char == self._filler and color is None:
            target_chars = self._clean_chars
            target_colors = self._clean_colors
        else:
            target_chars = [char] * width
            target_colors = [color] * width
        changed = force
        for y in range(height):
            if content[y] != target_chars or colors[y] != target_colors:
                changed = True
            content[y][:] = target_chars
            colors[y][:] = target_colors
        if not changed:
            return
        self._dirty_flags = [[True] * width for _ in range(height)]
        self._dirty_cells_list = [
            (x, y) for y in range(height) for x in range(width)
        ]
        self._dirty_count = width * height
        self._dirty_color_rows = set(range(height))
        self._fully_dirty = True

    def clear(self) -> None:
        self.fill(self._filler, None)

    @override
    def __repr__(self) -> str:
        return (
            f"Grid(width={self._width}, height={self._height}, "
            f"filler={self._filler!r})"
        )
