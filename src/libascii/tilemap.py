from __future__ import annotations

from collections.abc import Hashable

from .color import Color
from .grid import Grid, validate_glyph


class Tilemap:
    def __init__(
        self,
        tile_grid: list[list[int]],
        tileset: dict[int, tuple[str, Color | None]],
    ) -> None:
        self._tile_grid = [list(row) for row in tile_grid]
        for row in self._tile_grid:
            for tile_id in row:
                if not isinstance(tile_id, Hashable):
                    msg = "tile ids must be hashable"
                    raise TypeError(msg)
        checked: dict[int, tuple[str, Color | None]] = {}
        for tile_id, entry in tileset.items():
            if not isinstance(entry, tuple) or len(entry) != 2:
                msg = "tileset entries must be (char, color) tuples"
                raise ValueError(msg)
            char, color = entry
            validate_glyph(char, "tile char")
            if color is not None and not isinstance(color, Color):
                msg = "tile color must be Color or None"
                raise ValueError(msg)
            checked[tile_id] = (char, color)
        self._tileset = checked

    @property
    def tile_grid(self) -> list[list[int]]:
        return [list(row) for row in self._tile_grid]

    @property
    def tileset(self) -> dict[int, tuple[str, Color | None]]:
        return dict(self._tileset)

    def draw(self, grid: Grid, ox: int, oy: int) -> None:
        tile_rows = len(self._tile_grid)
        if tile_rows == 0:
            return
        ty_start = max(0, -oy)
        ty_end = min(tile_rows, grid.height - oy)
        if ty_start >= ty_end:
            return
        cells: list[tuple[int, int, str, Color | None]] = []
        tileset = self._tileset
        for ty in range(ty_start, ty_end):
            row = self._tile_grid[ty]
            tile_cols = len(row)
            tx_start = max(0, -ox)
            tx_end = min(tile_cols, grid.width - ox)
            if tx_start >= tx_end:
                continue
            grid_y = oy + ty
            for tx in range(tx_start, tx_end):
                tile_id = row[tx]
                entry = tileset.get(tile_id)
                if entry is None:
                    continue
                char, color = entry
                cells.append((ox + tx, grid_y, char, color))
        if cells:
            grid.set_many_unchecked(cells)
