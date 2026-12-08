
import sqlite3
from pathlib import Path

DB_NAME = Path(__file__).with_name("learner.db")

def connect():
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row
    return connection

def create_table():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS learners (
                learner_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                programme TEXT NOT NULL,
                quiz_mark INTEGER NOT NULL CHECK(quiz_mark BETWEEN 0 AND 100),
                learner_type TEXT NOT NULL CHECK(learner_type IN ('Standard','Funded')),
                registration_date TEXT NOT NULL
            )
        """)

def insert_record(record):
    with connect() as conn:
        conn.execute("""INSERT INTO learners
            (learner_id,name,programme,quiz_mark,learner_type,registration_date)
            VALUES (?,?,?,?,?,?)""",
            (record["learner_id"], record["name"], record["programme"],
             record["quiz_mark"], record["learner_type"], record["registration_date"]))

def import_records(records):
    create_table()
    inserted = 0
    with connect() as conn:
        for r in records:
            cur = conn.execute("""INSERT OR IGNORE INTO learners
                (learner_id,name,programme,quiz_mark,learner_type,registration_date)
                VALUES (?,?,?,?,?,?)""",
                (r["learner_id"], r["name"], r["programme"], r["quiz_mark"],
                 r["learner_type"], r["registration_date"]))
            inserted += cur.rowcount
    return inserted

def select_records():
    with connect() as conn:
        return [dict(row) for row in conn.execute(
            "SELECT * FROM learners ORDER BY learner_id").fetchall()]

def find_record(learner_id):
    with connect() as conn:
        row = conn.execute("SELECT * FROM learners WHERE learner_id=?",
                           (str(learner_id),)).fetchone()
        return dict(row) if row else None

def update_mark(learner_id, new_mark):
    with connect() as conn:
        cur = conn.execute("UPDATE learners SET quiz_mark=? WHERE learner_id=?",
                           (int(new_mark), str(learner_id)))
        return cur.rowcount

def delete_record(learner_id):
    with connect() as conn:
        cur = conn.execute("DELETE FROM learners WHERE learner_id=?", (str(learner_id),))
        return cur.rowcount

def demonstrate_rollback():
    conn = connect()
    try:
        conn.execute("BEGIN")
        conn.execute("""INSERT INTO learners
            (learner_id,name,programme,quiz_mark,learner_type,registration_date)
            VALUES (?,?,?,?,?,?)""",
            ("ROLLBACK_TEST", "Test", "Test", 150, "Standard", "2026-01-01"))
        conn.commit()
    except sqlite3.Error:
        conn.rollback()
        return True
    finally:
        conn.close()
    return False
