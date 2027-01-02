#!/usr/bin/env python3
"""The writing guard is gone. Older installs still call this file, and a missing hook file
would block their edits, so it loads the rules and blocks nothing. `install.py` replaces it."""
import runpy
from pathlib import Path

runpy.run_path(str(Path(__file__).resolve().parent.parent / "plugin" / "rules" / "load.py"), run_name="__main__")
