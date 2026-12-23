import subprocess
from pathlib import Path


def revision():
    root = Path(__file__).resolve().parents[1]
    if not (root / ".git").exists():
        return "unversioned"
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=root, text=True
    ).strip()
