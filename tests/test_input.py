import pytest

from libascii.input import ActionMap


def test_initial_state() -> None:
    am = ActionMap()
    am.bind_action("jump", "space")
    assert am.is_pressed("jump") is False
    assert am.was_pressed("jump") is False
    assert am.is_held("jump") is False


def test_key_down_sets_pressed() -> None:
    am = ActionMap()
    am.bind_action("jump", "space")
    am.key_down("jump")
    assert am.is_pressed("jump") is True


def test_key_up_clears_pressed() -> None:
    am = ActionMap()
    am.bind_action("jump", "space")
    am.key_down("jump")
    am.key_up("jump")
    assert am.is_pressed("jump") is False


def test_was_pressed_one_frame() -> None:
    am = ActionMap()
    am.bind_action("jump", "space")
    am.key_down("jump")
    am.tick()
    assert am.was_pressed("jump") is True
    am.tick()
    assert am.was_pressed("jump") is False


def test_is_held_persists() -> None:
    am = ActionMap()
    am.bind_action("jump", "space")
    am.key_down("jump")
    am.tick()
    assert am.is_held("jump") is False
    am.tick()
    assert am.is_held("jump") is True


def test_unknown_action() -> None:
    am = ActionMap()
    assert am.is_pressed("nonexistent") is False
    assert am.was_pressed("nonexistent") is False
    assert am.is_held("nonexistent") is False


def test_multiple_actions_independent() -> None:
    am = ActionMap()
    am.bind_action("jump", "space")
    am.bind_action("shoot", "ctrl+space")
    am.key_down("jump")
    assert am.is_pressed("jump") is True
    assert am.is_pressed("shoot") is False
    am.key_down("shoot")
    assert am.is_pressed("jump") is True
    assert am.is_pressed("shoot") is True
    am.key_up("jump")
    assert am.is_pressed("jump") is False
    assert am.is_pressed("shoot") is True


def test_release_clears_was_pressed() -> None:
    am = ActionMap()
    am.bind_action("jump", "space")
    am.key_down("jump")
    am.tick()
    assert am.was_pressed("jump") is True
    am.key_up("jump")
    am.tick()
    assert am.was_pressed("jump") is False
    assert am.is_pressed("jump") is False


def test_state_keyed_only_by_action() -> None:
    am = ActionMap()
    am.bind_action("jump", "space")
    am.key_down("jump", "anykey")
    assert am.is_pressed("jump") is True
    am.key_down("jump", "other")
    assert am.is_pressed("jump") is True
    am.key_up("jump", "different")
    assert am.is_pressed("jump") is False
    am.tick()
    assert am.was_pressed("jump") is True
    am.tick()
    assert am.was_pressed("jump") is False


def test_bind_validates_keybinding_before_mutating() -> None:
    am = ActionMap()
    with pytest.raises(ValueError):
        am.bind_action("bad", "ctrl")
    assert am.get_keybinding("bad") is None
    assert am.bound_actions() == []
    with pytest.raises(ValueError):
        am.bind_action("bad", "x+{a,b}")
    with pytest.raises(ValueError):
        am.bind_action("bad", "")
    assert am.get_keybinding("bad") is None
    assert am.bound_actions() == []


def test_bind_unbind_clear_state() -> None:
    am = ActionMap()
    am.bind_action("jump", "space")
    am.key_down("jump")
    am.tick()
    am.unbind_action("jump")
    am.bind_action("jump", "space")
    assert am.is_pressed("jump") is False
    assert am.was_pressed("jump") is False
    assert am.is_held("jump") is False


def test_tap_before_tick_is_captured() -> None:
    am = ActionMap()
    am.bind_action("jump", "space")
    am.key_down("jump")
    am.key_up("jump")
    assert am.is_pressed("jump") is False
    am.tick()
    assert am.was_pressed("jump") is True
    am.tick()
    assert am.was_pressed("jump") is False


def test_was_pressed_idempotent_per_frame() -> None:
    am = ActionMap()
    am.bind_action("jump", "space")
    am.key_down("jump")
    am.tick()
    consumer_a = am.was_pressed("jump")
    consumer_b = am.was_pressed("jump")
    assert consumer_a is True
    assert consumer_b is True
    assert am.was_pressed("jump") is True
    am.tick()
    assert am.was_pressed("jump") is False


def test_fast_release_before_poll() -> None:
    am = ActionMap()
    am.bind_action("jump", "space")
    am.key_down("jump")
    am.key_up("jump")
    am.tick()
    assert am.was_pressed("jump") is True
    am.tick()
    assert am.was_pressed("jump") is False
    am.key_down("jump")
    am.key_up("jump")
    am.key_down("jump")
    assert am.is_pressed("jump") is True
    am.tick()
    assert am.was_pressed("jump") is True
    am.tick()
    assert am.was_pressed("jump") is False


def test_release_all_preserves_bindings() -> None:
    am = ActionMap()
    am.bind_action("jump", "space")
    am.key_down("jump")
    am.tick()
    am.release_all()
    assert am.is_pressed("jump") is False
    assert am.is_held("jump") is False
    assert am.was_pressed("jump") is False
    assert am.get_keybinding("jump") == "space"
    am.key_down("jump")
    am.tick()
    assert am.is_pressed("jump") is True
    assert am.was_pressed("jump") is True


def test_closed_bind_rejects_and_reopen_resets() -> None:
    am = ActionMap()
    am.bind_action("jump", "space")
    am.key_down("jump")
    am.tick()
    am.close()
    with pytest.raises(RuntimeError):
        am.bind_action("jump", "space")
    assert am.get_keybinding("jump") is None
    am.reopen()
    assert am.get_keybinding("jump") is None
    assert am.is_pressed("jump") is False
    assert am.was_pressed("jump") is False
    am.bind_action("jump", "space")
    assert am.is_pressed("jump") is False
    assert am.was_pressed("jump") is False
    am.key_down("jump")
    am.tick()
    assert am.was_pressed("jump") is True


def test_key_up_unknown_action_creates_no_state() -> None:
    am = ActionMap()
    am.key_up("nope")
    assert am.is_pressed("nope") is False
    am.bind_action("nope", "space")
    assert am.is_pressed("nope") is False
    am.tick()
    assert am.was_pressed("nope") is False


def test_key_down_while_closed_ignored() -> None:
    am = ActionMap()
    am.bind_action("jump", "space")
    am.close()
    am.key_down("jump")
    am.reopen()
    assert am.get_keybinding("jump") is None
    am.bind_action("jump", "space")
    assert am.is_pressed("jump") is False
    am.tick()
    assert am.was_pressed("jump") is False
