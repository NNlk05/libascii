from __future__ import annotations

import threading
import time
from pathlib import Path
from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    from typing import Protocol

    class _PlayObject(Protocol):
        def stop(self) -> None: ...
        def is_alive(self) -> bool: ...
        def wait(self) -> None: ...

    PlayObject = _PlayObject
else:
    PlayObject = object


__all__ = ["Sound", "SoundError"]

_ps: object | None = None
_WAIT_POLL_INTERVAL = 0.01


class SoundError(RuntimeError):
    pass


def _import_playsound3() -> object:
    global _ps
    if _ps is not None:
        return _ps
    try:
        import playsound3 as _ps_module
    except ImportError as exc:
        msg = (
            "playsound3 is required for Sound. Install it with "
            "`pip install playsound3`."
        )
        raise ImportError(msg) from exc
    _ps = _ps_module
    return _ps_module


class Sound:
    def __init__(self, path: str | Path) -> None:
        if not isinstance(path, (str, Path)):
            msg = f"path must be str or Path, got {type(path).__name__}"
            raise TypeError(msg)
        path_str = str(path)
        if not path_str:
            msg = "path must not be empty"
            raise ValueError(msg)
        self.path = path_str
        self._active: list[PlayObject] = []
        self._lock = threading.Lock()
        self._generation = 0

    def _prune(self) -> None:
        self._active = [obj for obj in self._active if obj.is_alive()]

    def _reap(self, play_object: PlayObject) -> None:
        try:
            if not play_object.is_alive():
                play_object.wait()
        except (OSError, ProcessLookupError):
            pass

    def _remove_active(self, play_object: PlayObject) -> None:
        with self._lock:
            if play_object in self._active:
                self._active.remove(play_object)
            self._prune()

    def play(self, block: bool = False) -> PlayObject:
        ps_module = _import_playsound3()
        with self._lock:
            generation = self._generation
        try:
            play_object = cast(
                PlayObject,
                getattr(ps_module, "playsound")(self.path, block=False),
            )
        except Exception as exc:
            msg = f"failed to play {self.path}: {exc}"
            raise SoundError(msg) from exc
        if play_object is None:
            msg = f"failed to play {self.path}: playsound3 returned None"
            raise SoundError(msg)
        with self._lock:
            cancelled = generation != self._generation
            if not cancelled:
                self._prune()
                self._active.append(play_object)
        if cancelled:
            try:
                play_object.stop()
            except (OSError, ProcessLookupError):
                pass
            self._reap(play_object)
            return play_object
        if block:
            self._wait_for_play(play_object, generation)
        return play_object

    def _wait_for_play(self, play_object: PlayObject, generation: int) -> None:
        while True:
            with self._lock:
                if (
                    play_object not in self._active
                    or generation != self._generation
                ):
                    return
            try:
                alive = play_object.is_alive()
            except (OSError, ProcessLookupError):
                alive = False
            if not alive:
                self._remove_active(play_object)
                self._reap(play_object)
                return
            time.sleep(_WAIT_POLL_INTERVAL)

    def stop_all(self) -> None:
        with self._lock:
            self._generation += 1
            active = list(self._active)
            self._active.clear()
        for play_object in active:
            try:
                play_object.stop()
            except (OSError, ProcessLookupError):
                pass
            self._reap(play_object)

    def stop(self, play_object: PlayObject) -> None:
        if play_object is None:
            msg = "play_object must not be None"
            raise TypeError(msg)
        self._remove_active(play_object)
        try:
            play_object.stop()
        except (OSError, ProcessLookupError):
            pass
        self._reap(play_object)

    def is_playing(self, play_object: PlayObject) -> bool:
        if play_object is None:
            msg = "play_object must not be None"
            raise TypeError(msg)
        return play_object.is_alive()

    def wait_done(
        self, play_object: PlayObject, timeout: float | None = None
    ) -> None:
        if play_object is None:
            msg = "play_object must not be None"
            raise TypeError(msg)
        if timeout is not None and timeout < 0:
            msg = "timeout must be non-negative or None"
            raise ValueError(msg)
        if timeout is None:
            play_object.wait()
            return
        deadline = time.monotonic() + timeout
        while True:
            if not play_object.is_alive():
                play_object.wait()
                return
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                msg = (
                    f"playback of {self.path} did not complete within "
                    f"{timeout}s"
                )
                raise TimeoutError(msg)
            time.sleep(min(_WAIT_POLL_INTERVAL, remaining))

    def close(self) -> None:
        self.stop_all()

    def __enter__(self) -> Sound:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()
