import os
import sys
import subprocess
from pathlib import Path


def main():
    win = sys.platform == "win32"
    if sys.platform not in ("darwin", "win32") or (win and "ARM" in
            os.environ.get("PROCESSOR_ARCHITEW6432", os.environ.get("PROCESSOR_ARCHITECTURE", "")).upper()):
        sys.exit("Skydive CLI requires macOS or Windows x64.")
    exe = Path(__file__).with_name("skydive.exe" if win else "skydive")
    if win:
        return subprocess.call([str(exe), *sys.argv[1:]])
    os.execv(exe, [str(exe), *sys.argv[1:]])
