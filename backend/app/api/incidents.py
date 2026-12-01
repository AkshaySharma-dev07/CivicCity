from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from backend.app.database import get_connection
from backend.app.incidents import register_incident

router = APIRouter(prefix="/incidents", tags=["Incidents"])


class IncidentCreate(BaseModel):
    title: str = Field(min_length=5, max_length=200)
    department: str
    complaint_ids: list[int] = Field(min_length=1)
    severity: str = "medium"


@router.post("/", status_code=201)
def create_incident(data: IncidentCreate):
    if data.severity not in {"low", "medium", "high", "critical"}:
        raise HTTPException(status_code=400, detail="Invalid severity")

    try:
        return register_incident(
            data.title,
            data.department,
            data.complaint_ids,
            data.severity
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.get("/{incident_id}")
def get_incident(incident_id: int):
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
            SELECT c.*, ic.similarity_score
            FROM complaints c
            JOIN incident_complaints ic ON c.id = ic.complaint_id
            WHERE ic.incident_id = ?
            """,
            (incident_id,)
        ).fetchall()

        interventions = connection.execute(
            "SELECT * FROM interventions WHERE incident_id = ?",
            (incident_id,)
        ).fetchall()

        hypotheses = connection.execute(
            "SELECT * FROM root_cause_hypotheses WHERE incident_id = ?",
            (incident_id,)
        ).fetchall()

        metrics = connection.execute(
            "SELECT * FROM incident_metrics WHERE incident_id = ?",
            (incident_id,)
        ).fetchall()

        return {
            "incident": dict(incident),
            "complaints": [dict(row) for row in complaints],
            "interventions": [dict(row) for row in interventions],
            "root_cause_hypotheses": [dict(row) for row in hypotheses],
            "metrics": [dict(row) for row in metrics]
        }

    finally:
        connection.close()