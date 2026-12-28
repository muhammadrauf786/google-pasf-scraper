from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os
import time
import logging

import threading
import sys
sys.path.append(r"E:\PASF")
import db_manager

app = Flask(__name__)
CORS(app)

# Silence default Flask logging
logging.getLogger("werkzeug").setLevel(logging.WARNING)

# File lock for thread safety (Reentrant Lock to prevent deadlocks)
file_lock = threading.RLock()

PORT = 5002
QUEUE_FILE = "E:/PASF/keywords_queue.json"
DATA_FILE = "E:/PASF/pasf_data.json"

# In-memory queue state
# Structure: [{"keyword": "...", "status": "pending", "worker_id": None, "locked_at": None}]
keywords_queue = []

def load_queue():
    global keywords_queue
    with file_lock:
        if os.path.exists(QUEUE_FILE):
            try:
                with open(QUEUE_FILE, 'r', encoding='utf-8') as f:
                    keywords_queue = json.load(f)
                print(f"Loaded {len(keywords_queue)} keywords from queue file.")
            except Exception as e:
                print(f"Error loading queue file: {e}")
                keywords_queue = []
        else:
            keywords_queue = []

def sync_keywords_from_sources():
    global keywords_queue
    load_queue()
    with file_lock:
        existing_kws = {k['keyword'].lower().strip() for k in keywords_queue}
    added_count = 0

    # 1. Sync from E:/PASF/keywords.txt
    txt_file = "E:/PASF/keywords.txt"
    if os.path.exists(txt_file):
        try:
            with open(txt_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            for line in lines:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                with file_lock:
                    in_existing = line.lower().strip() in existing_kws
                if not in_existing:
                    with file_lock:
                        keywords_queue.append({
                            "keyword": line,
                            "status": "pending",
                            "worker_id": None,
                            "locked_at": None
                        })
                        existing_kws.add(line.lower().strip())
                    added_count += 1
        except Exception as e:
            print(f"Error reading keywords.txt: {e}")

    # 2. Sync from E:/gpt_multi_worker/pending/*.xlsx
    excel_dir = "E:/gpt_multi_worker/pending"
    if os.path.exists(excel_dir):
        try:
            import pandas as pd
            for filename in os.listdir(excel_dir):
                if filename.endswith(".xlsx") and not filename.startswith("~$"):
                    file_path = os.path.join(excel_dir, filename)
                    try:
                        df = pd.read_excel(file_path)
                        if "Keyword" in df.columns:
                            keywords_list = df["Keyword"].dropna().unique()
                            for kw in keywords_list:
                                kw_str = str(kw).strip()
                                with file_lock:
                                    in_existing = kw_str.lower() in existing_kws
                                if kw_str and not in_existing:
                                    with file_lock:
                                        keywords_queue.append({
                                            "keyword": kw_str,
                                            "status": "pending",
                                            "worker_id": None,
                                            "locked_at": None
                                        })
                                        existing_kws.add(kw_str.lower())
                                    added_count += 1
                        else:
                            if len(df.columns) > 0:
                                col_name = df.columns[0]
                                keywords_list = df[col_name].dropna().unique()
                                for kw in keywords_list:
                                    kw_str = str(kw).strip()
                                    with file_lock:
                                        in_existing = kw_str.lower() in existing_kws
                                    if kw_str and not in_existing:
                                        with file_lock:
                                            keywords_queue.append({
                                                "keyword": kw_str,
                                                "status": "pending",
                                                "worker_id": None,
                                                "locked_at": None
                                            })
                                            existing_kws.add(kw_str.lower())
                                        added_count += 1
                    except Exception as fe:
                        print(f"Error reading Excel file {filename}: {fe}")
        except Exception as e:
            print(f"Error scanning Excel directory: {e}")

    if added_count > 0:
        save_queue()
        print(f"Synced {added_count} new keywords from sources (txt and xlsx) to queue.")

def save_queue():
    with file_lock:
        try:
            with open(QUEUE_FILE, 'w', encoding='utf-8') as f:
                json.dump(keywords_queue, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving queue file: {e}")

def load_saved_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_scraped_data(entry):
    # Save to SQLite database first (highly concurrent & thread-safe)
    try:
        db_manager.save_query(
            query=entry.get("query"),
            timestamp=entry.get("timestamp"),
            pasf=entry.get("pasf"),
            paa=entry.get("paa"),
            aio=entry.get("aio"),
            worker_id=entry.get("worker_id")
        )
    except Exception as dbe:
        print(f"Error saving to SQLite database: {dbe}")

    # Save to JSON file with lock protection
    with file_lock:
        data = load_saved_data()
        data.append(entry)
        try:
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving data file: {e}")

def print_status_dashboard(action_message=""):
    total = len(keywords_queue)
    completed = sum(1 for k in keywords_queue if k.get("status") == "completed")
    in_progress = sum(1 for k in keywords_queue if k.get("status") == "in_progress")
    pending = sum(1 for k in keywords_queue if k.get("status") == "pending")
    
    timestamp = time.strftime("%H:%M:%S")
    border = "=" * 80
    subborder = "-" * 80
    
    print("\n" + border)
    print(f"   GOOGLE PASF/PAA RESEARCH BACKEND  |  Active Port: {PORT}")
    print(f"   Total Keywords: {total} | Pending: {pending} | In-Progress: {in_progress} | Completed: {completed}")
    if action_message:
        print(subborder)
        print(f"   [{timestamp}] {action_message}")
    print(border + "\n")

@app.route('/api/load-keywords', methods=['POST'])
def load_keywords():
    global keywords_queue
    req_data = request.json or {}
    keywords = req_data.get("keywords", [])
    overwrite = req_data.get("overwrite", False)
    
    if not keywords:
        return jsonify({"status": "error", "message": "No keywords list provided"}), 400
        
    with file_lock:
        formatted_keywords = []
        seen = {k["keyword"].lower().strip() for k in keywords_queue} if not overwrite else set()
        
        for kw in keywords:
            kw_clean = kw.strip()
            if not kw_clean:
                continue
            if kw_clean.lower() not in seen:
                formatted_keywords.append({
                    "keyword": kw_clean,
                    "status": "pending",
                    "worker_id": None,
                    "locked_at": None
                })
                seen.add(kw_clean.lower())
                
        if overwrite:
            keywords_queue = formatted_keywords
        else:
            keywords_queue.extend(formatted_keywords)
            
        save_queue()
        print_status_dashboard(f"Loaded {len(formatted_keywords)} new keywords into the queue.")
        total_q = len(keywords_queue)
        
    return jsonify({
        "status": "success",
        "message": f"Successfully loaded {len(formatted_keywords)} keywords.",
        "total_in_queue": total_q
    })

@app.route('/api/get-keyword', methods=['GET'])
def get_keyword():
    global keywords_queue
    worker_id = request.args.get('worker_id', 'default_worker')
    current_time = time.time()
    
    with file_lock:
        # 1. Reset locks on stuck keywords (in_progress > 10 minutes)
        changed = False
        for kw in keywords_queue:
            if kw['status'] == 'in_progress' and kw['locked_at'] is not None:
                if current_time - kw['locked_at'] > 600:
                    kw['status'] = 'pending'
                    kw['worker_id'] = None
                    kw['locked_at'] = None
                    changed = True
                    print(f"[Timeout Reset] Released stuck keyword '{kw['keyword']}'")
                    
        if changed:
            save_queue()
            
        # 2. Check if this worker already has a keyword in progress
        for kw in keywords_queue:
            if kw['status'] == 'in_progress' and kw['worker_id'] == worker_id:
                # Re-send the same keyword to prevent double-dipping/loss
                return jsonify({
                    "status": "success",
                    "keyword": kw['keyword'],
                    "worker_id": worker_id
                })
                
        # 3. Find the next pending keyword
        for kw in keywords_queue:
            if kw['status'] == 'pending':
                kw['status'] = 'in_progress'
                kw['worker_id'] = worker_id
                kw['locked_at'] = current_time
                save_queue()
                
                print_status_dashboard(f"Dispatched keyword to '{worker_id}': '{kw['keyword']}'")
                return jsonify({
                    "status": "success",
                    "keyword": kw['keyword'],
                    "worker_id": worker_id
                })
                
        return jsonify({
            "status": "empty",
            "message": "No pending keywords in queue"
        })

@app.route('/api/save-pasf', methods=['POST'])
def save_pasf():
    global keywords_queue
    req_data = request.json or {}
    query = req_data.get("query", "").strip()
    pasf = req_data.get("pasf", [])
    paa = req_data.get("paa", [])
    aio = req_data.get("aio", {})
    worker_id = req_data.get("worker_id", "unknown_worker")
    
    if not query:
        return jsonify({"status": "error", "message": "No query/keyword provided in data"}), 400
        
    # Save the scraped data (this function handles database & locked json writing)
    entry = {
        "query": query,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "pasf": pasf,
        "paa": paa,
        "aio": aio,
        "worker_id": worker_id
    }
    save_scraped_data(entry)
    
    # Update keyword status in queue inside lock
    with file_lock:
        found = False
        for kw in keywords_queue:
            if kw['keyword'].lower().strip() == query.lower():
                kw['status'] = 'completed'
                kw['worker_id'] = worker_id
                found = True
                break
                
        if found:
            save_queue()
            print_status_dashboard(f"Saved scraped data for '{query}' from worker '{worker_id}'")
        else:
            print_status_dashboard(f"Saved data for '{query}' (not explicitly in queue) from worker '{worker_id}'")
        
    return jsonify({
        "status": "success",
        "message": f"Successfully saved research data for '{query}'"
    })

@app.route('/api/get-status', methods=['GET'])
def get_status():
    total = len(keywords_queue)
    completed = sum(1 for k in keywords_queue if k.get("status") == "completed")
    in_progress = sum(1 for k in keywords_queue if k.get("status") == "in_progress")
    pending = sum(1 for k in keywords_queue if k.get("status") == "pending")
    return jsonify({
        "total": total,
        "completed": completed,
        "in_progress": in_progress,
        "pending": pending,
        "keywords": keywords_queue
    })

if __name__ == '__main__':
    sync_keywords_from_sources()
    print_status_dashboard("PASF Backend Server Started.")
    app.run(host='0.0.0.0', port=PORT, debug=False)
