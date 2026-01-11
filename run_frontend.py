"""
Run the Streamlit frontend
Usage: python run_frontend.py
"""
import subprocess
import sys
import os
from pathlib import Path

if __name__ == "__main__":
    # Change to project root directory
    project_root = Path(__file__).parent
    os.chdir(project_root)
    subprocess.run([sys.executable, "-m", "streamlit", "run", "frontend/main.py"])
