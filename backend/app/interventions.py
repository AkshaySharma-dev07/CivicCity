from backend.app.database import get_connection

def create_intervention(incident_id, action, department):
    connection = get_connection()

    try:
        cursor = connection.execute("""
            INSERT INTO interventions (
                incident_id, action, responsible_department, status
            )
            VALUES (?, ?, ?, 'planned')
        """, (incident_id, action, department))

        connection.commit()

        return {
            "intervention_id": cursor.lastrowid,
            "incident_id": incident_id,
            "action": action,
            "department": department,
            "status": "planned"
        }
    finally:
        connection.close()

def update_intervention(intervention_id, new_status, outcome=None):
    allowed = {"planned", "in_progress", "completed"}

    if new_status not in allowed:
        raise ValueError("Invalid intervention status")

    connection = get_connection()
    try:
        cursor = connection.execute(
            """
            UPDATE interventions
            SET status = ?, outcome = ?,
                completed_at = CASE
                    WHEN ? = 'completed' THEN CURRENT_TIMESTAMP
                    ELSE completed_at
                END
            WHERE id = ?
            """,
            (new_status, outcome, new_status, intervention_id)
        )

        connection.commit()

        if cursor.rowcount == 0:
            raise ValueError("Intervention not found")

        return {"intervention_id": intervention_id, "status": new_status}
    finally:
        connection.close()