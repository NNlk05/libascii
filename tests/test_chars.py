from typing import Any, cast

import pytest

from libascii import chars as chars_module
from libascii.chars import CharLib, get_char


def test_get_char_main_block() -> None:
    assert get_char("MAIN", "BLOCK") == "█"


def test_get_char_main_circle_filled() -> None:
    assert get_char("MAIN", "CIRCLE_FILLED") == "●"


def test_get_char_pipe_ascii_horizontal() -> None:
    assert get_char("PIPE_ASCII", "HORIZONTAL") == "-"


def test_get_char_pipe_extended_heavy_cross() -> None:
    assert get_char("PIPE_EXTENDED", "HEAVY_CROSS") == "╋"


def test_get_char_pipe_blocks_full_block() -> None:
    assert get_char("PIPE_BLOCKS", "FULL_BLOCK") == "█"


def test_get_char_pipe_extras_x() -> None:
    assert get_char("PIPE_EXTRAS", "X") == "╳"


def test_get_char_dots_middot() -> None:
    assert get_char("DOTS", "MIDDOT") == "·"


def test_get_char_arrows_double_left_right() -> None:
    assert get_char("ARROWS", "DOUBLE_LEFT_RIGHT_ARROW") == "⇔"


def test_get_char_braille_by_index() -> None:
    assert get_char("BRAILLE", cast(Any, 1)) == chr(0x2801)
    assert get_char("BRAILLE", cast(Any, 255)) == chr(0x2800 + 255)


def test_get_char_unknown_category_raises() -> None:
    try:
        get_char("UNKNOWN", "BLOCK")
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for unknown category")


def test_get_char_unknown_name_raises() -> None:
    try:
        get_char("MAIN", "DOES_NOT_EXIST")
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for unknown name")


def test_charlib_is_dict() -> None:
    assert isinstance(CharLib, dict)
    assert "MAIN" in CharLib
    assert "PIPE_ASCII" in CharLib
    assert "BRAILLE" in CharLib


def test_charlib_immutable_via_ior_and_init() -> None:
    d: Any = CharLib
    with pytest.raises(TypeError):
        d.__ior__({"X": {}})
    with pytest.raises(TypeError):
        cast(Any, CharLib).__init__({})
    with pytest.raises(TypeError):
        cast(Any, CharLib["MAIN"])["BLOCK"] = "X"
    assert not hasattr(chars_module, "_CHARLIB")
    assert "ELLIPSIS_MIDDLE" in CharLib["DOTS"]


def test_pipe_extended_turn_glyphs() -> None:
    assert get_char("PIPE_EXTENDED", "TOP_LEFT_TURN") == "┌"
    assert get_char("PIPE_EXTENDED", "TOP_RIGHT_TURN") == "┐"
    assert get_char("PIPE_EXTENDED", "BOTTOM_LEFT_TURN") == "└"
    assert get_char("PIPE_EXTENDED", "BOTTOM_RIGHT_TURN") == "┘"
    assert get_char("PIPE_EXTENDED", "HEAVY_TOP_LEFT_TURN") == "┏"
    assert get_char("PIPE_EXTENDED", "HEAVY_TOP_RIGHT_TURN") == "┓"
    assert get_char("PIPE_EXTENDED", "HEAVY_BOTTOM_LEFT_TURN") == "┗"
    assert get_char("PIPE_EXTENDED", "HEAVY_BOTTOM_RIGHT_TURN") == "┛"
    assert get_char("PIPE_EXTENDED", "DOUBLE_TOP_LEFT_TURN") == "╔"
    assert get_char("PIPE_EXTENDED", "DOUBLE_TOP_RIGHT_TURN") == "╗"
    assert get_char("PIPE_EXTENDED", "DOUBLE_BOTTOM_LEFT_TURN") == "╚"
    assert get_char("PIPE_EXTENDED", "DOUBLE_BOTTOM_RIGHT_TURN") == "╝"
    assert get_char("PIPE_EXTENDED", "ROUNDED_TOP_LEFT_TURN") == "╭"
    assert get_char("PIPE_EXTENDED", "ROUNDED_TOP_RIGHT_TURN") == "╮"
    assert get_char("PIPE_EXTENDED", "ROUNDED_BOTTOM_LEFT_TURN") == "╰"
    assert get_char("PIPE_EXTENDED", "ROUNDED_BOTTOM_RIGHT_TURN") == "╯"


def test_pipe_blocks_three_quarter_values() -> None:
    assert get_char("PIPE_BLOCKS", "RIGHT_THREE_QUARTER_BLOCK") == "▜"
    assert get_char("PIPE_BLOCKS", "UPPER_THREE_QUARTER_BLOCK") == "▛"
    assert get_char("PIPE_BLOCKS", "LEFT_THREE_QUARTER_BLOCK") == "▙"
    assert get_char("PIPE_BLOCKS", "LOWER_THREE_QUARTER_BLOCK") == "▟"


def test_pipe_ascii_complete() -> None:
    assert get_char("PIPE_ASCII", "BOTTOM_LEFT") == "\\"
    assert get_char("PIPE_ASCII", "BOTTOM_RIGHT") == "/"
    assert get_char("PIPE_ASCII", "T_DOWN") == "+"
    assert get_char("PIPE_ASCII", "T_UP") == "+"
    assert get_char("PIPE_ASCII", "T_LEFT") == "+"
    assert get_char("PIPE_ASCII", "T_RIGHT") == "+"


def test_dots_ellipsis_names() -> None:
    assert get_char("DOTS", "ELLIPSIS_MIDDLE") == "⋯"
    assert get_char("DOTS", "ELLIPSIS_VERTICAL") == "⋮"
    assert get_char("DOTS", "ELLIPSIS_DIAGONAL_RIGHT_TO_LEFT") == "⋰"
    assert get_char("DOTS", "ELLIPSIS_DIAGONAL_LEFT_TO_RIGHT") == "⋱"
    assert "ELLIPSE_MIDDLE" not in CharLib["DOTS"]


def test_braille_includes_zero() -> None:
    assert get_char("BRAILLE", 0) == chr(0x2800)
    assert get_char("BRAILLE", 255) == chr(0x2800 + 255)
    with pytest.raises(ValueError):
        get_char("BRAILLE", cast(Any, True))
    with pytest.raises(ValueError):
        get_char("BRAILLE", cast(Any, 1.0))
    with pytest.raises(ValueError):
        get_char("BRAILLE", cast(Any, "1"))
    with pytest.raises(ValueError):
        get_char("MAIN", cast(Any, 1))
    assert get_char("MAIN", "BLOCK") == "█"


def test_chars_all_and_no_main_demo() -> None:
    assert chars_module.__all__ == ["CharLib", "get_char"]
    assert hasattr(chars_module, "__all__")
