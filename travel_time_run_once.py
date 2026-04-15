"""
Travel Time Collector — One-Shot Version
Dijalankan oleh launchd sesuai jadwal, bukan loop sendiri.
"""

import sys
import os
import importlib.util

# Load modul dari file "travel-timeFriday" (nama file tanpa .py)
_dir  = os.path.dirname(os.path.abspath(__file__))
_file = os.path.join(_dir, "travel-timeFriday")

spec = importlib.util.spec_from_file_location("travel_time", _file)
mod  = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)   # type: ignore[union-attr]

if __name__ == "__main__":
    mod.pull_travel_times()
