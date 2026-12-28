from typing import override

from ..color import Color
from ..grid import Grid
from .shape import StyledShape


class Rectangle(StyledShape):
    @override
    def draw(self, grid: Grid, x: int = 0, y: int = 0) -> None:
        width = self.width
        height = self.height
        gx0 = max(0, x)
        gx1 = min(grid.width, x + width)
        gy0 = max(0, y)
        gy1 = min(grid.height, y + height)
        if gx0 >= gx1 or gy0 >= gy1:
            return
        last_x = width - 1
        last_y = height - 1
        cells: list[tuple[int, int, str, Color | None]] = []
        for cell_y in range(gy0, gy1):
            y_i = cell_y - y
            for cell_x in range(gx0, gx1):
                x_i = cell_x - x
                on_border = (
                    x_i == 0 or x_i == last_x or y_i == 0 or y_i == last_y
                )
                resolved = None
                if on_border:
                    resolved = self._resolve_border(x_i, y_i, 0, last_x)
                if resolved is None:
                    resolved = self._resolve_fill()
                if resolved is None:
                    continue
                char, color = resolved
                cells.append((cell_x, cell_y, char, color))
        if cells:
            grid.set_many_unchecked(cells)
