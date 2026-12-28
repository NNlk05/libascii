import pytest
from types import SimpleNamespace
from typing import Any

from libascii import (
    grid_cell_overlap,
    point_in_rect,
    rect_overlap,
)
from libascii.particle import Particle
from libascii.shapes import Rectangle
from libascii.sprite import Sprite

_short_rect: Any = (0, 0, 2)


def test_rect_overlap_disjoint() -> None:
    assert rect_overlap((0, 0, 2, 2), (5, 5, 2, 2)) is False
    assert rect_overlap((5, 5, 2, 2), (0, 0, 2, 2)) is False


def test_rect_overlap_touching_edges_do_not_overlap() -> None:
    assert rect_overlap((0, 0, 2, 2), (2, 0, 2, 2)) is False
    assert rect_overlap((0, 0, 2, 2), (0, 2, 2, 2)) is False
    assert rect_overlap((2, 0, 2, 2), (0, 0, 2, 2)) is False
    assert rect_overlap((0, 2, 2, 2), (0, 0, 2, 2)) is False


def test_rect_overlap_nested() -> None:
    assert rect_overlap((0, 0, 5, 5), (1, 1, 2, 2)) is True
    assert rect_overlap((1, 1, 2, 2), (0, 0, 5, 5)) is True


def test_rect_overlap_identical() -> None:
    assert rect_overlap((3, 3, 4, 4), (3, 3, 4, 4)) is True


def test_rect_overlap_partial() -> None:
    assert rect_overlap((0, 0, 3, 3), (2, 2, 3, 3)) is True
    assert rect_overlap((2, 2, 3, 3), (0, 0, 3, 3)) is True


def test_rect_overlap_zero_width_or_height() -> None:
    assert rect_overlap((0, 0, 0, 5), (0, 0, 2, 2)) is False
    assert rect_overlap((0, 0, 5, 0), (0, 0, 2, 2)) is False


def test_rect_validation_numeric_types() -> None:
    bool_rect: Any = (True, 0, 2, 2)
    bool_width_rect: Any = (0, 0, True, 2)
    with pytest.raises(TypeError):
        rect_overlap(bool_rect, (0, 0, 2, 2))
    with pytest.raises(TypeError):
        rect_overlap(bool_width_rect, (0, 0, 2, 2))
    str_rect: Any = ("0", 0, 2, 2)
    none_rect: Any = (None, 0, 2, 2)
    with pytest.raises(TypeError):
        rect_overlap(str_rect, (0, 0, 2, 2))
    with pytest.raises(TypeError):
        rect_overlap(none_rect, (0, 0, 2, 2))
    assert rect_overlap((0.0, 0.0, 1.5, 1.5), (1.0, 0.0, 1.0, 1.0)) is True
    px: Any = 1.0
    py: Any = 0.5
    assert point_in_rect(px, py, (0.0, 0.0, 1.5, 1.5)) is True
    with pytest.raises(ValueError):
        rect_overlap((0, 0, float("nan"), 1), (0, 0, 1, 1))
    with pytest.raises(TypeError):
        point_in_rect(1, 1, bool_rect)
    with pytest.raises(TypeError):
        point_in_rect(1, 1, str_rect)


def test_rect_overlap_negative_width_or_height() -> None:
    with pytest.raises(ValueError):
        rect_overlap((0, 0, -1, 5), (0, 0, 2, 2))
    with pytest.raises(ValueError):
        rect_overlap((0, 0, 5, -1), (0, 0, 2, 2))


def test_rect_overlap_wrong_length() -> None:
    with pytest.raises(ValueError):
        rect_overlap(_short_rect, (0, 0, 2, 2))
    with pytest.raises(ValueError):
        rect_overlap((0, 0, 2, 2), _short_rect)


def test_point_in_rect_inside() -> None:
    assert point_in_rect(1, 1, (0, 0, 5, 5)) is True
    assert point_in_rect(0, 0, (0, 0, 5, 5)) is True
    assert point_in_rect(4, 4, (0, 0, 5, 5)) is True


def test_point_in_rect_outside() -> None:
    assert point_in_rect(5, 5, (0, 0, 5, 5)) is False
    assert point_in_rect(-1, 0, (0, 0, 5, 5)) is False
    assert point_in_rect(0, 5, (0, 0, 5, 5)) is False


def test_point_in_rect_wrong_length() -> None:
    with pytest.raises(ValueError):
        point_in_rect(1, 1, _short_rect)


def test_point_in_rect_negative_width_or_height() -> None:
    with pytest.raises(ValueError):
        point_in_rect(1, 1, (0, 0, -1, 5))
    with pytest.raises(ValueError):
        point_in_rect(1, 1, (0, 0, 5, -1))


def test_grid_cell_overlap_rect() -> None:
    assert grid_cell_overlap((0, 0, 3, 3), (2, 2, 2, 2)) is True
    assert grid_cell_overlap((5, 5, 2, 2), (0, 0, 3, 3)) is False
    assert grid_cell_overlap((2, 2, 2, 2), (0, 0, 3, 3)) is True


def test_grid_cell_overlap_wrong_length_tuple() -> None:
    with pytest.raises(ValueError):
        grid_cell_overlap((0, 0, 3), (0, 0, 3, 3))


def test_grid_cell_overlap_float_and_validation() -> None:
    assert grid_cell_overlap((0.5, 0.5, 1.0, 1.0), (0, 0, 1, 1)) is True
    str_tuple: Any = ("0", 0, 1, 1)
    bool_tuple: Any = (True, 0, 1, 1)
    with pytest.raises(TypeError):
        grid_cell_overlap(str_tuple, (0, 0, 1, 1))
    with pytest.raises(TypeError):
        grid_cell_overlap(bool_tuple, (0, 0, 1, 1))
    with pytest.raises(ValueError):
        grid_cell_overlap((0, 0, -1.5, 1), (0, 0, 1, 1))
    rect = SimpleNamespace(x=0.5, y=0.5, width=1.0, height=1.0)
    assert grid_cell_overlap(rect, (0, 0, 1, 1)) is True
    bool_shape = SimpleNamespace(x=0, y=0, width=True, height=1)
    with pytest.raises(TypeError):
        grid_cell_overlap(bool_shape, (0, 0, 1, 1))


def test_grid_cell_overlap_shape() -> None:
    rect = SimpleNamespace(x=0, y=0, width=3, height=3)
    assert grid_cell_overlap(rect, (0, 0, 3, 3)) is True
    assert grid_cell_overlap(rect, (5, 5, 2, 2)) is False


def test_grid_cell_overlap_object_requires_attributes() -> None:
    with pytest.raises(AttributeError):
        grid_cell_overlap(Rectangle(3, 3), (0, 0, 3, 3))
    with pytest.raises(AttributeError):
        grid_cell_overlap(Particle(0, 0, 0, 0, 1, "*", None), (0, 0, 3, 3))
    with pytest.raises(AttributeError):
        grid_cell_overlap(Sprite([[["#"]]], 10), (0, 0, 3, 3))
