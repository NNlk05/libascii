from typing import Any, cast

import pytest

from libascii import Color, Grid
from libascii.shapes import Ellipse, Line, Rectangle, Triangle


def test_shape_is_abstract() -> None:
    from libascii.shapes.shape import Shape

    import abc

    assert hasattr(Shape.draw, "__isabstractmethod__")
    assert Shape.draw.__isabstractmethod__ is True


def test_rectangle_zero_height() -> None:
    try:
        Rectangle(5, 0)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for zero height")


def test_rectangle_zero_width() -> None:
    try:
        Rectangle(0, 5)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for zero width")


def test_ellipse_zero_height() -> None:
    try:
        Ellipse(5, 0)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for zero height")


def test_ellipse_zero_width() -> None:
    try:
        Ellipse(0, 5)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for zero width")


def test_triangle_zero_height() -> None:
    try:
        Triangle(5, 0)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for zero height")


def test_triangle_zero_width() -> None:
    try:
        Triangle(0, 5)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for zero width")


def test_line_draw_vertical() -> None:
    grid = Grid(5, 5)
    line = Line(2, 0, 2, 4, char="|")
    line.draw(grid)
    for y in range(5):
        assert grid.get(2, y)[0] == "|"


def test_line_draw_horizontal() -> None:
    grid = Grid(5, 5)
    line = Line(0, 2, 4, 2, char="-")
    line.draw(grid)
    for x in range(5):
        assert grid.get(x, 2)[0] == "-"


def test_line_draw_single_point() -> None:
    grid = Grid(5, 5)
    line = Line(2, 2, 2, 2, char="*")
    line.draw(grid)
    assert grid.get(2, 2)[0] == "*"


def test_rectangle_border_only_no_fill() -> None:
    grid = Grid(5, 5)
    rect = Rectangle(3, 3, fill="", border="#", border_color=Color("blue"))
    rect.draw(grid)
    assert grid.get(1, 1)[0] == " "
    assert grid.get(0, 0)[0] == "#"
    assert grid.get(0, 0)[1] == Color("blue")


def test_rectangle_individual_borders() -> None:
    grid = Grid(3, 3)
    rect = Rectangle(
        3,
        3,
        fill=".",
        border="+",
        border_top="T",
        border_bottom="B",
        border_left="L",
        border_right="R",
    )
    rect.draw(grid)
    assert grid.get(0, 0)[0] == "T"
    assert grid.get(1, 0)[0] == "T"
    assert grid.get(2, 0)[0] == "T"
    assert grid.get(0, 2)[0] == "B"
    assert grid.get(1, 2)[0] == "B"
    assert grid.get(2, 2)[0] == "B"
    assert grid.get(0, 1)[0] == "L"
    assert grid.get(2, 1)[0] == "R"
    assert grid.get(1, 1)[0] == "."


def test_triangle_border_bottom() -> None:
    grid = Grid(5, 3)
    tri = Triangle(
        5,
        3,
        fill=".",
        border="#",
        border_bottom="B",
    )
    tri.draw(grid)
    for x in range(5):
        char, _ = grid.get(x, 2)
        assert char == "B"


def test_triangle_border_left_right() -> None:
    grid = Grid(5, 3)
    tri = Triangle(
        5,
        3,
        fill=".",
        border="#",
        border_left="L",
        border_right="R",
    )
    tri.draw(grid)
    char_top, _ = grid.get(2, 0)
    assert char_top in ("L", "R", "#")


def test_rectangle_fill_color_none() -> None:
    grid = Grid(3, 3)
    rect = Rectangle(3, 3, fill=".", fill_color=None)
    rect.draw(grid)
    assert grid.get(1, 1)[1] is None


def test_line_color_none() -> None:
    grid = Grid(5, 5)
    line = Line(0, 0, 4, 4, char="*", color=None)
    line.draw(grid)
    assert grid.get(0, 0)[1] is None


def test_styled_shape_invalid_dimensions() -> None:
    bad_dimensions: list[tuple[Any, Any]] = [
        (1.5, 3),
        (3, 1.5),
        (0, 3),
        (3, 0),
        (-1, 3),
        (3, -1),
        (True, 3),
        (3, True),
    ]
    for shape_cls in (Rectangle, Ellipse, Triangle):
        for width, height in bad_dimensions:
            with pytest.raises(ValueError):
                shape_cls(width, height)


def test_styled_shape_dimensions_read_only() -> None:
    rect = Rectangle(3, 3)
    assert rect.width == 3
    assert rect.height == 3
    with pytest.raises(AttributeError):
        setattr(rect, "width", 4)
    with pytest.raises(AttributeError):
        setattr(rect, "height", 4)


def test_styled_shape_style_validation() -> None:
    Rectangle(3, 3, border="")
    with pytest.raises(ValueError):
        Rectangle(3, 3, fill="ab")
    with pytest.raises(ValueError):
        Rectangle(3, 3, fill="\n")
    with pytest.raises(ValueError):
        Rectangle(3, 3, fill_color=cast(Any, "red"))


