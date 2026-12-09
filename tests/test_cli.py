import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent


def test_it_exits_with_code_1_when_required_argument_is_absent() -> None:
    result = subprocess.run(
        [sys.executable, "cli.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 1
    assert "No such argument: username" in result.stdout
