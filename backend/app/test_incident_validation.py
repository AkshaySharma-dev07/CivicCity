from backend.app.incidents import register_incident

# These IDs previously contained two different synthetic groups.
try:
    result = register_incident(
        "Mixed incident test",
        "Water",
        [5, 8, 9, 10, 18]
    )
    print("UNEXPECTED SUCCESS:", result)

except ValueError as error:
    print("EXPECTED REJECTION:", error)


# These four belong to the same synthetic group.
result = register_incident(
    "Ward 12 water pressure issue",
    "Water",
    [5, 8, 9, 18]
)

print("VALID INCIDENT:", result)