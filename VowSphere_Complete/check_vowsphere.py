"""Read-only local checks for the VowSphere Streamlit project."""
from __future__ import annotations

import importlib.util
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "database" / "wedding_planner.db"
REQUIRED_TABLES = {
    "users", "wedding_profiles", "venues", "vendors",
    "vendor_bookings", "budget_categories", "expenses",
    "guests", "invitations", "events", "tasks",
}
REQUIRED_PACKAGES = ("streamlit", "sqlalchemy", "pandas", "bcrypt")

print("VowSphere project check")
print("=" * 28)

missing = []
for package in REQUIRED_PACKAGES:
    available = importlib.util.find_spec(package) is not None
    print(f"{'OK' if available else 'MISSING'}  Python package: {package}")
    if not available:
        missing.append(package)

if not DB_PATH.exists():
    print(f"MISSING  Database file: {DB_PATH}")
    sys.exit(1)

try:
    connection = sqlite3.connect(f"file:{DB_PATH.as_posix()}?mode=ro", uri=True)
    integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
    tables = {row[0] for row in connection.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    )}
    connection.close()
    print(f"{'OK' if integrity == 'ok' else 'FAIL'}  SQLite integrity: {integrity}")
    missing_tables = sorted(REQUIRED_TABLES - tables)
    print(f"{'OK' if not missing_tables else 'FAIL'}  Required database tables")
    if missing_tables:
        print("Missing tables:", ", ".join(missing_tables))
        sys.exit(1)
except Exception as error:
    print("FAIL  Database check:", error)
    sys.exit(1)

if missing:
    print("\nInstall missing packages with:")
    print("python -m pip install -r requirements.txt")
    sys.exit(1)

print("\nProject files and database checks passed.")
print("Next run: python -m streamlit run app.py")
