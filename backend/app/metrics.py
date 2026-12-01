from backend.app.database import get_connection


def record_incident_metrics(incident_id, baseline_count, followup_count):
    if baseline_count < 0 or followup_count < 0:
        raise ValueError("Complaint counts cannot be negative")

    recurrence_rate = (
        followup_count / baseline_count if baseline_count > 0 else None
    )

    connection = get_connection()
    try:
        cursor = connection.execute(
            """
            INSERT INTO incident_metrics (
                incident_id, baseline_count,
                followup_count, recurrence_rate
            )
            VALUES (?, ?, ?, ?)
            """,
            (incident_id, baseline_count, followup_count, recurrence_rate)
        )
        connection.commit()

        reduction_percent = (
            ((baseline_count - followup_count) / baseline_count) * 100
            if baseline_count > 0 else None
        )

        return {
            "metric_id": cursor.lastrowid,
            "incident_id": incident_id,
            "baseline_complaints": baseline_count,
            "followup_complaints": followup_count,
            "recurrence_rate": recurrence_rate,
            "reduction_percent": reduction_percent
        }
    finally:
        connection.close()