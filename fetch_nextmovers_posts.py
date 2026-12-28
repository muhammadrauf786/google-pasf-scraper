import os
import requests
import json
from requests.auth import HTTPBasicAuth

DOMAIN   = os.environ.get("PASF_DOMAIN", "example.com")
USERNAME = os.environ.get("PASF_USERNAME", "")
PASSWORD = os.environ.get("PASF_PASSWORD", "")
OUTPUT   = "nextmovers_posts.json"

BASE_URL = f"https://{DOMAIN}/wp-json/wp/v2/posts"

auth = HTTPBasicAuth(USERNAME, PASSWORD)

# Yoast fields we want
YOAST_FIELDS = [
    "yoast_head_json",   # full parsed Yoast JSON block
]

params = {
    "status":   "publish",
    "per_page": 100,
    "page":     1,
    "_fields":  "id,slug,link,title,date,modified,yoast_head_json",
}

all_posts = []
page = 1

print(f"Fetching posts from {DOMAIN} ...")

while True:
    params["page"] = page
    response = requests.get(BASE_URL, params=params, auth=auth, timeout=30)

    if response.status_code == 400:
        # No more pages
        break
    if response.status_code != 200:
        print(f"Error {response.status_code}: {response.text}")
        break

    posts = response.json()
    if not posts:
        break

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
            "yoast_focuskw": yoast.get("schema", {}).get("@graph", [{}])[0].get("name", "") if yoast.get("schema") else "",
            "canonical_url": yoast.get("canonical", ""),
            "og_title":      yoast.get("og_title", ""),
            "og_description":yoast.get("og_description", ""),
            "robots":        yoast.get("robots", {}),
        }
        all_posts.append(record)

    total_pages = int(response.headers.get("X-WP-TotalPages", 1))
    print(f"  Page {page}/{total_pages} — fetched {len(posts)} posts (total so far: {len(all_posts)})")

    if page >= total_pages:
        break
    page += 1

# Save to JSON
with open(OUTPUT, "w", encoding="utf-8") as f:
    json.dump(all_posts, f, ensure_ascii=False, indent=2)

print(f"\nDone! Total posts saved: {len(all_posts)}")
print(f"Output file: {OUTPUT}")
