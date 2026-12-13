import tomllib
from pathlib import Path

import pytest

from app.core.config import APISettings

pytestmark = pytest.mark.unit


def test_default_version_matches_the_project_version() -> None:
    # The container installs no package metadata, so the default cannot be read from it.
    project = tomllib.loads((Path(__file__).parents[2] / "pyproject.toml").read_text(encoding="utf-8"))["project"]

    assert APISettings().app_version == project["version"]