def test_line_validation() -> None:
    with pytest.raises(ValueError):
        Line(cast(Any, 0.5), 0, 2, 2)
    with pytest.raises(ValueError):
        Line(0, 0, cast(Any, True), 1)
    with pytest.raises(ValueError):
        Line(0, 0, 1, 1, char="")
    with pytest.raises(ValueError):
        Line(0, 0, 1, 1, char="ab")
    with pytest.raises(ValueError):
        Line(0, 0, 1, 1, color=cast(Any, "red"))


def test_shapes_default_styles_write_no_empty_cells() -> None:
    grid = Grid(5, 5)
    grid.fill("X", Color("red"))
    grid.mark_clean()
    Ellipse(5, 5).draw(grid)
    Triangle(5, 3).draw(grid)
    assert grid.content == (("X",) * 5,) * 5
    assert grid.dirty is False
    assert all(color == Color("red") for row in grid.colors for color in row)


def test_ellipse_border_falls_back_to_fill() -> None:
    filled = Grid(5, 5)
    Ellipse(5, 5, fill="*", border="", fill_color=Color("red")).draw(filled)
    assert filled.get(2, 0) == ("*", Color("red"))
    assert filled.get(0, 2) == ("*", Color("red"))
    assert filled.get(2, 2) == ("*", Color("red"))
    partial = Grid(5, 5)
    Ellipse(5, 5, border="+", border_color=Color("blue")).draw(partial)
    assert partial.get(2, 0) == ("+", Color("blue"))
    assert partial.get(3, 1) == ("+", Color("blue"))
    assert partial.get(2, 2) == (" ", None)


def test_triangle_skips_empty_styles() -> None:
    border_only = Grid(5, 3)
    Triangle(5, 3, fill="", border="+").draw(border_only)
    assert border_only.get(2, 0) == ("+", None)
    assert border_only.get(2, 1) == (" ", None)
    assert border_only.get(0, 2) == ("+", None)
    assert border_only.get(2, 2) == ("+", None)
    fill_only = Grid(5, 3)
    Triangle(5, 3, fill="#", border="").draw(fill_only)
    assert fill_only.get(2, 0) == (" ", None)
    assert fill_only.get(2, 1) == ("#", None)
    assert fill_only.get(0, 2) == (" ", None)
    assert fill_only.get(2, 2) == (" ", None)


def test_rectangle_width_one_draws_middle_sides() -> None:
    grid = Grid(1, 4)
    Rectangle(1, 4, border="#").draw(grid)
    for y in range(4):
        assert grid.get(0, y)[0] == "#"


def test_rectangle_height_one_draws_row() -> None:
    grid = Grid(4, 1)
    Rectangle(4, 1, border="#").draw(grid)
    for x in range(4):
        assert grid.get(x, 0)[0] == "#"


def test_ellipse_2x2_draws_all_cells() -> None:
    grid = Grid(2, 2)
    Ellipse(2, 2, border="#", fill=".").draw(grid)
    for y in range(2):
        for x in range(2):
            assert grid.get(x, y)[0] == "#"


def test_triangle_height_one_draws_row() -> None:
    grid = Grid(5, 1)
    Triangle(5, 1, border="#").draw(grid)
    for x in range(5):
        assert grid.get(x, 0)[0] == "#"


def test_triangle_even_width_symmetric() -> None:
    grid = Grid(4, 3)
    Triangle(4, 3, border="#", fill=".").draw(grid)
    assert grid.content[0][1] == "#"
    assert grid.content[0][2] == "#"
    assert grid.content[1][1] == "#"
    assert grid.content[1][2] == "#"
    assert grid.content[2][0] == "#"
    assert grid.content[2][3] == "#"
    for row in grid.content:
        assert row == tuple(reversed(row))
    assert grid.content[0] == (" ", "#", "#", " ")
    assert grid.content[1] == (" ", "#", "#", " ")
    assert grid.content[2] == ("#", "#", "#", "#")


def test_offscreen_shapes_are_fast_and_clipped() -> None:
    grid = Grid(5, 5)
    Line(-(10**6), 0, 10**6, 0, char="-").draw(grid)
    assert grid.row_chars(0) == ("-",) * 5
    clipped = Grid(5, 5)
    Line(10**9, 10**9, 10**9 + 5, 10**9 + 5).draw(clipped)
    assert clipped.content == ((" ",) * 5,) * 5
    assert clipped.dirty is False
    offscreen = Grid(5, 5)
    Ellipse(5, 5, border="#").draw(offscreen, x=10**9, y=0)
    Triangle(5, 3, border="#").draw(offscreen, x=10**9, y=0)
    Rectangle(5, 3, border="#").draw(offscreen, x=10**9, y=0)
    Rectangle(5, 3, border="#").draw(offscreen, x=-(10**9), y=0)
    assert offscreen.content == ((" ",) * 5,) * 5
    assert offscreen.dirty is False
