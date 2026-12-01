from backend.app.database import get_connection

connection = get_connection()

cursor = connection.execute(
    """
    INSERT INTO incidents (
        title, department, first_detected_at
    )
    VALUES (?, ?, datetime('now'))
    """,
    ("Recurring water supply failure - Ward 12", "Water")
)

connection.commit()

print("Incident ID:", cursor.lastrowid)

connection.close()