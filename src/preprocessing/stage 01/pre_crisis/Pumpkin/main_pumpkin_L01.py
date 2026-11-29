import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "src"

scripts = ["pettah_pumpkin_L01.py", "kandy_pumpkin_L01.py", "dambulla_pumpkin_L01.py"]

for script in scripts:
    script_path = SRC_DIR / script
    subprocess.run([sys.executable, str(script_path)], check=True)
