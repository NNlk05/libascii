from __future__ import annotations

import threading

from ._utils.keymapping import expand_keybinding


class ActionMap:
    __slots__ = (
        "_bindings",
        "_pressed",
        "_frame",
        "_pressed_frame",
        "_pending_press",
        "_frame_presses",
        "_closed",
        "_lock",
    )

    def __init__(self) -> None:
        self._bindings: dict[str, str] = {}
        self._pressed: dict[str, bool] = {}
        self._frame = 0
        self._pressed_frame: dict[str, int] = {}
        self._pending_press: set[str] = set()
        self._frame_presses: set[str] = set()
        self._closed = False
        self._lock = threading.Lock()

    def _clear_state(self, name: str) -> None:
        self._pressed.pop(name, None)
        self._pressed_frame.pop(name, None)
        self._pending_press.discard(name)
        self._frame_presses.discard(name)

    def bind_action(self, name: str, keybinding: str) -> None:
        if not isinstance(name, str) or name == "":
            msg = "action name must be a non-empty string"
            raise ValueError(msg)
        expand_keybinding(keybinding)
        with self._lock:
            if self._closed:
                msg = "ActionMap is closed"
                raise RuntimeError(msg)
            self._bindings[name] = keybinding
            self._clear_state(name)

    def unbind_action(self, name: str) -> None:
        with self._lock:
            self._bindings.pop(name, None)
            self._clear_state(name)

    def get_keybinding(self, name: str) -> str | None:
        with self._lock:
            return self._bindings.get(name)

    def bound_actions(self) -> list[str]:
        with self._lock:
            return list(self._bindings)

    def key_down(self, name: str, key: str | None = None) -> None:
        with self._lock:
            if self._closed:
                return
            if name not in self._bindings:
                return
            if not self._pressed.get(name, False):
                self._pressed[name] = True
                self._pressed_frame[name] = self._frame
                self._pending_press.add(name)

    def key_up(self, name: str, key: str | None = None) -> None:
        with self._lock:
            if self._closed:
                return
            if name not in self._bindings:
                return
            self._pressed[name] = False

    def tick(self) -> None:
        with self._lock:
            if self._closed:
                return
            self._frame += 1
            self._frame_presses = self._pending_press
            self._pending_press = set()

    def release_all(self) -> None:
        with self._lock:
            self._pressed.clear()
            self._pressed_frame.clear()
            self._pending_press.clear()
            self._frame_presses.clear()

    def close(self) -> None:
        with self._lock:
            self._closed = True
            self._bindings.clear()
            self._pressed.clear()
            self._pressed_frame.clear()
            self._pending_press.clear()
            self._frame_presses.clear()
            self._frame = 0

    def reopen(self) -> None:
        with self._lock:
            self._closed = False
            self._bindings.clear()
            self._pressed.clear()
            self._pressed_frame.clear()
            self._pending_press.clear()
            self._frame_presses.clear()
            self._frame = 0

    def is_pressed(self, name: str, key: str | None = None) -> bool:
        with self._lock:
            return self._pressed.get(name, False)

    def was_pressed(self, name: str, key: str | None = None) -> bool:
        with self._lock:
            return name in self._frame_presses

    def is_held(self, name: str, key: str | None = None) -> bool:
        with self._lock:
            return (
                self._pressed.get(name, False)
                and self._pressed_frame.get(name, -1) < self._frame - 1
            )
