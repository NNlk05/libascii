import pytest

from libascii import Color, Grid


def test_init_defaults() -> None:
    grid = Grid(5, 3)
    assert grid.width == 5
    assert grid.height == 3
    assert grid.filler == " "
    assert grid.content == ((" ",) * 5,) * 3
    assert grid.colors == ((None,) * 5,) * 3


def test_init_custom_filler() -> None:
    grid = Grid(2, 2, filler=".")
    assert grid.filler == "."
    assert grid.content == ((".", "."), (".", "."))


def test_set_and_get() -> None:
    grid = Grid(3, 3)
    grid.set(1, 1, "X", Color("red"))
    char, color = grid.get(1, 1)
    assert char == "X"
    assert color == Color("red")


def test_set_out_of_bounds_raises() -> None:
    grid = Grid(3, 3)
    for x, y in [(-1, 0), (0, -1), (3, 0), (0, 3)]:
        try:
            grid.set(x, y, "X")
        except IndexError:
            pass
        else:
            raise AssertionError(f"expected IndexError for ({x}, {y})")


def test_get_out_of_bounds_raises() -> None:
    grid = Grid(3, 3)
    for x, y in [(-1, 0), (0, -1), (3, 0), (0, 3)]:
        try:
            grid.get(x, y)
        except IndexError:
            pass
        else:
            raise AssertionError(f"expected IndexError for ({x}, {y})")


def test_set_many() -> None:
    grid = Grid(3, 3)
    grid.set_many([(0, 0, "a", None), (2, 2, "z", Color("blue"))])
    assert grid.get(0, 0) == ("a", None)
    assert grid.get(2, 2) == ("z", Color("blue"))


def test_set_many_rejects_out_of_bounds() -> None:
    grid = Grid(3, 3)
    with pytest.raises(IndexError):
        grid.set_many([(0, 0, "a", None), (5, 5, "x", None)])
    assert grid.get(0, 0) == (" ", None)
    assert grid.dirty is False


def test_fill() -> None:
    grid = Grid(3, 2)
    grid.fill("#", Color("red"))
    assert all(cell == "#" for row in grid.content for cell in row)
    assert all(cell == Color("red") for row in grid.colors for cell in row)


def test_clear() -> None:
    grid = Grid(3, 2, filler=".")
    grid.fill("#")
    grid.clear()
    assert all(cell == "." for row in grid.content for cell in row)
    assert all(cell is None for row in grid.colors for cell in row)


def test_getitem_setitem() -> None:
    grid = Grid(3, 3)
    grid[1, 1] = ("X", Color("green"))
    assert grid[1, 1] == ("X", Color("green"))
    grid[2, 0] = ("Y", Color("blue"))
    assert grid[2, 0] == ("Y", Color("blue"))
    assert grid.get(2, 0) == ("Y", Color("blue"))


def test_repr() -> None:
    grid = Grid(4, 2, filler=".")
    assert repr(grid) == "Grid(width=4, height=2, filler='.')"


def test_negative_width_rejected() -> None:
    try:
        Grid(-1, 3)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for negative width")


def test_negative_height_rejected() -> None:
    try:
        Grid(3, -1)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for negative height")


def test_zero_width_rejected() -> None:
    try:
        Grid(0, 3)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for zero width")


def test_zero_height_rejected() -> None:
    try:
        Grid(3, 0)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for zero height")


def test_in_bounds() -> None:
    grid = Grid(3, 2)
    assert grid.in_bounds(0, 0) is True
    assert grid.in_bounds(2, 1) is True
    assert grid.in_bounds(3, 0) is False
    assert grid.in_bounds(0, 2) is False
    assert grid.in_bounds(-1, 0) is False
    assert grid.in_bounds(0, -1) is False


def test_dirty_flag_set() -> None:
    grid = Grid(3, 3)
    assert grid.dirty is False
    grid.set(0, 0, "X")
    assert grid.dirty is True


def test_dirty_flag_set_many() -> None:
    grid = Grid(3, 3)
    grid.set_many([(0, 0, "a", None)])
    assert grid.dirty is True


