from typing import override

import pytest

from libascii import Scene, SceneManager
from libascii.grid import Grid


class MockScene(Scene):
    def __init__(self, name: str) -> None:
        self.name = name
        self.entered = False
        self.exited = False
        self.updated_dt: float | None = None
        self.drew_grid = False

    @override
    def enter(self) -> None:
        self.entered = True

    @override
    def exit(self) -> None:
        self.exited = True

    @override
    def update(self, dt: float) -> None:
        self.updated_dt = dt

    @override
    def draw(self, grid: Grid) -> None:
        self.drew_grid = True


class CountingScene(MockScene):
    def __init__(self, name: str) -> None:
        super().__init__(name)
        self.enter_count = 0
        self.exit_count = 0

    @override
    def enter(self) -> None:
        self.enter_count += 1
        super().enter()

    @override
    def exit(self) -> None:
        self.exit_count += 1
        super().exit()


class FailingEnterScene(MockScene):
    def __init__(self, name: str, fail_on: int = 1) -> None:
        super().__init__(name)
        self.enter_attempts = 0
        self.fail_on = fail_on

    @override
    def enter(self) -> None:
        self.enter_attempts += 1
        if self.enter_attempts == self.fail_on:
            raise RuntimeError("enter failed")
        super().enter()


def test_current_none_on_empty() -> None:
    sm = SceneManager()
    assert sm.current is None


def test_push_enters_new_scene() -> None:
    sm = SceneManager()
    s1 = MockScene("s1")
    sm.push(s1)
    assert sm.current is s1
    assert s1.entered is True
    assert s1.exited is False


def test_push_pauses_previous_calls_exit() -> None:
    sm = SceneManager()
    s1 = MockScene("s1")
    s2 = MockScene("s2")
    sm.push(s1)
    sm.push(s2)
    assert sm.current is s2
    assert s1.exited is True
    assert s2.entered is True
    assert s2.exited is False


def test_pop_exits_top_and_enters_new_top() -> None:
    sm = SceneManager()
    s1 = MockScene("s1")
    s2 = MockScene("s2")
    sm.push(s1)
    sm.push(s2)
    popped = sm.pop()
    assert popped is s2
    assert s2.exited is True
    assert sm.current is s1
    assert s1.entered is True
    assert s1.exited is True


def test_pop_last_scene_clears_stack() -> None:
    sm = SceneManager()
    s1 = MockScene("s1")
    sm.push(s1)
    sm.pop()
    assert sm.current is None
    assert s1.exited is True


def test_pop_on_empty_raises_index_error() -> None:
    sm = SceneManager()
    try:
        sm.pop()
    except IndexError:
        pass
    else:
        raise AssertionError("expected IndexError on pop of empty stack")


def test_replace_exits_old_and_enters_new_once() -> None:
    sm = SceneManager()
    s1 = MockScene("s1")
    s2 = MockScene("s2")
    sm.push(s1)
    sm.replace(s2)
    assert sm.current is s2
    assert s1.exited is True
    assert s2.entered is True
    assert s2.exited is False


def test_replace_on_empty_raises() -> None:
    sm = SceneManager()
    s1 = MockScene("s1")
    with pytest.raises(IndexError):
        sm.replace(s1)


def test_update_only_top() -> None:
    sm = SceneManager()
    s1 = MockScene("s1")
    s2 = MockScene("s2")
    sm.push(s1)
    sm.push(s2)
    sm.update(0.5)
    assert s1.updated_dt is None
    assert s2.updated_dt == 0.5


def test_update_empty_stack_noop() -> None:
    sm = SceneManager()
    sm.update(0.5)


def test_draw_only_top() -> None:
    sm = SceneManager()
    s1 = MockScene("s1")
    s2 = MockScene("s2")
    sm.push(s1)
    sm.push(s2)
    grid = Grid(5, 5)
    sm.draw(grid)
    assert s1.drew_grid is False
    assert s2.drew_grid is True


def test_draw_empty_stack_noop() -> None:
    sm = SceneManager()
    grid = Grid(5, 5)
    sm.draw(grid)


def test_clear_exits_only_entered_top_once() -> None:
    sm = SceneManager()
    s1 = CountingScene("s1")
    s2 = CountingScene("s2")
    sm.push(s1)
    sm.push(s2)
    sm.clear()
    assert s1.enter_count == 1
    assert s1.exit_count == 1
    assert s2.enter_count == 1
    assert s2.exit_count == 1
    assert sm.current is None


def test_clear_empty_stack_noop() -> None:
    sm = SceneManager()
    sm.clear()
    assert sm.current is None


def test_push_rejects_scene_already_on_stack() -> None:
    sm = SceneManager()
    s1 = CountingScene("s1")
    sm.push(s1)
    with pytest.raises(ValueError):
        sm.push(s1)
    assert sm.current is s1
    assert s1.enter_count == 1
    assert s1.exited is False


def test_replace_rejects_scene_already_on_stack() -> None:
    sm = SceneManager()
    s1 = CountingScene("s1")
    sm.push(s1)
    with pytest.raises(ValueError):
        sm.replace(s1)
    assert sm.current is s1
    assert s1.exit_count == 0


def test_push_failed_enter_rolls_back_old_top() -> None:
    sm = SceneManager()
    s1 = CountingScene("s1")
    fail = FailingEnterScene("fail")
    sm.push(s1)
    with pytest.raises(RuntimeError, match="enter failed"):
        sm.push(fail)
    assert sm.current is s1
    assert s1.enter_count == 2
    assert s1.exit_count == 1
    assert fail not in sm._stack


def test_replace_failed_enter_rolls_back_old() -> None:
    sm = SceneManager()
    s1 = CountingScene("s1")
    fail = FailingEnterScene("fail")
    sm.push(s1)
    with pytest.raises(RuntimeError, match="enter failed"):
        sm.replace(fail)
    assert sm.current is s1
    assert s1.enter_count == 2
    assert s1.exit_count == 1
    assert fail.enter_attempts == 1


def test_pop_failed_reentry_restores_stack() -> None:
    sm = SceneManager()
    s1 = FailingEnterScene("s1", fail_on=2)
    s2 = MockScene("s2")
    sm.push(s1)
    sm.push(s2)
    with pytest.raises(RuntimeError, match="enter failed"):
        sm.pop()
    assert sm.current is s2
    assert s1.enter_attempts == 2
    assert s1.exited is True
    assert s2.exited is True
    assert s2.entered is True
