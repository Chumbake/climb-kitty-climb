"""Render the current scenery comparison from its exact native tile data."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).with_name("check_scenery.py")),run_name="__main__")
