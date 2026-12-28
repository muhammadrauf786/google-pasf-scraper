import sqlite3
import json

# Load all queries from DB
conn = sqlite3.connect('pasf_data.db')
c = conn.cursor()
c.execute("SELECT LOWER(TRIM(query)) FROM scraped_data")
db_queries = set(row[0] for row in c.fetchall())
conn.close()
print(f"Total DB queries: {len(db_queries)}")

# Load posts JSON
with open('nextmovers_posts.json', 'r', encoding='utf-8') as f:
    posts = json.load(f)
print(f"Total posts in JSON: {len(posts)}")

# Match: slug (hyphens -> spaces) vs DB query
matched = []
not_matched = []

for post in posts:
    slug = post.get('slug', '').strip().lower()
    slug_as_query = slug.replace('-', ' ')
    
    if slug_as_query in db_queries:
        matched.append(post)
    else:
        not_matched.append(post)

print(f"\nMatched (already in DB):  {len(matched)}")
print(f"Not matched (not in DB):  {len(not_matched)}")

# Show a few matched examples
print("\nSample matched posts:")
for p in matched[:5]:
    print(f"  slug: {p['slug']}")

# Save: remove matched (duplicates) from JSON, keep only unmatched
with open('nextmovers_posts.json', 'w', encoding='utf-8') as f:
    json.dump(not_matched, f, ensure_ascii=False, indent=2)

print(f"\nDone! Duplicates removed: {len(matched)}")
print(f"Remaining posts saved: {len(not_matched)}")
