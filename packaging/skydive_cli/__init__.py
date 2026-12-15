import os
import sys
from pathlib import Path


def main():
    if sys.platform != "darwin":
        sys.exit("Skydive requires macOS and Xcode Command Line Tools.")
    src = Path(__file__).with_name("skydive.swift")
    os.execv("/usr/bin/xcrun", ["xcrun", "swift", str(src), *sys.argv[1:]])
