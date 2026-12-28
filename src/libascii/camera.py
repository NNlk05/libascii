from __future__ import annotations


class Camera:
    __slots__ = (
        "_viewport_width",
        "_viewport_height",
        "_world_width",
        "_world_height",
        "_offset_x",
        "_offset_y",
    )

    def __init__(
        self,
        viewport_width: int,
        viewport_height: int,
        world_width: int,
        world_height: int,
    ) -> None:
        for name, value in (
            ("viewport_width", viewport_width),
            ("viewport_height", viewport_height),
            ("world_width", world_width),
            ("world_height", world_height),
        ):
            if (
                not isinstance(value, int)
                or isinstance(value, bool)
                or value <= 0
            ):
                msg = f"{name} must be a positive integer"
                raise ValueError(msg)
        self._viewport_width = viewport_width
        self._viewport_height = viewport_height
        self._world_width = world_width
        self._world_height = world_height
        self._offset_x = 0
        self._offset_y = 0

    @property
    def viewport_width(self) -> int:
        return self._viewport_width

    @property
    def viewport_height(self) -> int:
        return self._viewport_height

    @property
    def world_width(self) -> int:
        return self._world_width

    @property
    def world_height(self) -> int:
        return self._world_height

    @property
    def offset(self) -> tuple[int, int]:
        return (self._offset_x, self._offset_y)

    @property
    def visible_rect(self) -> tuple[int, int, int, int]:
        return (
            self._offset_x,
            self._offset_y,
            max(
                0,
                min(
                    self._viewport_width,
                    self._world_width - self._offset_x,
                ),
            ),
            max(
                0,
                min(
                    self._viewport_height,
                    self._world_height - self._offset_y,
                ),
            ),
        )

    def set_offset(self, ox: int, oy: int) -> None:
        max_x = max(0, self._world_width - self._viewport_width)
        max_y = max(0, self._world_height - self._viewport_height)
        self._offset_x = min(max(0, ox), max_x)
        self._offset_y = min(max(0, oy), max_y)

    def follow(self, target_x: int, target_y: int) -> None:
        ox = target_x - (self._viewport_width - 1) // 2
        oy = target_y - (self._viewport_height - 1) // 2
        self.set_offset(ox, oy)
