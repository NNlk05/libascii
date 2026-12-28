from __future__ import annotations

import importlib
import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .camera import Camera as Camera
    from .chars import CharLib as CharLib
    from .chars import get_char as get_char
    from .color import Color as Color
    from .collision import grid_cell_overlap as grid_cell_overlap
    from .collision import point_in_rect as point_in_rect
    from .collision import rect_overlap as rect_overlap
    from .game import Game as Game
    from .grid import Grid as Grid
    from .input import ActionMap as ActionMap
    from .particle import Particle as Particle
    from .particle import ParticleSystem as ParticleSystem
    from .renderers import Renderer as Renderer
    from .renderers.headless import HeadlessRenderer as HeadlessRenderer
    from .renderers.terminal import TerminalRenderer as TerminalRenderer
    from .renderers.tk import TkRenderer as TkRenderer
    from .scene import Scene as Scene
    from .scene import SceneManager as SceneManager
    from .shapes.ellipse import Ellipse as Ellipse
    from .shapes.line import Line as Line
    from .shapes.rectangle import Rectangle as Rectangle
    from .shapes.shape import Shape as Shape
    from .shapes.triangle import Triangle as Triangle
    from .sound import Sound as Sound
    from .sprite import Sprite as Sprite
    from .text import align as align
    from .text import draw_text as draw_text
    from .text import wrap as wrap
    from .tilemap import Tilemap as Tilemap

_IMPORT_MAP_ENTRIES = [
    ("Renderer", ".renderers", "Renderer"),
    ("HeadlessRenderer", ".renderers.headless", "HeadlessRenderer"),
    ("TkRenderer", ".renderers.tk", "TkRenderer"),
    ("TerminalRenderer", ".renderers.terminal", "TerminalRenderer"),
    ("Camera", ".camera", "Camera"),
    ("Color", ".color", "Color"),
    ("Grid", ".grid", "Grid"),
    ("CharLib", ".chars", "CharLib"),
    ("get_char", ".chars", "get_char"),
    ("Game", ".game", "Game"),
    ("Shape", ".shapes.shape", "Shape"),
    ("Rectangle", ".shapes.rectangle", "Rectangle"),
    ("Ellipse", ".shapes.ellipse", "Ellipse"),
    ("Triangle", ".shapes.triangle", "Triangle"),
    ("Line", ".shapes.line", "Line"),
    ("Sound", ".sound", "Sound"),
    ("Sprite", ".sprite", "Sprite"),
    ("Tilemap", ".tilemap", "Tilemap"),
    ("ActionMap", ".input", "ActionMap"),
    ("Particle", ".particle", "Particle"),
    ("ParticleSystem", ".particle", "ParticleSystem"),
    ("Scene", ".scene", "Scene"),
    ("SceneManager", ".scene", "SceneManager"),
    ("rect_overlap", ".collision", "rect_overlap"),
    ("point_in_rect", ".collision", "point_in_rect"),
    ("grid_cell_overlap", ".collision", "grid_cell_overlap"),
    ("wrap", ".text", "wrap"),
    ("align", ".text", "align"),
    ("draw_text", ".text", "draw_text"),
]

__all__ = [name for name, _, _ in _IMPORT_MAP_ENTRIES]

_IMPORT_MAP = {
    name: (module_path, attr)
    for name, module_path, attr in _IMPORT_MAP_ENTRIES
}


def __getattr__(name: str) -> object:
    entry = _IMPORT_MAP.get(name)
    if entry is None:
        msg = f"module {__name__!r} has no attribute {name!r}"
        raise AttributeError(msg)
    module_path, attr = entry
    module = importlib.import_module(module_path, __name__)
    value = getattr(module, attr)
    setattr(sys.modules[__name__], name, value)
    return value


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
