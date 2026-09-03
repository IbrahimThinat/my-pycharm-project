import subprocess
import sys
from pathlib import Path

dashboard = Path(__file__).parent / "build_dashboard.py"

subprocess.run([
    sys.executable,
    "-m",
    "streamlit",
    "run",
    str(dashboard)
])