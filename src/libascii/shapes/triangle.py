from math import ceil, floor
from typing import override

from ..color import Color
from ..grid import Grid
from .shape import StyledShape


class Triangle(StyledShape):
    @override
    def draw(self, grid: Grid, x: int = 0, y: int = 0) -> None:
        width = self.width
        height = self.height
        if (
            x + width <= 0
            or x >= grid.width
            or y + height <= 0
            or y >= grid.height
        ):
            return
        last_y = height - 1
        top_x = (width - 1) / 2
        top = (top_x, 0)
        bottom_left = (0.0, float(last_y))
        bottom_right = (float(width - 1), float(last_y))
        edges = (
            (top, bottom_left),
            (top, bottom_right),
            (bottom_left, bottom_right),
        )

        def row_interval(row_y: int) -> tuple[int, int] | None:
            xs: list[float] = []
            for (ex0, ey0), (ex1, ey1) in edges:
                if ey0 == ey1:
                    if row_y == ey0:
                        xs.append(ex0)
                        xs.append(ex1)
                elif min(ey0, ey1) <= row_y <= max(ey0, ey1):
                    ex = ex0 + (ex1 - ex0) * ((row_y - ey0) / (ey1 - ey0))
                    xs.append(ex)
            if not xs:
                return None
            min_x = min(xs)
            max_x = max(xs)
            left = floor(min_x + 0.5 - 1e-9)
            right = ceil(max_x - 0.5 + 1e-9)
            return (left, right)

        y_start = max(0, -y)
        y_end = min(height, grid.height - y)
        cells: list[tuple[int, int, str, Color | None]] = []
        for local_y in range(y_start, y_end):
            interval = row_interval(local_y)
            if interval is None:
                continue
            left, right = interval
            visible_left = max(left, -x)
            visible_right = min(right, grid.width - 1 - x)
            if visible_left > visible_right:
                continue
            for local_x in range(visible_left, visible_right + 1):
                on_border = (
                    local_x == left or local_x == right or local_y == last_y
                )
                resolved = None
                if on_border:
                    resolved = self._resolve_border(
                        local_x, local_y, left, right
                    )
                else:
                    resolved = self._resolve_fill()
                if resolved is None:
                    continue
                char, color = resolved
                cells.append((local_x + x, local_y + y, char, color))
        if cells:
            grid.set_many_unchecked(cells)