def test_dirty_flag_fill() -> None:
    grid = Grid(3, 3)
    grid.fill("#")
    assert grid.dirty is True


def test_dirty_flag_clear() -> None:
    grid = Grid(3, 3)
    grid.fill("#")
    assert grid.dirty is True
    grid.clear()
    assert grid.dirty is True


def test_dirty_mark_clean() -> None:
    grid = Grid(3, 3)
    grid.set(0, 0, "X")
    assert grid.dirty is True
    grid.mark_clean()
    assert grid.dirty is False


def test_dirty_mark_cells_clean() -> None:
    grid = Grid(3, 3)
    grid.set(0, 0, "X")
    grid.set(1, 1, "Y")
    grid.set(2, 2, "Z")
    assert grid.dirty is True
    grid.mark_cells_clean([(0, 0), (1, 1)])
    assert grid.dirty is True
    grid.mark_cells_clean([(2, 2)])
    assert grid.dirty is False


def test_dirty_mark_cells_clean_nonexistent() -> None:
    grid = Grid(3, 3)
    grid.set(0, 0, "X")
    grid.mark_cells_clean([(5, 5)])
    assert grid.dirty is True


def test_grid_set_text_in_bounds() -> None:
    grid = Grid(10, 5)
    grid.set_text(2, 2, "hello", Color("red"))
    assert grid.get(2, 2) == ("h", Color("red"))
    assert grid.get(6, 2) == ("o", Color("red"))
    assert grid.get(7, 2) == (" ", None)
    assert grid.dirty is True
    assert grid.dirty_regions() == [(2, 2, 5, 1)]


def test_dirty_regions_scattered_cells() -> None:
    grid = Grid(10, 5)
    grid.set(0, 0, "A")
    grid.set(9, 4, "B")
    regions = grid.dirty_regions()
    assert regions == [(0, 0, 1, 1), (9, 4, 1, 1)]


def test_grid_set_text_clipped() -> None:
    grid = Grid(10, 5)
    grid.set_text(-2, 1, "test")
    assert grid.get(0, 1) == ("s", None)
    assert grid.get(1, 1) == ("t", None)
    assert grid.get(2, 1) == (" ", None)
    grid.set_text(8, 3, "world")
    assert grid.get(8, 3) == ("w", None)
    assert grid.get(9, 3) == ("o", None)


def test_grid_set_text_out_of_bounds() -> None:
    grid = Grid(5, 5)
    with pytest.raises(IndexError):
        grid.set_text(0, -1, "abc")
    with pytest.raises(IndexError):
        grid.set_text(0, 5, "abc")
    with pytest.raises(IndexError):
        grid.set_text(10, 2, "abc")
    grid.set_text(-10, 2, "abc")
    assert grid.dirty is False
    grid2 = Grid(3, 3)
    grid2.set_text(0, 0, "")
    assert not grid2.dirty
    assert grid2.dirty_color_rows == set()
    grid3 = Grid(3, 3)
    grid3.mark_clean()
    grid3.set_text(10, 0, "")
    assert not grid3.dirty
    assert grid3.dirty_color_rows == set()
    with pytest.raises(IndexError):
        grid3.set_text(0, 5, "")


def test_fill_noop_already_uniform() -> None:
    grid = Grid(3, 3)
    grid.fill("#")
    grid.mark_clean()
    assert grid.dirty is False
    grid.fill("#")
    assert grid.dirty is False


def test_fill_force_marks_dirty() -> None:
    grid = Grid(3, 3)
    grid.fill("#")
    grid.mark_clean()
    assert grid.dirty is False
    grid.fill("#", force=True)
    assert grid.dirty is True


def test_clear_noop_already_blank() -> None:
    grid = Grid(3, 3, filler=".")
    grid.clear()
    grid.mark_clean()
    assert grid.dirty is False
    grid.clear()
    assert grid.dirty is False


def test_glyph_validation() -> None:
    with pytest.raises(ValueError):
        Grid(3, 3, filler="")
    with pytest.raises(ValueError):
        Grid(3, 3, filler="ab")
    with pytest.raises(ValueError):
        Grid(3, 3, filler="\n")
    grid = Grid(3, 3)
    with pytest.raises(ValueError):
        grid.set(0, 0, "")
    with pytest.raises(ValueError):
        grid.set(0, 0, "ab")
    with pytest.raises(ValueError):
        grid.set(0, 0, "\n")
    with pytest.raises(ValueError):
        grid.fill("")


