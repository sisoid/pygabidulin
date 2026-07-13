from pathlib import Path
import shutil
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
SAGE = shutil.which("sage")


@pytest.mark.skipif(SAGE is None, reason="SageMath is not installed")
def test_systematic_construction_matches_sage():
    process = subprocess.run(
        [
            sys.executable,
            str(ROOT / "validation" / "cross_validate.py"),
            "--sage",
            SAGE,
        ],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=True,
    )
    assert "3 cases matched exactly" in process.stdout
