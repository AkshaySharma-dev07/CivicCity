
def analyze_root_cause(complaints):
    if not complaints:
        return {"message": "No complaints available"}

    department = complaints[0]["department"]

    patterns = {
        "Water": {
            "hypothesis": "Possible recurring water distribution failure",
            "evidence": [
                "Repeated water supply complaints",
                "Multiple reports from the same area"
            ],
            "recommended_action": "Inspect pipelines, valves and distribution schedules"
        },
        "Sanitation": {
            "hypothesis": "Possible waste collection or scheduling failure",
            "evidence": [
                "Repeated garbage collection complaints",
                "Reports from nearby locations"
            ],
            "recommended_action": "Audit collection routes and pickup schedules"
        },
        "Roads": {
            "hypothesis": "Possible recurring road infrastructure damage",
            "evidence": [
                "Multiple pothole and road damage reports"
            ],
            "recommended_action": "Inspect road conditions and investigate underlying drainage issues"
        },
        "Electricity": {
            "hypothesis": "Possible recurring power distribution issue",
            "evidence": [
                "Repeated electricity interruption reports"
            ],
            "recommended_action": "Inspect local distribution equipment and outage records"
        },
        "Drainage": {
            "hypothesis": "Possible recurring drainage blockage",
            "evidence": [
                "Repeated waterlogging and blocked drain reports"
            ],
            "recommended_action": "Inspect drains and schedule preventive cleaning"
        }
    }

    result = patterns.get(department)

    if result is None:
        return {"message": "No root-cause pattern available"}

    return {
        "department": department,
        "complaint_count": len(complaints),
        "hypothesis": result["hypothesis"],
        "evidence": result["evidence"],
        "recommended_action": result["recommended_action"],
        "verification_status": "unverified"
    }
