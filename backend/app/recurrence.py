from collections import Counter

def detect_recurrence(complaints):
    if not complaints:
        return {"recurring": False, "count": 0}

    ward_counts = Counter(
        c["ward"] for c in complaints if c["ward"]
    )

    hotspots = [
        {"ward": ward, "complaints": count}
        for ward, count in ward_counts.most_common()
        if count >= 5
    ]

    return {
        "recurring": bool(hotspots),
        "total_complaints": len(complaints),
        "affected_wards": len(ward_counts),
        "hotspots": hotspots
    }