def test_batch_glyph_validation() -> None:
    grid = Grid(3, 3)
    with pytest.raises(ValueError):
        grid.set_many([(0, 0, "a", None), (1, 0, "", None)])
    assert grid.get(0, 0) == (" ", None)
    assert grid.dirty is False
    with pytest.raises(ValueError):
        grid.set_many([(0, 0, "a", None), (1, 0, "\t", None)])
    assert grid.get(0, 0) == (" ", None)
    assert grid.dirty is False
    grid.set(1, 1, "b", Color("red"))
    grid.mark_clean()
    grid.set_many([(1, 1, "b", Color("red"))])
    assert grid.dirty is False
    assert grid.dirty_color_rows == set()


def test_set_many_unchecked_no_precheck() -> None:
    grid = Grid(3, 3)
    grid.set_many_unchecked([(0, 0, "X", Color("red"))])
    assert grid.get(0, 0) == ("X", Color("red"))
    assert grid.dirty is True
    assert grid.dirty_cells == frozenset({(0, 0)})
    assert grid.dirty_color_rows == {0}
    grid.set_many_unchecked([(0, 0, "X", Color("red"))])
    assert grid.dirty_cells == frozenset({(0, 0)})
    assert grid.dirty_color_rows == {0}
    grid.set_many_unchecked([(1, 1, "ab", None)])
    assert grid.get(1, 1) == ("ab", None)


def test_dirty_flag_invariants() -> None:
    grid = Grid(3, 3)
    grid.fill("#", Color("red"))
    assert grid.dirty is True
    assert grid.dirty_cells == frozenset(
        (x, y) for x in range(3) for y in range(3)
    )
    assert grid.dirty_color_rows == {0, 1, 2}
    assert grid.dirty_regions() == [(0, 0, 3, 3)]
    grid.mark_cells_clean([(0, 0)])
    assert grid.dirty is True
    assert (0, 0) not in grid.dirty_cells
    assert len(grid.dirty_cells) == 8
    assert grid._fully_dirty is False
    assert grid.dirty_color_rows == {0, 1, 2}
    grid.mark_cells_clean(list(grid.dirty_cells))
    assert grid.dirty is False
    assert grid.dirty_cells == frozenset()
    assert grid.dirty_color_rows == set()
    grid.mark_all_dirty()
    assert grid.dirty is True
    assert grid.dirty_cells == frozenset(
        (x, y) for x in range(3) for y in range(3)
    )
    assert grid.dirty_color_rows == {0, 1, 2}
    grid.mark_clean()
    assert grid.dirty is False
    assert grid.dirty_cells == frozenset()
    assert grid.dirty_color_rows == set()


def test_dirty_regions_per_row_runs() -> None:
    grid = Grid(10, 5)
    grid.set(0, 0, "a")
    grid.set(2, 0, "b")
    grid.set(5, 0, "c")
    assert grid.dirty_regions() == [
        (0, 0, 1, 1),
        (2, 0, 1, 1),
        (5, 0, 1, 1),
    ]
    grid.set(0, 1, "d")
    grid.set(1, 1, "e")
    assert grid.dirty_regions() == [
        (0, 0, 1, 1),
        (2, 0, 1, 1),
        (5, 0, 1, 1),
        (0, 1, 2, 1),
    ]
    grid2 = Grid(10, 5)
    grid2.set(0, 0, "a")
    grid2.set(1, 1, "b")
    assert grid2.dirty_regions() == [(0, 0, 1, 1), (1, 1, 1, 1)]


