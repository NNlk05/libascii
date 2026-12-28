from __future__ import annotations

import threading
import time
from collections.abc import Generator
from contextlib import contextmanager
from typing import Any, cast, override
from unittest.mock import MagicMock

import pytest

from libascii import Sound
from libascii.sound import SoundError


class FakePlayObject:
    def __init__(
        self,
        alive: bool = True,
        wait_error: Exception | None = None,
    ) -> None:
        self.alive = alive
        self.stopped = False
        self.waited = False
        self.wait_error = wait_error

    def stop(self) -> None:
        self.stopped = True
        self.alive = False

    def is_alive(self) -> bool:
        return self.alive

    def wait(self) -> None:
        self.waited = True
        if self.wait_error is not None:
            raise self.wait_error


class AlwaysAlivePlayObject(FakePlayObject):
    @override
    def is_alive(self) -> bool:
        return True


class FailingStopPlayObject(FakePlayObject):
    def __init__(self, error: Exception) -> None:
        super().__init__(alive=True)
        self.error = error

    @override
    def stop(self) -> None:
        raise self.error


class FakePS:
    def __init__(
        self,
        play_object: object | None = None,
        error: Exception | None = None,
        started: threading.Event | None = None,
        gate: threading.Event | None = None,
    ) -> None:
        self.play_object = play_object
        self.error = error
        self.started = started
        self.gate = gate
        self.calls: list[tuple[str, bool]] = []

    def playsound(self, path: str, block: bool = False) -> object | None:
        self.calls.append((path, block))
        if self.started is not None:
            self.started.set()
        if self.gate is not None and not self.gate.wait(timeout=2):
            raise TimeoutError("gate not released")
        if self.error is not None:
            raise self.error
        return self.play_object


@contextmanager
def fake_playsound(
    play_object: object | None = None,
    error: Exception | None = None,
    started: threading.Event | None = None,
    gate: threading.Event | None = None,
) -> Generator[FakePS]:
    import libascii.sound as sound_module

    fake = FakePS(
        play_object=play_object,
        error=error,
        started=started,
        gate=gate,
    )
    original_ps = sound_module._ps
    sound_module._ps = fake
    try:
        yield fake
    finally:
        sound_module._ps = original_ps


def test_sound_play_calls_playsound() -> None:
    mock_play_object = MagicMock()
    mock_ps = MagicMock()
    mock_ps.playsound.return_value = mock_play_object

    import libascii.sound as sound_module

    original_ps = sound_module._ps
    sound_module._ps = mock_ps
    try:
        s = Sound("test.wav")
        result = s.play()
        mock_ps.playsound.assert_called_once_with("test.wav", block=False)
        assert result is mock_play_object
    finally:
        sound_module._ps = original_ps


def test_sound_stop_with_none_raises() -> None:
    with fake_playsound():
        s = Sound("test.wav")
        with pytest.raises(TypeError, match="play_object must not be None"):
            s.stop(cast(Any, None))


def test_sound_is_playing_with_none_raises() -> None:
    with fake_playsound():
        s = Sound("test.wav")
        with pytest.raises(TypeError, match="play_object must not be None"):
            s.is_playing(cast(Any, None))


def test_sound_wait_done_with_none_raises() -> None:
    with fake_playsound():
        s = Sound("test.wav")
        with pytest.raises(TypeError, match="play_object must not be None"):
            s.wait_done(cast(Any, None))


def test_sound_init_stores_path() -> None:
    import libascii.sound as sound_module

    original_ps = sound_module._ps
    sound_module._ps = None
    try:
        s = Sound("test.wav")
        assert s.path == "test.wav"
    finally:
        sound_module._ps = original_ps


def test_sound_play_blocking_registers_and_waits() -> None:
    play_object = FakePlayObject(alive=True)

    def release() -> None:
        time.sleep(0.02)
        play_object.alive = False

    with fake_playsound(play_object=play_object) as fake:
        s = Sound("test.wav")
        releaser = threading.Thread(target=release)
        releaser.start()
        try:
            result = s.play(block=True)
        finally:
            releaser.join(timeout=2)
        assert not releaser.is_alive()
        assert result is play_object
        assert play_object.waited is True
        assert play_object not in s._active
        assert fake.calls == [("test.wav", False)]


