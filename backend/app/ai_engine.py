
import re
from collections import defaultdict
from math import radians, sin, cos, sqrt, atan2

def normalize(text):
    return set(re.findall(r"[a-z]+", text.lower()))

def text_similarity(a, b):
    words_a = normalize(a)
    words_b = normalize(b)

    if not words_a or not words_b:
        return 0.0

    return len(words_a & words_b) / len(words_a | words_b)

def distance_meters(lat1, lon1, lat2, lon2):
    radius = 6371000

    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)

    a = (
        sin(dlat / 2) ** 2
        + cos(radians(lat1)) * cos(radians(lat2))
        * sin(dlon / 2) ** 2
    )

    return radius * 2 * atan2(sqrt(a), sqrt(1 - a))

def cluster_complaints(complaints, similarity_threshold=0.20,
                       distance_threshold=500):
    groups = defaultdict(list)

    for complaint in complaints:
        groups[complaint["department"]].append(complaint)

    clusters = []

    for department, items in groups.items():
        department_clusters = []

        for item in items:
            assigned = False

            for cluster in department_clusters:
                representative = cluster[0]

                text_score = text_similarity(
                    item["description"],
                    representative["description"]
                )

                geo_score = 0.0
                if (
                    item["latitude"] is not None
                    and item["longitude"] is not None
                    and representative["latitude"] is not None
                    and representative["longitude"] is not None
                ):
                    distance = distance_meters(
                        item["latitude"], item["longitude"],
                        representative["latitude"],
                        representative["longitude"]
                    )
                    geo_score = distance <= distance_threshold

                if text_score >= similarity_threshold and geo_score:
                    cluster.append(item)
                    assigned = True
                    break

            if not assigned:
                department_clusters.append([item])

        clusters.extend(department_clusters)

    return clusters
