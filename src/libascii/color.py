import re
from typing import override

_HEX_RE = re.compile(r"^#[0-9A-Fa-f]{3}(?:[0-9A-Fa-f]{3})?$")


class Color:
    __slots__ = ("_value",)

    def __init__(
        self, value: str | tuple[int, int, int] | None = None
    ) -> None:
        if isinstance(value, tuple):
            if len(value) != 3 or not all(
                isinstance(c, int)
                and not isinstance(c, bool)
                and 0 <= c <= 255
                for c in value
            ):
                msg = "RGB tuple must contain 3 integers in range 0-255"
                raise ValueError(msg)
            r, g, b = value
            self._value: str | None = f"#{r:02x}{g:02x}{b:02x}"
        elif value is None:
            self._value = None
        elif isinstance(value, str):
            if value == "":
                self._value = None
            elif value.startswith("#"):
                self._value = _normalize_hex(value)
            else:
                self._value = value
        else:
            msg = "color value must be a str, an RGB tuple, or None"
            raise ValueError(msg)

    @property
    def value(self) -> str | None:
        return self._value

    @classmethod
    def from_hex(cls, hex_str: str) -> "Color":
        if not isinstance(hex_str, str) or not _HEX_RE.fullmatch(hex_str):
            msg = "hex string must be in format #RGB or #RRGGBB"
            raise ValueError(msg)
        return cls(_normalize_hex(hex_str))

    @override
    def __str__(self) -> str:
        return self._value if self._value is not None else ""

    @override
    def __repr__(self) -> str:
        return f"Color({self._value!r})"

    @override
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Color):
            return NotImplemented
        return self._value == other._value

    @override
    def __hash__(self) -> int:
        return hash(self._value)


def _normalize_hex(value: str) -> str:
    lowered = value.lower()
    if _HEX_RE.fullmatch(lowered) and len(lowered) == 4:
        return "#" + "".join(c * 2 for c in lowered[1:])
    return lowered
