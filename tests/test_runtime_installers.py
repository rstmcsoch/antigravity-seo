"""Static installer/runtime contract checks for Antigravity SEO."""

import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_unix_installer_delegates_to_antigravity_installer() -> None:
    text = (ROOT / "install-antigravity.sh").read_text(encoding="utf-8")
    assert "scripts/install_antigravity_package.py" in text
    assert "pip install --user" not in text
    assert "python3 -m venv" not in text


def test_windows_installer_delegates_to_antigravity_installer() -> None:
    text = (ROOT / "install-antigravity.ps1").read_text(encoding="utf-8")
    assert "scripts\\install_antigravity_package.py" in text
    assert "SetEnvironmentVariable('PATH'" not in text


@pytest.mark.skipif(
    os.name != "posix", reason="the executable bit is a POSIX mode bit; Windows has none"
)
def test_launcher_is_executable() -> None:
    assert (ROOT / "scripts/antigravity-seo").stat().st_mode & 0o100


def test_launcher_uses_safe_exec() -> None:
    text = (ROOT / "scripts/antigravity-seo").read_text(encoding="utf-8")
    assert 'exec "${python_override}" "${runtime}" "$@"' in text
    assert 'exec "$@" "${runtime}" "${script_args[@]+"${script_args[@]}"}"' in text
    assert "eval " not in text
