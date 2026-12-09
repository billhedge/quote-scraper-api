import subprocess
import sys

import quotescraper


def test_package_imports() -> None:
    assert quotescraper.__version__


def test_module_entry_point_prints_help() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "quotescraper", "--help"],
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert result.returncode == 0
    assert "usage" in result.stdout.lower()
