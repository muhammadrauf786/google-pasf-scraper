import sqlite3
import json

conn = sqlite3.connect('pasf_data.db')
c = conn.cursor()

# List all tables
c.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = c.fetchall()
print("Tables:", tables)

for table in tables:
    tname = table[0]
    c.execute(f"PRAGMA table_info({tname})")
    cols = c.fetchall()
    print(f"\nTable '{tname}' columns:", [col[1] for col in cols])
    c.execute(f"SELECT COUNT(*) FROM {tname}")
    count = c.fetchone()[0]
    print(f"  Row count: {count}")
    
    # Check if status column exists
    col_names = [col[1] for col in cols]
    if 'status' in col_names:
        c.execute(f"SELECT status, COUNT(*) FROM {tname} GROUP BY status")
        statuses = c.fetchall()
        print(f"  Status breakdown: {statuses}")

conn.close()

# Also check keywords_queue.json
with open('keywords_queue.json', 'r', encoding='utf-8') as f:
    queue = json.load(f)

print("\n--- Keywords Queue JSON ---")
if isinstance(queue, list):
    print(f"Total items in queue: {len(queue)}")
    # Check statuses
    from collections import Counter
    statuses = Counter()
    for item in queue:
        if isinstance(item, dict):
            status = item.get('status', 'unknown')
            statuses[status] += 1
    print(f"Status breakdown: {dict(statuses)}")
elif isinstance(queue, dict):
    print(f"Queue keys: {list(queue.keys())[:10]}")
