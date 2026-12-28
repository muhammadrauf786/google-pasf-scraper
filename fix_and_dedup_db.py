import os
import sqlite3
import json
import requests
from requests.auth import HTTPBasicAuth

DOMAIN   = os.environ.get("PASF_DOMAIN", "example.com")
USERNAME = os.environ.get("PASF_USERNAME", "")
PASSWORD = os.environ.get("PASF_PASSWORD", "")

# Step 1: Re-fetch ALL posts fresh to restore JSON to original 2190
BASE_URL = f"https://{DOMAIN}/wp-json/wp/v2/posts"
auth = HTTPBasicAuth(USERNAME, PASSWORD)

params = {
    "status":   "publish",
    "per_page": 100,
    "page":     1,
    "_fields":  "id,slug,link,title,date,modified,yoast_head_json",
}

all_posts = []
page = 1
print("Step 1: Restoring full posts JSON...")

while True:
    params["page"] = page
    response = requests.get(BASE_URL, params=params, auth=auth, timeout=30)
    if response.status_code == 400 or not response.json():
        break
    if response.status_code != 200:
        print(f"Error {response.status_code}")
        break

    posts = response.json()
    for p in posts:
        yoast = p.get("yoast_head_json", {}) or {}
        record = {
            "id":            p.get("id"),
            "url":           p.get("link"),
            "slug":          p.get("slug"),
            "title":         p.get("title", {}).get("rendered", ""),
            "date":          p.get("date"),
            "modified":      p.get("modified"),
            "yoast_title":   yoast.get("title", ""),
            "yoast_desc":    yoast.get("description", ""),
            "yoast_focuskw": "",
            "canonical_url": yoast.get("canonical", ""),
            "og_title":      yoast.get("og_title", ""),
            "og_description":yoast.get("og_description", ""),
            "robots":        yoast.get("robots", {}),
        }
        all_posts.append(record)

    total_pages = int(response.headers.get("X-WP-TotalPages", 1))
    print(f"  Page {page}/{total_pages} — total: {len(all_posts)}")
    if page >= total_pages:
        break
    page += 1

# Save restored JSON
with open('nextmovers_posts.json', 'w', encoding='utf-8') as f:
    json.dump(all_posts, f, ensure_ascii=False, indent=2)

print(f"JSON restored: {len(all_posts)} posts saved.")

# Step 2: Build set of all post slugs (slug → query format)
post_slugs_as_queries = set()
for p in all_posts:
    slug = p.get('slug', '').strip().lower()
    post_slugs_as_queries.add(slug.replace('-', ' '))

print(f"\nStep 2: Matching DB rows with {len(post_slugs_as_queries)} post slugs...")

# Step 3: Delete from DB where query matches any post slug
conn = sqlite3.connect('pasf_data.db')
c = conn.cursor()

c.execute("SELECT COUNT(*) FROM scraped_data")
before_count = c.fetchone()[0]

# Find matching queries in DB
c.execute("SELECT query FROM scraped_data")
all_db_queries = c.fetchall()

to_delete = []
for (query,) in all_db_queries:
    normalized = query.strip().lower()
    if normalized in post_slugs_as_queries:
        to_delete.append(query)

print(f"Matched queries to delete: {len(to_delete)}")
for q in to_delete:
    print(f"  → {q}")

# Delete matched rows
if to_delete:
    placeholders = ','.join(['?' for _ in to_delete])
    c.execute(f"DELETE FROM scraped_data WHERE query IN ({placeholders})", to_delete)
    conn.commit()

c.execute("SELECT COUNT(*) FROM scraped_data")
after_count = c.fetchone()[0]
conn.close()

print(f"\nDB before: {before_count}")
print(f"DB after:  {after_count}")
print(f"Deleted:   {before_count - after_count} rows")
print("\nDone!")
