from __future__ import annotations

from abc import ABC, abstractmethod

from .grid import Grid


class Scene(ABC):
    @abstractmethod
    def enter(self) -> None:
        pass

    @abstractmethod
    def exit(self) -> None:
        pass

    @abstractmethod
    def update(self, dt: float) -> None:
        pass

    @abstractmethod
    def draw(self, grid: Grid) -> None:
        pass


class SceneManager:
    def __init__(self) -> None:
        self._stack: list[Scene] = []

    @property
    def current(self) -> Scene | None:
        if not self._stack:
            return None
        return self._stack[-1]

    def push(self, scene: Scene) -> None:
        if scene in self._stack:
            msg = "scene is already on the stack"
            raise ValueError(msg)
        if not self._stack:
            scene.enter()
            self._stack.append(scene)
            return
        old = self._stack[-1]
        old.exit()
        try:
            scene.enter()
        except BaseException as exc:
            try:
                old.enter()
            except BaseException as rollback_exc:
                msg = "scene enter failed and rollback failed"
                raise RuntimeError(msg) from rollback_exc
            raise exc
        self._stack.append(scene)

    def pop(self) -> Scene:
        if not self._stack:
            msg = "scene stack is empty"
            raise IndexError(msg)
        scene = self._stack[-1]
        scene.exit()
        self._stack.pop()
        if self._stack:
            new_top = self._stack[-1]
            try:
                new_top.enter()
            except BaseException as exc:
                self._stack.append(scene)
                try:
                    scene.enter()
                except BaseException as rollback_exc:
                    msg = "scene re-entry failed and rollback failed"
                    raise RuntimeError(msg) from rollback_exc
                raise exc
        return scene

    def replace(self, scene: Scene) -> None:
        if not self._stack:
            msg = "scene stack is empty"
            raise IndexError(msg)
        if scene in self._stack:
            msg = "scene is already on the stack"
            raise ValueError(msg)
        old = self._stack[-1]
        old.exit()
        try:
            scene.enter()
        except BaseException as exc:
            try:
                old.enter()
            except BaseException as rollback_exc:
                msg = "scene enter failed and rollback failed"
                raise RuntimeError(msg) from rollback_exc
            raise exc
        self._stack[-1] = scene

    def clear(self) -> None:
        if not self._stack:
            return
        self._stack[-1].exit()
        self._stack.clear()

    def update(self, dt: float) -> None:
        if self._stack:
            self._stack[-1].update(dt)

    def draw(self, grid: Grid) -> None:
        if self._stack:
            self._stack[-1].draw(grid)
