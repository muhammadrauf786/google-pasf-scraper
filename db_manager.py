import sqlite3
import json
import os

DB_PATH = r"E:\PASF\pasf_data.db"

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scraped_data (
            query TEXT PRIMARY KEY,
            timestamp TEXT,
            pasf TEXT,
            paa TEXT,
            aio TEXT,
            worker_id TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_query(query, timestamp, pasf, paa, aio, worker_id):
    """
    Saves or updates a scraped query in the database.
    pasf, paa, aio can be passed as Python lists/dicts or as JSON strings.
    """
    # Normalize inputs to JSON strings
    pasf_str = json.dumps(pasf, ensure_ascii=False) if not isinstance(pasf, str) else pasf
    paa_str = json.dumps(paa, ensure_ascii=False) if not isinstance(paa, str) else paa
    aio_str = json.dumps(aio, ensure_ascii=False) if not isinstance(aio, str) else aio

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT OR REPLACE INTO scraped_data (query, timestamp, pasf, paa, aio, worker_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (query, timestamp, pasf_str, paa_str, aio_str, worker_id))
        conn.commit()
        return True
    except Exception as e:
        print(f"Database save error: {e}")
        return False
    finally:
        conn.close()

def get_all_queries():
    """
    Retrieves all queries from the database as a list of dictionaries.
    Automatically parses the JSON fields.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT query, timestamp, pasf, paa, aio, worker_id FROM scraped_data")
    rows = cursor.fetchall()
    conn.close()

    results = []
    for row in rows:
        try:
            pasf = json.loads(row['pasf'])
        except Exception:
            pasf = row['pasf']
            
        try:
            paa = json.loads(row['paa'])
        except Exception:
            paa = row['paa']
            
        try:
            aio = json.loads(row['aio'])
        except Exception:
            aio = row['aio']

        results.append({
            "query": row['query'],
            "timestamp": row['timestamp'],
            "pasf": pasf,
            "paa": paa,
            "aio": aio,
            "worker_id": row['worker_id']
        })
    return results

def get_query_count():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM scraped_data")
    count = cursor.fetchone()[0]
    conn.close()
    return count
