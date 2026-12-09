from __future__ import annotations

import os
from pathlib import Path


DB_PATH = Path(os.getenv("TOMDOM_DB_PATH", "./data/tomdom.sqlite3"))
MAX_RADIUS_KM = float(os.getenv("TOMDOM_MAX_RADIUS_KM", "20"))

if MAX_RADIUS_KM <= 0:
    raise RuntimeError("TOMDOM_MAX_RADIUS_KM must be greater than zero.")
