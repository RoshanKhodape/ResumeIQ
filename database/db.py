
import os
import sqlite3
import json


# =====================================
# DATABASE CONFIGURATION
# =====================================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

DB_PATH = os.path.join(
    BASE_DIR,
    "resumeiq.db"
)


# =====================================
# DATABASE CONNECTION
# =====================================

def connect():

    conn = sqlite3.connect(
        DB_PATH,
        timeout=30
    )

    conn.row_factory = sqlite3.Row

    return conn


# =====================================
# DATABASE INITIALIZATION
# =====================================

def init_db():

    with connect() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS analyses (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                filename TEXT NOT NULL,

                overall_score INTEGER NOT NULL,

                details TEXT NOT NULL,

                created_at TIMESTAMP
                DEFAULT CURRENT_TIMESTAMP

            )
        """)

        conn.commit()


# =====================================
# SAVE ANALYSIS
# =====================================

def save_analysis(filename, result):

    details = json.dumps(
        result,
        ensure_ascii=False
    )

    with connect() as conn:

        cursor = conn.execute("""

            INSERT INTO analyses
            (
                filename,
                overall_score,
                details
            )

            VALUES (?, ?, ?)

        """, (
            filename,
            result["overall_score"],
            details
        ))

        analysis_id = cursor.lastrowid

        conn.commit()

        return analysis_id


# =====================================
# GET ANALYSIS HISTORY
# =====================================

def get_history():

    with connect() as conn:

        rows = conn.execute("""

            SELECT
                id,
                filename,
                overall_score,
                created_at

            FROM analyses

            ORDER BY id DESC

            LIMIT 100

        """).fetchall()

        return [
            dict(row)
            for row in rows
        ]


# =====================================
# GET SINGLE ANALYSIS
# =====================================

def get_analysis(analysis_id):

    with connect() as conn:

        row = conn.execute("""

            SELECT
                id,
                filename,
                overall_score,
                details,
                created_at

            FROM analyses

            WHERE id = ?

        """, (analysis_id,)).fetchone()

        if row is None:

            return None

        return dict(row)


# =====================================
# DELETE ANALYSIS
# =====================================

def delete_analysis(analysis_id):

    with connect() as conn:

        cursor = conn.execute("""

            DELETE FROM analyses

            WHERE id = ?

        """, (analysis_id,))

        conn.commit()

        return cursor.rowcount > 0


# =====================================
# DATABASE STATISTICS
# =====================================

def get_statistics():

    with connect() as conn:

        row = conn.execute("""

            SELECT

                COUNT(*) AS total_analyses,

                ROUND(AVG(overall_score), 2)
                AS average_score,

                MAX(overall_score)
                AS highest_score

            FROM analyses

        """).fetchone()

        return dict(row)
