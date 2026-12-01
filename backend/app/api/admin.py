
import os
import secrets

from fastapi import APIRouter, Header, HTTPException
from backend.app.database import get_connection

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.post("/seed-demo")
def seed_demo(
    rows: list[dict],
    x_seed_token: str = Header(default="")
):
    expected = os.getenv("SEED_TOKEN")

    if not expected or not secrets.compare_digest(x_seed_token, expected):
        raise HTTPException(status_code=403, detail="Forbidden")

    if not rows or len(rows) > 1500:
        raise HTTPException(
            status_code=400,
            detail="Provide between 1 and 1500 complaint records"
        )

    required = {
        "description", "department", "category", "ward",
        "latitude", "longitude", "created_at", "status"
    }

    normalized = []

    try:
        for row in rows:
            if not required.issubset(row):
                raise ValueError("A complaint is missing required fields")

            normalized.append((
                str(row["description"]),
                str(row["department"]),
                str(row["category"]),
                str(row["ward"]),
                float(row["latitude"]),
                float(row["longitude"]),
                str(row["created_at"]),
                str(row["status"]),
                "synthetic"
            ))
    except (TypeError, ValueError, KeyError):
        raise HTTPException(
            status_code=400,
            detail="Invalid complaint data"
        )

    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT COUNT(*) FROM complaints WHERE source = 'synthetic'"
        )
        existing = cursor.fetchone()[0]

        if existing:
            return {
                "message": "Synthetic data already exists",
                "existing": existing,
                "imported": 0
            }

        cursor.executemany(
            """
            INSERT INTO complaints (
                description, department, category, ward,
                latitude, longitude, created_at, status, source
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            normalized
        )

        connection.commit()

        return {
            "message": "Synthetic data imported successfully",
            "imported": len(normalized)
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
