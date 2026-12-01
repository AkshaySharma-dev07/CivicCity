
import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

random.seed(42)

OUTPUT = Path(__file__).resolve().parents[2] / "data" / "synthetic_complaints.csv"

DEPARTMENTS = {
    "Water": {
        "count": 300,
        "category": "Water Supply",
        "complaints": [
            "Water supply stopped in {ward}",
            "No water coming from taps in {ward}",
            "Residents have not received water for days in {ward}",
            "Low water pressure reported in {ward}",
        ],
    },
    "Sanitation": {
        "count": 200,
        "category": "Waste Collection",
        "complaints": [
            "Garbage has not been collected in {ward}",
            "Waste is piling up near homes in {ward}",
            "Overflowing garbage bins reported in {ward}",
            "Uncollected rubbish causing problems in {ward}",
        ],
    },
    "Roads": {
        "count": 180,
        "category": "Road Damage",
        "complaints": [
            "Large potholes reported on roads in {ward}",
            "Road surface is badly damaged in {ward}",
            "Residents report dangerous potholes in {ward}",
            "Road has deteriorated near {ward}",
        ],
    },
    "Electricity": {
        "count": 170,
        "category": "Power Supply",
        "complaints": [
            "Frequent power cuts in {ward}",
            "Electricity supply interrupted in {ward}",
            "Residents facing repeated outages in {ward}",
            "Power has been unavailable for hours in {ward}",
        ],
    },
    "Drainage": {
        "count": 150,
        "category": "Drainage",
        "complaints": [
            "Drain water overflowing in {ward}",
            "Blocked drainage causing waterlogging in {ward}",
            "Sewage water collecting on streets in {ward}",
            "Residents report clogged drains in {ward}",
        ],
    },
}

WARDS = {
    "Ward 12": (23.2599, 77.4126),
    "Ward 15": (23.2450, 77.4050),
    "Ward 20": (23.2700, 77.4300),
    "Ward 25": (23.2350, 77.4200),
    "Ward 30": (23.2800, 77.3900),
}

rows = []
record_id = 1

for department, config in DEPARTMENTS.items():
    incident_count = 4
    base_count = config["count"] // incident_count
    remainder = config["count"] % incident_count

    for incident_number in range(1, incident_count + 1):
        incident_id = f"{department.upper()}-{incident_number}"
        ward = random.choice(list(WARDS))
        base_lat, base_lon = WARDS[ward]

        count = base_count + (1 if incident_number <= remainder else 0)

        for _ in range(count):
            template = random.choice(config["complaints"])
            description = template.format(ward=ward)

            # Small location variation around the incident area.
            latitude = round(base_lat + random.uniform(-0.002, 0.002), 6)
            longitude = round(base_lon + random.uniform(-0.002, 0.002), 6)

            created_at = datetime(
                2026, 11, 1, tzinfo=timezone.utc
            ) + timedelta(
                days=random.randint(0, 28),
                hours=random.randint(0, 23)
            )

            rows.append({
                "id": record_id,
                "description": description,
                "department": department,
                "category": config["category"],
                "ward": ward,
                "latitude": latitude,
                "longitude": longitude,
                "created_at": created_at.isoformat(),
                "status": random.choice(
                    ["open", "open", "in_progress", "resolved"]
                ),
                "source": "synthetic",
                "synthetic_incident_id": incident_id,
            })
            record_id += 1

random.shuffle(rows)

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(f"Generated {len(rows)} synthetic complaints.")
print(f"Saved to: {OUTPUT}")
