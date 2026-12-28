from __future__ import annotations

from typing import TYPE_CHECKING

from .._renderers.base import BindingMixin, Renderer

__all__ = [
    "BindingMixin",
    "HeadlessRenderer",
    "Renderer",
    "TerminalRenderer",
    "TkRenderer",
]

if TYPE_CHECKING:
    from .headless import HeadlessRenderer as HeadlessRenderer
    from .terminal import TerminalRenderer as TerminalRenderer
    from .tk import TkRenderer as TkRenderer


def __getattr__(name: str) -> object:
    if name == "HeadlessRenderer":
        from .headless import HeadlessRenderer

        globals()[name] = HeadlessRenderer
        return HeadlessRenderer
    if name == "TerminalRenderer":
        from .terminal import TerminalRenderer

        globals()[name] = TerminalRenderer
        return TerminalRenderer
    if name == "TkRenderer":
        from .tk import TkRenderer

        globals()[name] = TkRenderer
        return TkRenderer
    msg = f"module {__name__!r} has no attribute {name!r}"
    raise AttributeError(msg)


def __dir__() -> list[str]:
    return sorted(set(__all__) | set(globals()))
