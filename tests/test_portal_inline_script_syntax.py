from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is required for JavaScript syntax validation")
def test_portal_inline_javascript_passes_node_syntax_check():
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "check_inline_js.py"),
            str(ROOT / "app" / "static" / "index.html"),
        ],
        cwd=ROOT,
        check=True,
    )
