
from fastapi import APIRouter, HTTPException, Query, status

from backend.app.database import get_connection
from backend.app.schemas.complaint import (
    ComplaintCreate,
    ComplaintResponse
)


router = APIRouter(
    prefix="/complaints",
    tags=["Complaints"]
)


@router.post(
    "",
    response_model=ComplaintResponse,
    status_code=status.HTTP_201_CREATED
)
def create_complaint(complaint: ComplaintCreate):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO complaints (
                description,
                department,
                category,
                ward,
                latitude,
                longitude,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                complaint.description,
                complaint.department,
                complaint.category,
                complaint.ward,
                complaint.latitude,
                complaint.longitude,
                complaint.created_at.isoformat()
            )
        )

        complaint_id = cursor.lastrowid
        connection.commit()

        cursor.execute(
            "SELECT * FROM complaints WHERE id = ?",
            (complaint_id,)
        )

        result = dict(cursor.fetchone())

        return result

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to save complaint"
        )

    finally:
        connection.close()



@router.get(
    "",
    response_model=list[ComplaintResponse]
)
def get_complaints(
    department: str | None = None,
    ward: str | None = None,
    complaint_status: str | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200)
):

    connection = get_connection()

    try:
        query = """
            SELECT
                id,
                description,
                department,
                category,
                ward,
                latitude,
                longitude,
                created_at,
                status
            FROM complaints
            WHERE 1=1
        """

        parameters = []

        if department:
            query += " AND department = ?"
            parameters.append(department)

        if ward:
            query += " AND ward = ?"
            parameters.append(ward)

        if complaint_status:
            query += " AND status = ?"
            parameters.append(complaint_status)

        query += " ORDER BY id DESC LIMIT ? OFFSET ?"
        parameters.extend([limit, skip])

        cursor = connection.cursor()
        cursor.execute(query, parameters)

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


@router.patch("/{complaint_id}/status")
def update_complaint_status(
    complaint_id: int,
    new_status: str
):
    allowed_statuses = {"open", "in_progress", "resolved"}

    if new_status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid status. Use open, in_progress, or resolved."
        )

    connection = get_connection()
    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT id FROM complaints WHERE id = ?",
            (complaint_id,)
        )

        if cursor.fetchone() is None:
            raise HTTPException(
                status_code=404,
                detail="Complaint not found"
            )

        cursor.execute(
            "UPDATE complaints SET status = ? WHERE id = ?",
            (new_status, complaint_id)
        )
        connection.commit()

        return {
            "message": "Complaint status updated",
            "complaint_id": complaint_id,
            "status": new_status
        }
    finally:
        connection.close()
@router.get("/analytics/summary")
def get_complaint_analytics():
    connection = get_connection()
    try:
        cursor = connection.cursor()

        cursor.execute("SELECT COUNT(*) FROM complaints")
        total = cursor.fetchone()[0]

        cursor.execute("""
            SELECT status, COUNT(*) AS count
            FROM complaints
            GROUP BY status
        """)
        status_counts = {
            row["status"]: row["count"]
            for row in cursor.fetchall()
        }

        cursor.execute("""
            SELECT department, COUNT(*) AS count
            FROM complaints
            GROUP BY department
        """)
        department_counts = {
            row["department"]: row["count"]
            for row in cursor.fetchall()
        }

        return {
            "total_complaints": total,
            "by_status": status_counts,
            "by_department": department_counts
        }
    finally:
        connection.close()