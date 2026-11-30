from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://app:app@localhost:5432/dga_test")
os.environ.setdefault("FLASK_DATABASE_URL", "postgresql+psycopg2://app:app@localhost:5432/dga_test")
os.environ.setdefault("SECRET_KEY", "test-secret-key")
os.environ.setdefault("ML_API_URL", "http://localhost:8000")
