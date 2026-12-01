
from itertools import combinations
from backend.app.database import get_connection
from backend.app.ai_engine import cluster_complaints

connection = get_connection()
rows = connection.execute("""
    SELECT id, description, department, latitude, longitude,
           synthetic_incident_id
    FROM complaints
    WHERE source = 'synthetic'
""").fetchall()
connection.close()

complaints = [dict(row) for row in rows]
clusters = cluster_complaints(complaints)

true_positive = false_positive = false_negative = 0

for cluster in clusters:
    for a, b in combinations(cluster, 2):
        if a["synthetic_incident_id"] == b["synthetic_incident_id"]:
            true_positive += 1
        else:
            false_positive += 1

for a, b in combinations(complaints, 2):
    same_truth = (
        a["synthetic_incident_id"] == b["synthetic_incident_id"]
    )
    if same_truth:
        same_cluster = any(
            a in cluster and b in cluster for cluster in clusters
        )
        if not same_cluster:
            false_negative += 1

precision = true_positive / max(1, true_positive + false_positive)
recall = true_positive / max(1, true_positive + false_negative)
f1 = 2 * precision * recall / max(1e-9, precision + recall)

print("Ground-truth incidents:", len(set(
    c["synthetic_incident_id"] for c in complaints
)))
print("Predicted clusters:", len(clusters))
print(f"Precision: {precision:.3f}")
print(f"Recall: {recall:.3f}")
print(f"F1 score: {f1:.3f}")
