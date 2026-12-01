from fastapi import APIRouter
from backend.app.database import get_connection
from backend.app.recurrence import detect_recurrence

router = APIRouter(prefix="/recurrence", tags=["Recurrence"])

@router.get("/{department}")
def get_recurrence(department: str):
    connection = get_connection()
    try:
        rows = connection.execute("""
            SELECT ward, description, created_at
            FROM complaints
            WHERE department = ? AND source = 'synthetic'
        """, (department,)).fetchall()

        return detect_recurrence([dict(row) for row in rows])
    finally:
        connection.close()