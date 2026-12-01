
import sqlite3

from backend.app.database import DB_PATH, initialize_database


def test_complaint_insertion_and_retrieval():
    # Ensure database tables exist
    initialize_database()

    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.cursor()

        # Insert a sample complaint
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
                "Water supply has been interrupted for three days",
                "Water",
                "Water Supply",
                "Ward 12",
                23.2599,
                77.4126,
                "2026-11-29T10:00:00"
            )
        )

        complaint_id = cursor.lastrowid
        connection.commit()

        # Retrieve the inserted complaint
        cursor.execute(
            "SELECT * FROM complaints WHERE id = ?",
            (complaint_id,)
        )

        complaint = cursor.fetchone()

        assert complaint is not None
        assert complaint[1] == "Water supply has been interrupted for three days"
        assert complaint[2] == "Water"

        print("Complaint inserted and retrieved successfully.")

    finally:
        # Close the database connection
        connection.close()


if __name__ == "__main__":
    test_complaint_insertion_and_retrieval()