def test_sound_play_blocking_stop_all_cancels() -> None:
    play_object = FakePlayObject(alive=True)
    errors: list[BaseException] = []

    with fake_playsound(play_object=play_object):
        s = Sound("test.wav")

        def run_play() -> None:
            try:
                s.play(block=True)
            except BaseException as exc:
                errors.append(exc)

        thread = threading.Thread(target=run_play)
        thread.start()
        try:
            deadline = time.monotonic() + 2
            while not s._active and time.monotonic() < deadline:
                time.sleep(0.005)
            assert s._active == [play_object]
            s.stop_all()
            thread.join(timeout=2)
            assert not thread.is_alive()
        finally:
            if thread.is_alive():
                s.stop_all()
                thread.join(timeout=2)
        assert errors == []
        assert play_object.stopped is True


def test_sound_play_blocking_stop_all_generation_cancels() -> None:
    play_object = FakePlayObject(alive=True)
    started = threading.Event()
    gate = threading.Event()
    results: list[object] = []
    errors: list[BaseException] = []

    with fake_playsound(
        play_object=play_object,
        started=started,
        gate=gate,
    ) as fake:
        s = Sound("test.wav")

        def run_play() -> None:
            try:
                results.append(s.play(block=True))
            except BaseException as exc:
                errors.append(exc)

        thread = threading.Thread(target=run_play)
        thread.start()
        try:
            assert started.wait(timeout=2)
            s.stop_all()
            gate.set()
            thread.join(timeout=2)
            assert not thread.is_alive()
        finally:
            gate.set()
            if thread.is_alive():
                s.stop_all()
                thread.join(timeout=2)
        assert fake.calls == [("test.wav", False)]
        assert errors == []
        assert results == [play_object]
        assert play_object.stopped is True
        assert s._active == []


def test_sound_wait_done_timeout_no_thread_leak() -> None:
    play_object = AlwaysAlivePlayObject()
    with fake_playsound(play_object=play_object):
        s = Sound("test.wav")
        before = threading.active_count()
        with pytest.raises(TimeoutError):
            s.wait_done(play_object, timeout=0.02)
        after = threading.active_count()
    assert after <= before


def test_sound_wait_done_short_circuits_dead_handle_and_propagates() -> None:
    play_object = FakePlayObject(
        alive=False,
        wait_error=RuntimeError("boom"),
    )
    with fake_playsound(play_object=play_object):
        s = Sound("test.wav")
        with pytest.raises(RuntimeError, match="boom"):
            s.wait_done(play_object)
        assert play_object.waited is True
        with pytest.raises(ValueError):
            s.wait_done(play_object, timeout=-1)


def test_sound_stop_removes_handle_and_stop_all_clears_on_error() -> None:
    play_object = FakePlayObject(alive=True)
    with fake_playsound(play_object=play_object):
        s = Sound("test.wav")
        s.play()
        assert s._active == [play_object]
        s.stop(play_object)
        assert s._active == []

    oserror_object = FailingStopPlayObject(OSError("stop failed"))
    s = Sound("test.wav")
    s._active = [oserror_object]
    s.stop_all()
    assert s._active == []

    runtime_object = FailingStopPlayObject(RuntimeError("stop failed"))
    s = Sound("test.wav")
    s._active = [runtime_object]
    with pytest.raises(RuntimeError, match="stop failed"):
        s.stop_all()
    assert s._active == []


def test_sound_play_error_includes_hint_and_wraps() -> None:
    with fake_playsound(error=OSError("no audio")):
        s = Sound("test.wav")
        with pytest.raises(SoundError) as exc_info:
            s.play()
    exc = exc_info.value
    assert "failed to play test.wav" in str(exc)
    assert isinstance(exc, RuntimeError)
    assert isinstance(exc.__cause__, OSError)

    with fake_playsound(play_object=None):
        s = Sound("test.wav")
        with pytest.raises(SoundError, match="returned None"):
            s.play()


def test_sound_stop_active_removed() -> None:
    assert not hasattr(Sound, "stop_active")


def test_sound_path_validation() -> None:
    with pytest.raises(ValueError, match="path must not be empty"):
        Sound("")
    with pytest.raises(TypeError, match="path must be str or Path"):
        Sound(cast(Any, 123))
