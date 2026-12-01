import csv
from pathlib import Path
from backend.app.database import get_connection

CSV_PATH = Path(__file__).resolve().parents[2] / "data" / "synthetic_complaints.csv"

with CSV_PATH.open(encoding="utf-8", newline="") as file:
    csv_rows = list(csv.DictReader(file))

connection = get_connection()

try:
    columns = [
        row["name"]
        for row in connection.execute("PRAGMA table_info(complaints)")
    ]

    if "synthetic_incident_id" not in columns:
        connection.execute(
            "ALTER TABLE complaints ADD COLUMN synthetic_incident_id TEXT"
        )

    db_rows = connection.execute("""
        SELECT id FROM complaints
        WHERE source = 'synthetic'
        ORDER BY id
    """).fetchall()

    if len(db_rows) != len(csv_rows):
        raise ValueError("CSV and database row counts do not match.")

    for db_row, csv_row in zip(db_rows, csv_rows):
        connection.execute(
            "UPDATE complaints SET synthetic_incident_id = ? WHERE id = ?",
            (csv_row["synthetic_incident_id"], db_row["id"])
        )

    connection.commit()
    print(f"Updated incident labels for {len(db_rows)} complaints.")

finally:
    connection.close()