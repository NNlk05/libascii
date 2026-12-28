from __future__ import annotations

import math

Number = int | float
Rect = tuple[Number, Number, Number, Number]


def _validate_rect(rect: object) -> Rect:
    if not isinstance(rect, (tuple, list)) or len(rect) != 4:
        msg = "rect must be a 4-tuple of (x, y, width, height)"
        raise ValueError(msg)
    values: list[Number] = []
    for value in rect:
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            msg = "rect values must be int or float"
            raise TypeError(msg)
        if not math.isfinite(value):
            msg = "rect values must be finite"
            raise ValueError(msg)
        values.append(value)
    return (values[0], values[1], values[2], values[3])


def rect_overlap(
    r1: Rect,
    r2: Rect,
) -> bool:
    x1, y1, w1, h1 = _validate_rect(r1)
    x2, y2, w2, h2 = _validate_rect(r2)
    if w1 < 0 or h1 < 0 or w2 < 0 or h2 < 0:
        msg = "width and height must be non-negative"
        raise ValueError(msg)
    return not (
        x1 + w1 <= x2 or x2 + w2 <= x1 or y1 + h1 <= y2 or y2 + h2 <= y1
    )


def point_in_rect(
    px: int,
    py: int,
    rect: Rect,
) -> bool:
    x, y, w, h = _validate_rect(rect)
    if w < 0 or h < 0:
        msg = "width and height must be non-negative"
        raise ValueError(msg)
    return x <= px < x + w and y <= py < y + h


def grid_cell_overlap(
    shape_or_rect: Rect | object,
    grid_region_rect: Rect,
) -> bool:
    if isinstance(shape_or_rect, (tuple, list)):
        shape_rect = _validate_rect(shape_or_rect)
    else:
        shape_rect = _validate_rect(
            (
                getattr(shape_or_rect, "x"),
                getattr(shape_or_rect, "y"),
                getattr(shape_or_rect, "width"),
                getattr(shape_or_rect, "height"),
            )
        )
    return rect_overlap(shape_rect, grid_region_rect)
