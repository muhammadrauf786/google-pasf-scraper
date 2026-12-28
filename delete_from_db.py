import sqlite3
import json

# Load posts JSON
with open('nextmovers_posts.json', 'r', encoding='utf-8') as f:
    all_posts = json.load(f)

print(f"Total posts in JSON: {len(all_posts)}")

# Build set of post slugs as queries
post_slugs_as_queries = set()
for p in all_posts:
    slug = p.get('slug', '').strip().lower()
    post_slugs_as_queries.add(slug.replace('-', ' '))

print(f"Matching against {len(post_slugs_as_queries)} post slugs...")

# Connect to DB
conn = sqlite3.connect('pasf_data.db')
c = conn.cursor()

c.execute("SELECT COUNT(*) FROM scraped_data")
before_count = c.fetchone()[0]
print(f"DB rows before: {before_count}")

# Find matching queries
c.execute("SELECT query FROM scraped_data")
all_db_queries = c.fetchall()

to_delete = []
for (query,) in all_db_queries:
    normalized = query.strip().lower()
    if normalized in post_slugs_as_queries:
        to_delete.append(query)

print(f"Matched rows to delete: {len(to_delete)}")
for q in to_delete:
    print(f"  - {q}")

# Delete
if to_delete:
    placeholders = ','.join(['?' for _ in to_delete])
    c.execute(f"DELETE FROM scraped_data WHERE query IN ({placeholders})", to_delete)
    conn.commit()

c.execute("SELECT COUNT(*) FROM scraped_data")
after_count = c.fetchone()[0]
conn.close()

print(f"\nDB rows before: {before_count}")
print(f"DB rows after:  {after_count}")
print(f"Deleted:        {before_count - after_count} rows")
print("Done!")
