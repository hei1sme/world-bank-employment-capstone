import subprocess
import sys
from pathlib import Path


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    venv_python = root / ".venv" / "Scripts" / "python.exe"
    python = str(venv_python) if venv_python.exists() else sys.executable
    raise SystemExit(subprocess.call([python, "-m", "pytest", str(root / "tests"), "-q"], cwd=root))
