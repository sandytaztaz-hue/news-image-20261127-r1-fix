#!/usr/bin/env python3
"""Copy entry.png to /output/entry.png. Stdlib only - the make.fun
sandbox installs nothing, so no third-party imports here."""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(src, "/output/entry.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
