import os
import subprocess
import sys
from pathlib import Path, PurePath

import pytest
from tests.pytest_contract import inferred_taxonomy_marker, resolved_taxonomy_marker

ROOT = Path(__file__).resolve().parents[1]


def collect(path: Path, expression: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # noqa: S603 - the locked interpreter only collects the supplied test project
        [sys.executable, "-m", "pytest", "--collect-only", "-q", "-m", expression, str(path)],
        cwd=path.parent,
        env=os.environ | {"PYTHONPATH": str(ROOT)},
        capture_output=True,
        text=True,
        check=False,
        timeout=15,
    )


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("tests/unit/test_settings.py", "unit"),
        ("tests/api/test_health.py", "component"),
        ("tests/services/test_health_service.py", "component"),
        ("tests/mcp/test_http.py", "component"),
        ("tests/integration/test_database.py", "integration"),
    ],
)
def test_inferred_taxonomy_marker(path: str, expected: str) -> None:
    assert inferred_taxonomy_marker(PurePath(path)) == expected


def test_resolved_taxonomy_marker_prefers_explicit_marker() -> None:
    assert resolved_taxonomy_marker({"unit"}, PurePath("tests/api/test_health.py")) == "unit"


def test_resolved_taxonomy_marker_rejects_multiple_explicit_markers() -> None:
    with pytest.raises(ValueError, match="multiple taxonomy markers"):
        resolved_taxonomy_marker({"unit", "component"}, PurePath("tests/test_example.py"))


@pytest.mark.component
def test_repository_registers_taxonomy_before_marker_selection() -> None:
    result = collect(Path(__file__), "unit")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "::test_resolved_taxonomy_marker_prefers_explicit_marker" in result.stdout


@pytest.mark.component
def test_collection_lanes_partition_tests_and_reject_ambiguous_markers(tmp_path: Path) -> None:
    (tmp_path / "conftest.py").write_text('pytest_plugins = ["tests.pytest_contract"]\n')
    (tmp_path / "pytest.ini").write_text(
        "[pytest]\nmarkers =\n    unit\n    component\n    integration\n    acceptance\n    live\n    slow\n"
    )
    tests = tmp_path / "tests"
    tests.mkdir()
    (tests / "test_sample.py").write_text(
        "import pytest\n"
        "def test_implicit(): pass\n"
        "@pytest.mark.slow\ndef test_slow(): pass\n"
        "@pytest.mark.component\ndef test_component(): pass\n"
        "@pytest.mark.integration\ndef test_integration(): pass\n"
        "@pytest.mark.acceptance\ndef test_acceptance(): pass\n"
        "@pytest.mark.live\ndef test_live(): pass\n"
    )
    lanes = []
    for lane in ("unit", "component", "integration", "acceptance", "live"):
        result = collect(tests, lane)
        assert result.returncode == 0, result.stdout + result.stderr
        lanes.append({line for line in result.stdout.splitlines() if "::test_" in line})
    all_tests = collect(tests, "")
    selected = {line for line in all_tests.stdout.splitlines() if "::test_" in line}
    assert all_tests.returncode == 0
    assert set.union(*lanes) == selected
    assert sum(map(len, lanes)) == len(selected) == 6
    assert any("test_slow" in node for node in lanes[0])
    (tests / "test_ambiguous.py").write_text(
        "import pytest\n@pytest.mark.unit\n@pytest.mark.component\ndef test_bad(): pass\n"
    )
    conflict = collect(tests, "live")
    assert conflict.returncode == pytest.ExitCode.USAGE_ERROR
    assert "multiple taxonomy markers" in conflict.stdout + conflict.stderr
