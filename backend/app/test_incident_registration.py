from backend.app.database import get_connection
from backend.app.incidents import register_incident

connection = get_connection()

complaint_ids = [
    row["id"]
    for row in connection.execute(
        """
        SELECT id FROM complaints
        WHERE source = 'synthetic' AND department = 'Water'
        LIMIT 5
        """
    ).fetchall()
]

connection.close()

result = register_incident(
    "Recurring water supply issue - demo",
    "Water",
    complaint_ids
)

print(result)