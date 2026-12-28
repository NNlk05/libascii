from abc import ABC, abstractmethod

from ..color import Color
from ..grid import Grid, validate_glyph


class Shape(ABC):
    @abstractmethod
    def draw(self, grid: Grid, x: int = 0, y: int = 0) -> None:
        pass


class StyledShape(Shape):
    def __init__(
        self,
        width: int,
        height: int,
        fill: str = "",
        border: str = "",
        fill_color: Color | None = None,
        border_color: Color | None = None,
        border_top: str = "",
        border_left: str = "",
        border_right: str = "",
        border_bottom: str = "",
    ) -> None:
        for name, value in (("width", width), ("height", height)):
            if (
                not isinstance(value, int)
                or isinstance(value, bool)
                or value <= 0
            ):
                msg = f"{name} must be a positive integer"
                raise ValueError(msg)
        style_fields = (
            ("fill", fill),
            ("border", border),
            ("border_top", border_top),
            ("border_left", border_left),
            ("border_right", border_right),
            ("border_bottom", border_bottom),
        )
        for name, value in style_fields:
            if value != "":
                if (
                    not isinstance(value, str)
                    or len(value) != 1
                    or not value.isprintable()
                ):
                    msg = (
                        f"{name} must be a single printable character or empty"
                    )
                    raise ValueError(msg)
        for name, color in (
            ("fill_color", fill_color),
            ("border_color", border_color),
        ):
            if color is not None and not isinstance(color, Color):
                msg = f"{name} must be Color or None"
                raise ValueError(msg)
        self._width = width
        self._height = height
        self.fill = fill
        self.border = border
        self.fill_color = fill_color
        self.border_color = border_color
        self.border_top = border_top
        self.border_left = border_left
        self.border_right = border_right
        self.border_bottom = border_bottom

    @property
    def width(self) -> int:
        return self._width

    @property
    def height(self) -> int:
        return self._height

    def _border_char(
        self, x: int, y: int, left: int = 0, right: int = 0
    ) -> str:
        if y == 0 and self.border_top:
            return self.border_top
        if y == self.height - 1 and self.border_bottom:
            return self.border_bottom
        if x == left and self.border_left:
            return self.border_left
        if x == right and self.border_right:
            return self.border_right
        return self.border

    def _resolve_border(
        self, x: int, y: int, left: int = 0, right: int = 0
    ) -> tuple[str, Color | None] | None:
        char = self._border_char(x, y, left, right)
        if char == "":
            return None
        return (char, self.border_color)

    def _resolve_fill(self) -> tuple[str, Color | None] | None:
        if self.fill == "":
            return None
        return (self.fill, self.fill_color)

    def _resolve_border_or_fill(
        self, x: int, y: int, left: int = 0, right: int = 0
    ) -> tuple[str, Color | None] | None:
        border = self._resolve_border(x, y, left, right)
        if border is not None:
            return border
        return self._resolve_fill()
