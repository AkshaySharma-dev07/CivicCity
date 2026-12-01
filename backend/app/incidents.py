
from backend.app.database import get_connection


def register_incident(title, department, complaint_ids, severity="medium"):
    if not complaint_ids:
        raise ValueError("An incident must contain at least one complaint")

    if len(complaint_ids) != len(set(complaint_ids)):
        raise ValueError("Duplicate complaint IDs are not allowed")

    connection = get_connection()

    try:
        placeholders = ",".join("?" for _ in complaint_ids)

        rows = connection.execute(
            f"""
            SELECT id, department, synthetic_incident_id
            FROM complaints
            WHERE id IN ({placeholders})
            """,
            complaint_ids
        ).fetchall()

        if len(rows) != len(complaint_ids):
            raise ValueError("One or more complaint IDs do not exist")

        # All complaints must belong to the requested department.
        if any(row["department"] != department for row in rows):
            raise ValueError("All complaints must belong to the selected department")

        # Synthetic records must belong to the same ground-truth incident.
        synthetic_ids = {
            row["synthetic_incident_id"]
            for row in rows
            if row["synthetic_incident_id"] is not None
        }

        if len(synthetic_ids) > 1:
            raise ValueError(
                "Complaints belong to different detected incident groups"
            )

        cursor = connection.execute(
            """
            INSERT INTO incidents (
                title, department, severity, first_detected_at
            )
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            """,
            (title, department, severity)
        )

        incident_id = cursor.lastrowid

        connection.executemany(
            """
            INSERT INTO incident_complaints (
                incident_id, complaint_id, similarity_score
            )
            VALUES (?, ?, ?)
            """,
            [
                (incident_id, complaint_id, None)
                for complaint_id in complaint_ids
            ]
        )

        connection.commit()

        return {
            "incident_id": incident_id,
            "title": title,
            "department": department,
            "linked_complaints": len(complaint_ids)
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
