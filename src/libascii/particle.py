from __future__ import annotations

import math

from .color import Color
from .grid import Grid, validate_glyph


class Particle:
    __slots__ = (
        "x",
        "y",
        "vx",
        "vy",
        "life",
        "max_life",
        "char",
        "color",
        "fade_chars",
        "dead",
    )

    def __init__(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        life: float,
        char: str,
        color: Color | None,
        fade_chars: list[str] | None = None,
    ) -> None:
        if (
            not isinstance(life, (int, float))
            or isinstance(life, bool)
            or not math.isfinite(life)
            or life <= 0
        ):
            msg = "life must be a positive finite number"
            raise ValueError(msg)
        validate_glyph(char)
        fade = list(fade_chars) if fade_chars is not None else []
        for fade_char in fade:
            validate_glyph(fade_char, "fade char")
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = float(life)
        self.max_life = float(life)
        self.char = char
        self.color = color
        self.fade_chars = fade
        self.dead = False

    def update(self, dt: float) -> None:
        if self.dead:
            return
        if (
            not isinstance(dt, (int, float))
            or isinstance(dt, bool)
            or not math.isfinite(dt)
        ):
            msg = "dt must be a finite number"
            raise ValueError(msg)
        if dt <= 0:
            return
        step = min(float(dt), self.life)
        self.life -= step
        self.x += self.vx * step
        self.y += self.vy * step
        if self.life <= 0:
            self.life = 0.0
            self.dead = True
        self._update_char()

    def _update_char(self) -> None:
        if not self.fade_chars:
            return
        if self.max_life == 0:
            return
        fraction = 1.0 - self.life / self.max_life
        index = int(fraction * len(self.fade_chars))
        if index < 0:
            index = 0
        elif index >= len(self.fade_chars):
            index = len(self.fade_chars) - 1
        self.char = self.fade_chars[index]

    @property
    def position(self) -> tuple[int, int]:
        return (math.floor(self.x + 0.5), math.floor(self.y + 0.5))


class ParticleSystem:
    __slots__ = ("particles",)

    def __init__(self) -> None:
        self.particles: list[Particle] = []

    def emit(
        self,
        x: float,
        y: float,
        vx: float = 0.0,
        vy: float = 0.0,
        life: float = 1.0,
        char: str = "*",
        color: Color | None = None,
        fade_chars: list[str] | None = None,
    ) -> None:
        self.particles.append(
            Particle(x, y, vx, vy, life, char, color, fade_chars)
        )

    def update(self, dt: float) -> None:
        if (
            not isinstance(dt, (int, float))
            or isinstance(dt, bool)
            or not math.isfinite(dt)
        ):
            msg = "dt must be a finite number"
            raise ValueError(msg)
        dt = max(float(dt), 0.0)
        write = 0
        for particle in self.particles:
            particle.update(dt)
            if not particle.dead:
                self.particles[write] = particle
                write += 1
        del self.particles[write:]

    def draw(self, grid: Grid) -> None:
        grid_w = grid.width
        grid_h = grid.height
        by_position: dict[tuple[int, int], tuple[str, Color | None]] = {}
        for particle in self.particles:
            if particle.dead:
                continue
            px, py = particle.position
            if 0 <= px < grid_w and 0 <= py < grid_h:
                by_position[(px, py)] = (particle.char, particle.color)
        cells: list[tuple[int, int, str, Color | None]] = []
        for (px, py), (char, color) in by_position.items():
            if grid.get(px, py) != (char, color):
                cells.append((px, py, char, color))
        if cells:
            grid.set_many_unchecked(cells)
