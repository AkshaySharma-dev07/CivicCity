from fastapi import APIRouter
from backend.app.database import get_connection
from backend.app.ai_engine import cluster_complaints

router = APIRouter(prefix="/analysis", tags=["AI Analysis"])

@router.get("/clusters")
def get_clusters():
    connection = get_connection()
    try:
        rows = connection.execute("""
            SELECT id, description, department, latitude, longitude
            FROM complaints
            WHERE source = 'synthetic'
        """).fetchall()

        complaints = [dict(row) for row in rows]
        clusters = cluster_complaints(complaints)

        return {
            "complaints_analyzed": len(complaints),
            "clusters_detected": len(clusters),
            "clusters": [
                {
                    "cluster_id": index + 1,
                    "department": cluster[0]["department"],
                    "complaint_count": len(cluster),
                    "complaint_ids": [item["id"] for item in cluster]
                }
                for index, cluster in enumerate(clusters)
            ]
        }
    finally:
        connection.close()