
import json

from fastapi import APIRouter, HTTPException

from backend.app.database import get_connection
from backend.app.root_cause import analyze_root_cause

router = APIRouter(prefix="/root-cause", tags=["Root Cause"])


@router.get("/{department}")
def get_department_analysis(department: str):
    connection = get_connection()

    try:
        complaints = connection.execute(
            """
            SELECT * FROM complaints
            WHERE department = ? AND source = 'synthetic'
            """,
            (department,)
        ).fetchall()

        result = analyze_root_cause(complaints)

        if not complaints:
            raise HTTPException(
                status_code=404,
                detail="No complaints found for this department"
            )

        return result

    finally:
        connection.close()


@router.post("/{incident_id}/analyze")
def analyze_incident_root_cause(incident_id: int):
    connection = get_connection()

    try:
        incident = connection.execute(
            "SELECT * FROM incidents WHERE id = ?",
            (incident_id,)
        ).fetchone()

        if incident is None:
            raise HTTPException(status_code=404, detail="Incident not found")

        complaints = connection.execute(
            """
            SELECT c.*
            FROM complaints c
            JOIN incident_complaints ic
                ON c.id = ic.complaint_id
            WHERE ic.incident_id = ?
            """,
            (incident_id,)
        ).fetchall()

        if not complaints:
            raise HTTPException(
                status_code=400,
                detail="This incident has no linked complaints"
            )

        result = analyze_root_cause(complaints)

        if "hypothesis" not in result:
            raise HTTPException(
                status_code=400,
                detail=result.get("message", "Unable to generate hypothesis")
            )

        evidence_data = {
            "evidence": result["evidence"],
            "recommended_action": result["recommended_action"]
        }

        cursor = connection.execute(
            """
            INSERT INTO root_cause_hypotheses (
                incident_id, hypothesis, evidence_json,
                verification_status
            )
            VALUES (?, ?, ?, 'unverified')
            """,
            (
                incident_id,
                result["hypothesis"],
                json.dumps(evidence_data)
            )
        )

        connection.commit()

        return {
            "hypothesis_id": cursor.lastrowid,
            "incident_id": incident_id,
            "hypothesis": result["hypothesis"],
            "evidence": result["evidence"],
            "recommended_action": result["recommended_action"],
            "verification_status": "unverified"
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
