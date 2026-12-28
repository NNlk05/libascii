import subprocess
import sys
from pathlib import Path

import pytest

import libascii
import libascii.renderers as renderers


def test_top_level_lazy_exports() -> None:
    assert "HeadlessRenderer" in libascii.__all__
    assert "TkRenderer" in libascii.__all__
    assert "get_char" in libascii.__all__
    assert "TerminalRenderer" in libascii.__all__
    assert libascii.get_char("MAIN", "BLOCK") == "█"
    assert isinstance(libascii.HeadlessRenderer, type)
    assert libascii.HeadlessRenderer is libascii.HeadlessRenderer
    assert libascii.TkRenderer is not None
    with pytest.raises(AttributeError, match="has no attribute"):
        libascii.this_attribute_does_not_exist
    names = dir(libascii)
    assert "Grid" in names
    assert "HeadlessRenderer" in names
    assert "get_char" in names
    assert "TkRenderer" in names


def test_renderers_lazy_exports_and_cache() -> None:
    assert set(renderers.__all__) == {
        "BindingMixin",
        "HeadlessRenderer",
        "Renderer",
        "TerminalRenderer",
        "TkRenderer",
    }
    names = dir(renderers)
    for name in renderers.__all__:
        assert name in names
    assert renderers.HeadlessRenderer is renderers.HeadlessRenderer
    assert renderers.TerminalRenderer is not None
    assert renderers.TkRenderer is not None
    with pytest.raises(AttributeError, match="has no attribute"):
        renderers.this_attribute_does_not_exist


def test_import_stays_light() -> None:
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            (
                "import sys, libascii; "
                "assert 'tkinter' not in sys.modules; "
                "assert 'playsound3' not in sys.modules; "
                "assert 'libascii' in sys.modules"
            ),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


def test_import_map_matches_all() -> None:
    assert set(libascii._IMPORT_MAP.keys()) == set(libascii.__all__)
    for name in (
        "Grid",
        "Color",
        "Game",
        "Renderer",
        "TerminalRenderer",
        "HeadlessRenderer",
        "TkRenderer",
        "get_char",
    ):
        assert getattr(libascii, name) is not None


def test_renderers_type_checking_exports_have_no_noqa() -> None:
    root = Path(__file__).resolve().parent.parent
    renderers_source = (
        root / "src/libascii/renderers/__init__.py"
    ).read_text()
    assert "# noqa" not in renderers_source
    init_source = (root / "src/libascii/__init__.py").read_text()
    assert "# noqa" not in init_source
    assert "# type: ignore" not in init_source