def test_color_change_marks_color_row() -> None:
    grid = Grid(3, 3)
    grid.set(1, 1, "a", Color("red"))
    grid.mark_clean()
    grid.set(1, 1, "a", Color("blue"))
    assert grid.dirty is True
    assert grid.dirty_color_rows == {1}
    assert grid.get(1, 1) == ("a", Color("blue"))
    grid.mark_clean()
    grid.set(1, 1, "a", Color("blue"))
    assert grid.dirty is False
    assert grid.dirty_color_rows == set()
    grid.mark_clean()
    grid.set_text(0, 0, "ab", Color("green"))
    grid.mark_clean()
    grid.set_text(0, 0, "ab", Color("yellow"))
    assert grid.dirty is True
    assert grid.dirty_color_rows == {0}
    grid3 = Grid(3, 3)
    grid3.set(0, 0, "a", Color("red"))
    grid3.mark_clean()
    grid3.blit_rows(0, 0, [["a"]])
    assert grid3.get(0, 0) == ("a", Color("red"))
    assert grid3.dirty is False
    assert grid3.dirty_color_rows == set()
    grid3.blit_rows(0, 0, [["b"]])
    assert grid3.get(0, 0) == ("b", Color("red"))
    assert grid3.dirty is True
    assert grid3.dirty_color_rows == set()
    grid4 = Grid(3, 3)
    grid4.set(1, 0, "x", Color("red"))
    grid4.set(2, 0, "y", Color("blue"))
    grid4.mark_clean()
    grid4.blit_rows(0, 0, [["a", "b", "c"]], [[Color("green")]])
    assert grid4.get(0, 0) == ("a", Color("green"))
    assert grid4.get(1, 0) == ("b", Color("red"))
    assert grid4.get(2, 0) == ("c", Color("blue"))


def test_row_accessors_and_read_only_props() -> None:
    grid = Grid(3, 2, filler=".")
    grid.set(1, 0, "X", Color("red"))
    assert grid.row_chars(0) == (".", "X", ".")
    assert grid.row_colors(0) == (None, Color("red"), None)
    assert grid.row_chars(1) == (".", ".", ".")
    assert grid.row_colors(1) == (None, None, None)
    with pytest.raises(IndexError):
        grid.row_chars(-1)
    with pytest.raises(IndexError):
        grid.row_chars(2)
    with pytest.raises(IndexError):
        grid.row_colors(-1)
    with pytest.raises(IndexError):
        grid.row_colors(2)
    with pytest.raises(AttributeError):
        setattr(grid, "width", 5)
    with pytest.raises(AttributeError):
        setattr(grid, "height", 5)
    with pytest.raises(AttributeError):
        setattr(grid, "filler", "#")


def test_set_text_validation() -> None:
    grid = Grid(10, 5)
    with pytest.raises(ValueError):
        grid.set_text(0, 0, "a\nb")
    assert grid.dirty is False
    assert grid.get(0, 0) == (" ", None)
    with pytest.raises(ValueError):
        grid.set_text(0, 0, "a\tb")
    assert grid.dirty is False
    grid.set_text(8, 3, "world")
    assert grid.get(8, 3) == ("w", None)
    assert grid.get(9, 3) == ("o", None)
    grid2 = Grid(10, 5)
    grid2.set_text(2, 2, "hello", Color("red"))
    assert grid2.dirty_regions() == [(2, 2, 5, 1)]


def test_blit_rows_validation() -> None:
    grid = Grid(5, 5)
    with pytest.raises(ValueError):
        grid.blit_rows(0, 0, [["a", ""]])
    assert grid.dirty is False
    with pytest.raises(ValueError):
        grid.blit_rows(0, 0, [["a"], ["\n"]])
    assert grid.dirty is False
    grid.blit_rows(10, 0, [["a"]])
    assert grid.dirty is False
    grid.blit_rows(0, 10, [["a"]])
    assert grid.dirty is False
    grid.blit_rows(-1, -1, [["a", "b"], ["c", "d"]])
    assert grid.get(0, 0) == ("d", None)
    assert grid.get(1, 0) == (" ", None)
    assert grid.get(0, 1) == (" ", None)
    grid2 = Grid(2, 2)
    grid2.set(0, 0, "x", Color("blue"))
    grid2.mark_clean()
    grid2.blit_rows(0, 0, [["y"]], [[Color("blue")]])
    assert grid2.get(0, 0) == ("y", Color("blue"))
    assert grid2.dirty_color_rows == set()
