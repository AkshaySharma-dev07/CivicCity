
import csv
from backend.app.database import get_connection, initialize_database
from pathlib import Path

CSV_PATH = Path(__file__).resolve().parents[2] / "data" / "synthetic_complaints.csv"

initialize_database()

with CSV_PATH.open(encoding="utf-8", newline="") as file:
    rows = list(csv.DictReader(file))

with get_connection() as connection:
    connection.executemany(
        """
        INSERT INTO complaints (
            description, department, category, ward,
            latitude, longitude, created_at, status, source
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (
                r["description"], r["department"], r["category"],
                r["ward"], float(r["latitude"]), float(r["longitude"]),
                r["created_at"], r["status"], r["source"]
            )
            for r in rows
        ]
    )

print(f"Imported {len(rows)} complaints.")
