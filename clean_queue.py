import json

with open('keywords_queue.json', 'r', encoding='utf-8') as f:
    queue = json.load(f)

before = len(queue)

# Keep only completed
queue = [item for item in queue if item.get('status') == 'completed']

after = len(queue)

with open('keywords_queue.json', 'w', encoding='utf-8') as f:
    json.dump(queue, f, ensure_ascii=False, indent=2)

print(f"Before: {before}")
print(f"After:  {after}")
print(f"Deleted: {before - after} items (pending + in_progress)")
