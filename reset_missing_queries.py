import json
import os

QUEUE_FILE = r"E:\PASF\keywords_queue.json"
DATA_FILES = [
    r"E:\PASF\pasf_data-3.json",
    r"E:\gpt_multi_worker\pasf_data.json",
    r"E:\gpt_multi_worker\pasf_data-2.json",
    r"E:\gpt_multi_worker\pasf_data-3.json"
]

def main():
    # 1. Load all unique successfully scraped queries
    scraped_queries = set()
    for filepath in DATA_FILES:
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for entry in data:
                        q = entry.get("query", "").strip().lower()
                        if q:
                            scraped_queries.add(q)
                print(f"Loaded records from {os.path.basename(filepath)}. Total unique queries collected so far: {len(scraped_queries)}")
            except Exception as e:
                print(f"Error loading {filepath}: {e}")
        else:
            print(f"File not found: {filepath}")

    if not scraped_queries:
        print("No scraped queries found! Please make sure at least one data file exists and contains queries.")
        return

    # 2. Load the queue file
    if not os.path.exists(QUEUE_FILE):
        print(f"Queue file not found at {QUEUE_FILE}!")
        return

    with open(QUEUE_FILE, 'r', encoding='utf-8') as f:
        queue = json.load(f)

    # 3. Identify and reset missing queries in queue
    reset_count = 0
    already_completed = 0
    other_status = 0

    for item in queue:
        kw = item.get("keyword", "").strip().lower()
        status = item.get("status", "pending")
        
        if kw in scraped_queries:
            # Keep as completed if data exists
            if status != "completed":
                item["status"] = "completed"
                already_completed += 1
        else:
            # Reset if data is missing
            if status == "completed":
                item["status"] = "pending"
                item["worker_id"] = None
                item["locked_at"] = None
                reset_count += 1
            else:
                other_status += 1

    # 4. Save updated queue file
    with open(QUEUE_FILE, 'w', encoding='utf-8') as f:
        json.dump(queue, f, indent=2, ensure_ascii=False)

    print(f"\nProcessing Complete:")
    print(f"- Total keywords in queue: {len(queue)}")
    print(f"- Queries with existing data kept as completed: {len(scraped_queries & {k.get('keyword', '').strip().lower() for k in queue})}")
    print(f"- Queries missing data that were reset to pending: {reset_count}")
    print(f"- Already pending/other status queries: {other_status}")

if __name__ == "__main__":
    main()
