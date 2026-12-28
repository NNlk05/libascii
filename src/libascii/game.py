from __future__ import annotations

import threading
import time
from collections.abc import Callable
from types import TracebackType

from ._utils.keymapping import expand_keybinding
from .camera import Camera
from .color import Color
from .grid import Grid
from .input import ActionMap
from .renderers import Renderer
from .scene import Scene, SceneManager
from .shapes.shape import Shape


class Game:
    __slots__ = (
        "_width",
        "_height",
        "_title",
        "default_bg",
        "default_fg",
        "filler",
        "_fps",
        "_font_size",
        "grid",
        "_show_debug",
        "_debug_shown",
        "_last_mouse_coords",
        "_running",
        "started",
        "renderer",
        "action_map",
        "_camera",
        "_last_camera_state",
        "_measured_fps",
        "_refresh_lock",
        "_action_bindings",
        "scene_manager",
    )

    def __init__(
        self,
        width: int = 80,
        height: int = 24,
        title: str = "libascii game",
        fg: Color | None = None,
        bg: Color | None = None,
        filler: str = " ",
        fps: int = 60,
        font_size: int = 10,
        renderer: Renderer | None = None,
        camera: Camera | None = None,
    ) -> None:
        if not isinstance(fps, int) or isinstance(fps, bool) or fps <= 0:
            msg = "fps must be positive"
            raise ValueError(msg)
        if (
            not isinstance(font_size, int)
            or isinstance(font_size, bool)
            or font_size <= 0
        ):
            msg = "font_size must be positive"
            raise ValueError(msg)
        if not isinstance(title, str):
            msg = "title must be a string"
            raise TypeError(msg)
        if camera is not None and not isinstance(camera, Camera):
            msg = "camera must be Camera or None"
            raise TypeError(msg)
        self._width = width
        self._height = height
        self._title = title
        self.default_bg = bg if bg is not None else Color("black")
        self.default_fg = fg if fg is not None else Color("white")
        self.filler = filler
        self._fps = fps
        self._font_size = font_size
        self.grid = Grid(width, height, filler)
        self._show_debug = False
        self._debug_shown = False
        self._last_mouse_coords: tuple[int, int] | None = None
        self._running = False
        self.started = False
        self._refresh_lock = threading.Lock()
        if renderer is not None:
            self.renderer = renderer
        else:
            from .renderers.tk import TkRenderer

            self.renderer = TkRenderer(
                width,
                height,
                title,
                self.default_bg,
                self.default_fg,
                fps,
                font_size,
            )
        self.action_map = ActionMap()
        self.scene_manager = SceneManager()
        self._action_bindings: dict[
            str, list[tuple[str, Callable[[str], None], str]]
        ] = {}
        self._camera = camera
        self._last_camera_state = self._camera_state()
        self._measured_fps: float | None = None

    def _camera_state(self) -> tuple[object, ...] | None:
        camera = self._camera
        if camera is None:
            return None
        return (
            camera.offset,
            camera.viewport_width,
            camera.viewport_height,
            camera.world_width,
            camera.world_height,
        )

    @property
    def width(self) -> int:
        return self._width

    @width.setter
    def width(self, value: int) -> None:
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            msg = "width must be a positive integer"
            raise ValueError(msg)
        if value == self._width:
            return
        self._resize(value, self._height)

    @property
    def height(self) -> int:
        return self._height

    @height.setter
    def height(self, value: int) -> None:
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            msg = "height must be a positive integer"
            raise ValueError(msg)
        if value == self._height:
            return
        self._resize(self._width, value)

    def _resize(self, new_width: int, new_height: int) -> None:
        old_grid = self.grid
        new_grid = Grid(new_width, new_height, self.filler)
        max_y = min(old_grid.height, new_height)
        max_x = min(old_grid.width, new_width)
        for y in range(max_y):
            for x in range(max_x):
                char, color = old_grid.get(x, y)
                if char != self.filler or color is not None:
                    new_grid.set(x, y, char, color)
        self._width = new_width
        self._height = new_height
        self.grid = new_grid
        new_grid.mark_all_dirty()
        self._last_camera_state = self._camera_state()
        self.renderer.set_size(new_width, new_height)

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value: str) -> None:
        if not isinstance(value, str):
            msg = "title must be a string"
            raise TypeError(msg)
        self._title = value
        if hasattr(self, "renderer"):
            self.renderer.set_title(value)

    @property
    def fps(self) -> int:
        return self._fps

    @fps.setter
    def fps(self, value: int) -> None:
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            msg = "fps must be positive"
            raise ValueError(msg)
        self._fps = value
        self.renderer.set_fps(value)

    @property
    def font_size(self) -> int:
        return self._font_size

    @font_size.setter
    def font_size(self, value: int) -> None:
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            msg = "font_size must be positive"
            raise ValueError(msg)
        self._font_size = value
        if hasattr(self, "renderer") and hasattr(self.renderer, "font_size"):
            setattr(self.renderer, "font_size", value)

    @property
    def camera(self) -> Camera | None:
        return self._camera

    @camera.setter
    def camera(self, value: Camera | None) -> None:
        if value is not None and not isinstance(value, Camera):
            msg = "camera must be Camera or None"
            raise TypeError(msg)
        self._camera = value
        if hasattr(self, "grid"):
            self.grid.mark_all_dirty()
        self._last_camera_state = self._camera_state()

    @property
    def show_debug(self) -> bool:
        return self._show_debug

    @show_debug.setter
    def show_debug(self, value: bool) -> None:
        new_value = bool(value)
        if new_value == self._show_debug:
            return
        self._show_debug = new_value
        if hasattr(self, "grid"):
            self.grid.mark_all_dirty()

    def on_key_down(
        self,
        keybinding: str,
        callback: Callable[[str], None],
    ) -> None:
        self.renderer.on_key_down(keybinding, callback)

    def on_key_up(
        self,
        keybinding: str,
        callback: Callable[[str], None],
    ) -> None:
        self.renderer.on_key_up(keybinding, callback)

    def on_mouse_down(
        self,
        callback: Callable[[tuple[int, int]], None],
    ) -> None:
        self.renderer.on_mouse_down(callback)

    def on_mouse_up(
        self,
        callback: Callable[[tuple[int, int]], None],
    ) -> None:
        self.renderer.on_mouse_up(callback)

    def off_key_down(
        self,
        keybinding: str,
        callback: Callable[[str], None],
    ) -> None:
        self.renderer.off_key_down(keybinding, callback)

    def off_key_up(
        self,
        keybinding: str,
        callback: Callable[[str], None],
    ) -> None:
        self.renderer.off_key_up(keybinding, callback)

    def off_mouse_down(
        self,
        callback: Callable[[tuple[int, int]], None],
    ) -> None:
        self.renderer.off_mouse_down(callback)

    def off_mouse_up(
        self,
        callback: Callable[[tuple[int, int]], None],
    ) -> None:
        self.renderer.off_mouse_up(callback)

    def off_frame(self, callback: Callable[[], None]) -> None:
        self.renderer.off_frame(callback)

    def _capture_mouse_coords(self, coord: tuple[int, int]) -> None:
        self._last_mouse_coords = coord

    def _debug_message(self) -> str:
        mouse = self._last_mouse_coords
        if mouse is None:
            mouse_str = "None"
        else:
            mouse_str = f"({mouse[0]}, {mouse[1]})"
        if self._measured_fps is None:
            fps_str = f"FPS={self._fps}"
        else:
            fps_str = f"FPS={self._measured_fps:.1f}"
        return (
            f"{fps_str} Grid="
            f"{self.grid.width}x{self.grid.height} Mouse={mouse_str}"
        )

    def on_frame(self, callback: Callable[[], None]) -> None:
        self.renderer.on_frame(callback)

    def bind_action(self, name: str, keybinding: str) -> None:
        expand_keybinding(keybinding)
        self.action_map.bind_action(name, keybinding)
        self._remove_action_bindings(name)

        def down(_key: str) -> None:
            self.action_map.key_down(name)

        def up(_key: str) -> None:
            self.action_map.key_up(name)

        self.renderer.on_key_down(keybinding, down)
        self.renderer.on_key_up(keybinding, up)
        self._action_bindings[name] = [
            (keybinding, down, "down"),
            (keybinding, up, "up"),
        ]

    def _remove_action_bindings(self, name: str) -> None:
        for keybinding, callback, kind in self._action_bindings.pop(name, []):
            if kind == "down":
                self.renderer.off_key_down(keybinding, callback)
            else:
                self.renderer.off_key_up(keybinding, callback)

    def unbind_action(self, name: str) -> None:
        self._remove_action_bindings(name)
        self.action_map.unbind_action(name)

    def is_pressed(self, name: str) -> bool:
        return self.action_map.is_pressed(name)

    def was_pressed(self, name: str) -> bool:
        return self.action_map.was_pressed(name)

    def is_held(self, name: str) -> bool:
        return self.action_map.is_held(name)

    def release_all(self) -> None:
        self.action_map.release_all()

    def draw(self, shape: Shape, x: int = 0, y: int = 0) -> None:
        shape.draw(self.grid, x, y)

    def set(
        self,
        x: int,
        y: int,
        char: str,
        color: Color | None = None,
    ) -> None:
        self.grid.set(x, y, char, color)

    def get(self, x: int, y: int) -> tuple[str, Color | None]:
        return self.grid.get(x, y)

    def clear(self) -> None:
        self.grid.clear()

    def text(
        self,
        x: int,
        y: int,
        string: str,
        color: Color | None = None,
    ) -> None:
        self.grid.set_text(x, y, string, color)

    def refresh(self) -> None:
        with self._refresh_lock:
            grid = self.grid
            camera_state = self._camera_state()
            if camera_state != self._last_camera_state:
                self._last_camera_state = camera_state
                grid.mark_all_dirty()
            if not self._show_debug and self._debug_shown:
                self.renderer.render_overlay("")
                self._debug_shown = False
            if grid.dirty:
                regions = grid.dirty_regions()
                if not regions:
                    grid.mark_clean()
                else:
                    for region in regions:
                        self.renderer.render(
                            grid, camera=self._camera, region=region
                        )
                    grid.mark_clean()
            if self._show_debug:
                self.renderer.render_overlay(self._debug_message())
                self._debug_shown = True

    def set_camera(self, camera: Camera | None) -> None:
        self.camera = camera
        self.grid.mark_all_dirty()

    def _loop_active(self) -> bool:
        return self._running and self.renderer.is_running

    def run(self, callback: Callable[[], None] | None = None) -> None:
        self.start()
        last_tick = time.monotonic()
        try:
            while self._loop_active():
                frame_start = time.monotonic()
                self.renderer.update()
                if not self._loop_active():
                    break
                if callback is not None:
                    callback()
                if not self._loop_active():
                    break
                now = time.monotonic()
                dt = max(0.0, now - last_tick)
                last_tick = now
                if dt > 0:
                    self._measured_fps = 1.0 / dt
                self.scene_manager.update(dt)
                self.scene_manager.draw(self.grid)
                self.refresh()
                elapsed = time.monotonic() - frame_start
                remaining = 1.0 / self._fps - elapsed
                if remaining > 0:
                    time.sleep(remaining)
            if self._loop_active():
                self.refresh()
        finally:
            self.stop()

    def push_scene(self, scene: Scene) -> None:
        self.scene_manager.push(scene)

    def pop_scene(self) -> Scene:
        return self.scene_manager.pop()

    def replace_scene(self, scene: Scene) -> None:
        self.scene_manager.replace(scene)

    def clear_scenes(self) -> None:
        self.scene_manager.clear()

    def start(self) -> None:
        if self.started:
            return
        self.renderer.start()
        self.renderer.on_mouse_down(self._capture_mouse_coords)
        self.renderer.on_mouse_up(self._capture_mouse_coords)
        self.renderer.on_frame(self.action_map.tick, first=True)
        self._running = True
        self.started = True

    def stop(self) -> None:
        if not self.started and not self._running:
            return
        self._running = False
        self.started = False
        self.renderer.off_mouse_down(self._capture_mouse_coords)
        self.renderer.off_mouse_up(self._capture_mouse_coords)
        self.renderer.off_frame(self.action_map.tick)
        self.renderer.stop()

    def __enter__(self) -> Game:
        self.start()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        self.stop()
