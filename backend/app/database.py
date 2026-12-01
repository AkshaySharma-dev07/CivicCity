
import sqlite3
from pathlib import Path


# Project directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Database location
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "civiccity.db"


def get_connection():
    """Create and return a SQLite database connection."""

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():
    """Create all CivicCity database tables."""

    with get_connection() as connection:

        connection.executescript("""

        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            department TEXT NOT NULL,
            category TEXT,
            ward TEXT,
            latitude REAL,
            longitude REAL,
            created_at TEXT NOT NULL,
            status TEXT DEFAULT 'open',
            source TEXT DEFAULT 'demo',
            inserted_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            department TEXT NOT NULL,
            severity TEXT DEFAULT 'medium',
            status TEXT DEFAULT 'detected',
            first_detected_at TEXT NOT NULL,
            last_detected_at TEXT,
            recurrence_count INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS incident_complaints (
            incident_id INTEGER NOT NULL,
            complaint_id INTEGER NOT NULL,
            similarity_score REAL,
            PRIMARY KEY (incident_id, complaint_id),
            FOREIGN KEY (incident_id) REFERENCES incidents(id),
            FOREIGN KEY (complaint_id) REFERENCES complaints(id)
        );

        CREATE TABLE IF NOT EXISTS root_cause_hypotheses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            incident_id INTEGER NOT NULL,
            hypothesis TEXT NOT NULL,
            evidence_json TEXT,
            confidence_score REAL,
            verification_status TEXT DEFAULT 'unverified',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (incident_id) REFERENCES incidents(id)
        );

        CREATE TABLE IF NOT EXISTS interventions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            incident_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            responsible_department TEXT NOT NULL,
            status TEXT DEFAULT 'planned',
            assigned_at TEXT DEFAULT CURRENT_TIMESTAMP,
            due_at TEXT,
            completed_at TEXT,
            outcome TEXT,
            FOREIGN KEY (incident_id) REFERENCES incidents(id)
        );

        CREATE TABLE IF NOT EXISTS incident_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            incident_id INTEGER NOT NULL,
            baseline_count INTEGER DEFAULT 0,
            followup_count INTEGER DEFAULT 0,
            recurrence_rate REAL,
            measured_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (incident_id) REFERENCES incidents(id)
        );

        """)


if __name__ == "__main__":
    initialize_database()
    print("CivicCity database initialized successfully.")
    print(f"Database location: {DB_PATH}")
