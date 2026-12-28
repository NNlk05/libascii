from math import ceil, floor, sqrt
from typing import override

from ..color import Color
from ..grid import Grid
from .shape import StyledShape


_ELLIPSE_EPSILON = 1e-9


class Ellipse(StyledShape):
    _ellipse_cache_key: tuple[int, int] | None = None
    _ellipse_intervals: list[tuple[int, int]] = []

    def _get_intervals(self) -> list[tuple[int, int]]:
        width = self.width
        height = self.height
        key = (width, height)
        if self._ellipse_cache_key != key:
            cx = (width - 1) / 2
            cy = (height - 1) / 2
            rx = max((width - 1) / 2, _ELLIPSE_EPSILON)
            ry = max((height - 1) / 2, _ELLIPSE_EPSILON)
            intervals: list[tuple[int, int]] = []
            for y in range(height):
                dy = (y - cy) / ry
                dy2 = dy * dy
                if dy2 > 1.0 + _ELLIPSE_EPSILON:
                    lo = floor(cx)
                    hi = ceil(cx)
                    intervals.append((lo, hi))
                    continue
                dx_max = rx * sqrt(max(0.0, 1.0 - dy2))
                raw_left = cx - dx_max
                raw_right = cx + dx_max
                x_left = ceil(raw_left - _ELLIPSE_EPSILON)
                x_right = floor(raw_right + _ELLIPSE_EPSILON)
                if x_left > x_right:
                    x_left = floor(cx)
                    x_right = ceil(cx)
                if x_left < 0:
                    x_left = 0
                if x_right >= width:
                    x_right = width - 1
                intervals.append((x_left, x_right))
            self._ellipse_cache_key = key
            self._ellipse_intervals = intervals
        return self._ellipse_intervals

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
        intervals = self._get_intervals()
        last_y = height - 1
        y_start = max(0, -y)
        y_end = min(height, grid.height - y)
        cells: list[tuple[int, int, str, Color | None]] = []
        for local_y in range(y_start, y_end):
            interval = intervals[local_y]
            x_left, x_right = interval
            prev = intervals[local_y - 1] if local_y > 0 else None
            nxt = intervals[local_y + 1] if local_y < last_y else None
            visible_left = max(x_left, -x)
            visible_right = min(x_right, grid.width - 1 - x)
            if visible_left > visible_right:
                continue
            for local_x in range(visible_left, visible_right + 1):
                top_outside = local_y == 0 or (
                    prev is not None
                    and (local_x < prev[0] or local_x > prev[1])
                )
                bottom_outside = local_y == last_y or (
                    nxt is not None and (local_x < nxt[0] or local_x > nxt[1])
                )
                on_border = (
                    local_x == x_left
                    or local_x == x_right
                    or top_outside
                    or bottom_outside
                )
                resolved = None
                if on_border:
                    resolved = self._resolve_border(
                        local_x, local_y, x_left, x_right
                    )
                    if resolved is None:
                        resolved = self._resolve_fill()
                else:
                    resolved = self._resolve_fill()
                if resolved is None:
                    continue
                char, color = resolved
                cells.append((local_x + x, local_y + y, char, color))
        if cells:
            grid.set_many_unchecked(cells)
