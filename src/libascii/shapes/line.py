from typing import override

from ..color import Color
from ..grid import Grid, validate_glyph
from .shape import Shape


class Line(Shape):
    def __init__(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        char: str = "#",
        color: Color | None = None,
    ) -> None:
        for name, value in (
            ("x1", x1),
            ("y1", y1),
            ("x2", x2),
            ("y2", y2),
        ):
            if not isinstance(value, int) or isinstance(value, bool):
                msg = f"{name} must be an integer"
                raise ValueError(msg)
        validate_glyph(char)
        if color is not None and not isinstance(color, Color):
            msg = "color must be Color or None"
            raise ValueError(msg)
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        self.char = char
        self.color = color

    @override
    def draw(self, grid: Grid, x: int = 0, y: int = 0) -> None:
        char = self.char
        color = self.color
        x0 = self.x1 + x
        y0 = self.y1 + y
        x1 = self.x2 + x
        y1 = self.y2 + y
        if grid.width == 0 or grid.height == 0:
            return
        dx = x1 - x0
        dy = y1 - y0
        t0 = 0.0
        t1 = 1.0
        p_values = (-dx, dx, -dy, dy)
        q_values = (
            x0,
            (grid.width - 1) - x0,
            y0,
            (grid.height - 1) - y0,
        )
        for p_value, q_value in zip(p_values, q_values):
            if p_value == 0:
                if q_value < 0:
                    return
                continue
            ratio = q_value / p_value
            if p_value < 0:
                if ratio > t1:
                    return
                if ratio > t0:
                    t0 = ratio
            else:
                if ratio < t0:
                    return
                if ratio < t1:
                    t1 = ratio
        if t0 > t1:
            return
        cx0 = int(round(x0 + t0 * dx))
        cy0 = int(round(y0 + t0 * dy))
        cx1 = int(round(x0 + t1 * dx))
        cy1 = int(round(y0 + t1 * dy))
        adx = abs(cx1 - cx0)
        ady = abs(cy1 - cy0)
        sx = 1 if cx0 < cx1 else -1
        sy = 1 if cy0 < cy1 else -1
        err = adx - ady
        gx = cx0
        gy = cy0
        steps = max(adx, ady)
        cells: list[tuple[int, int, str, Color | None]] = []
        for _ in range(steps + 1):
            if grid.in_bounds(gx, gy):
                cells.append((gx, gy, char, color))
            if gx == cx1 and gy == cy1:
                break
            e2 = 2 * err
            if e2 > -ady:
                err -= ady
                gx += sx
            if e2 < adx:
                err += adx
                gy += sy
        if cells:
            grid.set_many_unchecked(cells)
