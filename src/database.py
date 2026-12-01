
import sqlite3
from pathlib import Path

DB_PATH = "data/security.db"


def create_database():

    Path("data").mkdir(exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS frames (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            video_id TEXT,
            frame_number INTEGER,
            timestamp REAL,
            image_path TEXT,
            description TEXT,
            detected_objects TEXT
        )
    """)

    cursor.execute("PRAGMA table_info(frames)")
    columns = [column[1] for column in cursor.fetchall()]

    if "video_id" not in columns:
        cursor.execute(
            "ALTER TABLE frames ADD COLUMN video_id TEXT"
        )

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            video_id TEXT,
            frame_id INTEGER,
            timestamp REAL,
            alert_type TEXT,
            message TEXT,
            severity TEXT,
            FOREIGN KEY (frame_id) REFERENCES frames(id)
        )
    """)

    conn.commit()
    conn.close()

    print("Database ready!")


def insert_frame(
    frame_number,
    timestamp,
    image_path,
    description,
    detected_objects,
    video_id=None
):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO frames
        (video_id, frame_number, timestamp, image_path,
         description, detected_objects)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        video_id,
        frame_number,
        timestamp,
        image_path,
        description,
        detected_objects
    ))

    frame_id = cursor.lastrowid

    conn.commit()
    conn.close()

    print("Frame saved to database!")

    return frame_id


def insert_alert(
    video_id,
    frame_id,
    timestamp,
    alert_type,
    message,
    severity
):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO alerts
        (video_id, frame_id, timestamp, alert_type, message, severity)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        video_id,
        frame_id,
        timestamp,
        alert_type,
        message,
        severity
    ))

    conn.commit()
    conn.close()

    print("Security alert saved!")


def get_all_frames():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM frames ORDER BY id")

    rows = cursor.fetchall()
    conn.close()

    return rows


def search_frames(object_name=None, start_time=None, end_time=None):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    query = """
    SELECT id, frame_number, timestamp, image_path,
           description, detected_objects, video_id
    FROM frames
    WHERE 1=1
    """

    params = []

    if object_name:
        query += " AND LOWER(detected_objects) LIKE ?"
        params.append(f"%{object_name.lower()}%")

    if start_time is not None:
        query += " AND timestamp >= ?"
        params.append(start_time)

    if end_time is not None:
        query += " AND timestamp <= ?"
        params.append(end_time)

    query += " ORDER BY timestamp ASC"

    cursor.execute(query, params)
    rows = cursor.fetchall()

    conn.close()
    return rows


def get_all_alerts():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM alerts ORDER BY id")

    rows = cursor.fetchall()
    conn.close()

    return rows


if __name__ == "__main__":

    create_database()

    print("\n--- FRAMES ---")
    for frame in get_all_frames():
        print(frame)

    print("\n--- ALERTS ---")
    for alert in get_all_alerts():
        print(alert)
