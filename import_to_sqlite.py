import json
import os
import sys

# Ensure db_manager can be imported
sys.path.append(r"E:\PASF")
import db_manager

DATA_FILES = [
    r"E:\PASF\pasf_data-3.json",
    r"E:\gpt_multi_worker\pasf_data.json",
    r"E:\gpt_multi_worker\pasf_data-2.json",
    r"E:\gpt_multi_worker\pasf_data-3.json"
]

def main():
    # Initialize the database
    db_manager.init_db()
    
    total_imported = 0
    total_skipped = 0

    print("Starting import of existing JSON files into SQLite database...\n")

    for filepath in DATA_FILES:
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                print(f"Reading {filepath} ({len(data)} entries)...")
                file_imported = 0
                
                for entry in data:
                    query = entry.get("query", "").strip()
                    if not query:
                        continue
                    
                    timestamp = entry.get("timestamp", "")
                    pasf = entry.get("pasf", [])
                    paa = entry.get("paa", [])
                    aio = entry.get("aio", {})
                    worker_id = entry.get("worker_id", "imported")
                    
                    success = db_manager.save_query(
                        query=query,
                        timestamp=timestamp,
                        pasf=pasf,
                        paa=paa,
                        aio=aio,
                        worker_id=worker_id
                    )
                    
                    if success:
                        file_imported += 1
                        total_imported += 1
                    else:
                        total_skipped += 1
                        
                print(f"-> Successfully imported {file_imported} records from {os.path.basename(filepath)}.")
            except Exception as e:
                print(f"Error processing file {filepath}: {e}")
        else:
            print(f"File not found: {filepath}")

    print("\nImport completed:")
    print(f"- Total records successfully imported/updated in DB: {total_imported}")
    print(f"- Total records skipped/failed: {total_skipped}")
    print(f"- Final unique query count in DB: {db_manager.get_query_count()}")

if __name__ == "__main__":
    main()
