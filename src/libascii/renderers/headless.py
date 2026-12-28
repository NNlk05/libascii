from __future__ import annotations

from typing import override

from ..camera import Camera
from ..color import Color
from ..grid import Grid
from .._renderers.base import Renderer


def _validate_positive_int(name: str, value: int) -> None:
    if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
        msg = f"{name} must be a positive integer"
        raise ValueError(msg)


class HeadlessRenderer(Renderer):
    def __init__(
        self,
        width: int,
        height: int,
        title: str,
        default_bg: Color,
        default_fg: Color,
        fps: int,
        font_size: int = 10,
    ) -> None:
        super().__init__()
        _validate_positive_int("width", width)
        _validate_positive_int("height", height)
        _validate_positive_int("fps", fps)
        _validate_positive_int("font_size", font_size)
        self.width = width
        self.height = height
        self.title = title
        self.default_bg = default_bg
        self.default_fg = default_fg
        self._fps = fps
        self.font_size = font_size

        self.last_grid: Grid | None = None
        self.last_region: tuple[int, int, int, int] | None = None
        self.last_camera: tuple[tuple[int, int], int, int] | None = None
        self.last_overlay: str | None = None
        self._running = False

    @override
    def start(self) -> None:
        self._running = True

    @override
    def stop(self) -> None:
        self._running = False
        self.last_grid = None
        self.last_region = None
        self.last_camera = None
        self.last_overlay = None

    @override
    def render(
        self,
        grid: Grid,
        camera: Camera | None = None,
        region: tuple[int, int, int, int] | None = None,
    ) -> None:
        self.last_grid = grid
        self.last_region = region
        if camera is None:
            self.last_camera = None
        else:
            self.last_camera = (
                camera.offset,
                camera.viewport_width,
                camera.viewport_height,
            )

    @override
    def render_overlay(self, text: str) -> None:
        self.last_overlay = text

    @override
    def set_title(self, title: str) -> None:
        self.title = title

    @override
    def set_size(self, width: int, height: int) -> None:
        _validate_positive_int("width", width)
        _validate_positive_int("height", height)
        self.width = width
        self.height = height

    @override
    def set_fps(self, fps: int) -> None:
        _validate_positive_int("fps", fps)
        self._fps = fps

    @override
    def update(self) -> None:
        if not self._running:
            return
        for callback in list(self._frame_bindings):
            callback()

    def tick(self) -> None:
        self.update()
