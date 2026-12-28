import pytest

from libascii._utils.keymapping import expand_keybinding, keybinding_to_events


def test_expand_keybinding_single_key() -> None:
    result = expand_keybinding("space")
    assert result == [(frozenset(), "space")]


def test_expand_keybinding_single_modifier() -> None:
    result = expand_keybinding("ctrl+space")
    assert result == [(frozenset({"ctrl"}), "space")]


def test_expand_keybinding_multiple_modifiers() -> None:
    result = expand_keybinding("ctrl+shift+space")
    assert result == [(frozenset({"ctrl", "shift"}), "space")]


def test_expand_keybinding_modifier_order_independent() -> None:
    result_a = expand_keybinding("ctrl+shift+space")
    result_b = expand_keybinding("shift+ctrl+space")
    assert result_a == result_b


def test_expand_keybinding_alternatives() -> None:
    result = expand_keybinding("space or return")
    assert (frozenset(), "space") in result
    assert (frozenset(), "Return") in result
    assert len(result) == 2


def test_expand_keybinding_alternatives_with_modifiers() -> None:
    result = expand_keybinding("ctrl+space or shift+return")
    assert (frozenset({"ctrl"}), "space") in result
    assert (frozenset({"shift"}), "Return") in result


def test_expand_keybinding_choice_group() -> None:
    result = expand_keybinding("{a,b,c}")
    assert result == [
        (frozenset(), "a"),
        (frozenset(), "b"),
        (frozenset(), "c"),
    ]


def test_expand_keybinding_modifier_and_choice() -> None:
    result = expand_keybinding("ctrl+{x,y,z}")
    assert result == [
        (frozenset({"ctrl"}), "x"),
        (frozenset({"ctrl"}), "y"),
        (frozenset({"ctrl"}), "z"),
    ]


def test_expand_keybinding_empty_key() -> None:
    result = expand_keybinding("{a,b}")
    assert result == [(frozenset(), "a"), (frozenset(), "b")]


def test_expand_keybinding_unknown_modifier() -> None:
    with pytest.raises(ValueError):
        expand_keybinding("[foo]+space")


def test_expand_keybinding_literal_space() -> None:
    assert expand_keybinding(" ") == [(frozenset(), "space")]
    assert expand_keybinding("ctrl+ ") == [(frozenset({"ctrl"}), "space")]
    assert expand_keybinding(" " + " or a") == [
        (frozenset(), "space"),
        (frozenset(), "a"),
    ]


@pytest.mark.parametrize(
    ("keybinding", "expected"),
    [
        ("return", "Return"),
        ("enter", "Return"),
        ("esc", "Escape"),
        ("spacebar", "space"),
        ("up", "Up"),
        ("left", "Left"),
        ("pageup", "PageUp"),
        ("pgdn", "PageDown"),
        ("f5", "F5"),
        ("A", "a"),
    ],
)
def test_expand_keybinding_canonical_aliases(
    keybinding: str, expected: str
) -> None:
    assert expand_keybinding(keybinding) == [(frozenset(), expected)]


def test_expand_keybinding_case_insensitive_modifiers() -> None:
    assert expand_keybinding("Ctrl+Shift+Space") == [
        (frozenset({"ctrl", "shift"}), "space")
    ]


def test_expand_keybinding_bracket_modifier() -> None:
    assert expand_keybinding("[Ctrl]+x") == [
        (frozenset(), "x"),
        (frozenset({"ctrl"}), "x"),
    ]


@pytest.mark.parametrize(
    "keybinding",
    [
        "",
        "   ",
        "ctrl",
        "[ctrl]",
        "ctrl+shift",
        " or a",
        "a or ",
        "a++b",
        "{a,}",
        "{}",
        "x+{a,b}",
        "ctrl+",
    ],
)
def test_expand_keybinding_invalid(keybinding: str) -> None:
    with pytest.raises(ValueError):
        expand_keybinding(keybinding)


def test_expand_keybinding_deduplicates_alternatives() -> None:
    assert expand_keybinding("space or space") == [(frozenset(), "space")]
    assert len(expand_keybinding("ctrl+space or space+ctrl")) == 1


def test_expand_keybinding_choice_limit() -> None:
    keybinding = "{" + ",".join(f"k{i}" for i in range(70)) + "}"
    with pytest.raises(ValueError):
        expand_keybinding(keybinding)


def test_expand_keybinding_combination_limit() -> None:
    with pytest.raises(ValueError):
        expand_keybinding("[ctrl]+[shift]+[alt]+[meta]+{a,b,c,d,e}")


def test_keybinding_to_events_simple() -> None:
    events = keybinding_to_events("space", "KeyPress")
    assert "<KeyPress-space>" in events


def test_keybinding_to_events_with_modifiers() -> None:
    events = keybinding_to_events("ctrl+shift+space", "KeyPress")
    assert events == ["<Control-Shift-KeyPress-space>"]


def test_keybinding_to_events_key_release() -> None:
    events = keybinding_to_events("space", "KeyRelease")
    assert "<KeyRelease-space>" in events


def test_keybinding_to_events_multiple_alternatives() -> None:
    events = keybinding_to_events("space or return", "KeyPress")
    assert "<KeyPress-space>" in events
    assert "<KeyPress-Return>" in events
    assert len(events) == 2
