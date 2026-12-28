import sqlite3

conn = sqlite3.connect('pasf_data.db')
c = conn.cursor()

# Sample queries to understand format
c.execute("SELECT query FROM scraped_data LIMIT 10")
rows = c.fetchall()
print("Sample queries from DB:")
for r in rows:
    print(" ", r[0])

# Total count
c.execute("SELECT COUNT(*) FROM scraped_data")
print(f"\nTotal rows: {c.fetchone()[0]}")

conn.close()
