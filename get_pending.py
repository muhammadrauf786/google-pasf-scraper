import json
import glob
import os
import pandas as pd

def get_pending():
    queue_path = 'e:/PASF/keywords_queue.json'
    with open(queue_path, 'r', encoding='utf-8') as f:
        queue = json.load(f)

    excel_files = glob.glob('E:/gpt_multi_worker/pending/*.xlsx')
    lookup = {}
    for f in excel_files:
        try:
            df = pd.read_excel(f)
            kw_col = 'Keyword' if 'Keyword' in df.columns else df.columns[0]
            vol_col = 'Volume' if 'Volume' in df.columns else None
            kd_col = 'Keyword Difficulty' if 'Keyword Difficulty' in df.columns else None
            intent_col = 'Intent' if 'Intent' in df.columns else None
            
            for _, row in df.iterrows():
                kw = str(row[kw_col]).strip().lower()
                vol = int(row[vol_col]) if vol_col and not pd.isna(row[vol_col]) else 0
                kd = int(row[kd_col]) if kd_col and not pd.isna(row[kd_col]) else 0
                intent = str(row[intent_col]) if intent_col and not pd.isna(row[intent_col]) else ''
                lookup[kw] = {'volume': vol, 'kd': kd, 'intent': intent}
        except Exception as e:
            pass

    pending_kws = []
    for item in queue:
        if item.get('status') == 'pending':
            kw = item['keyword'].strip().lower()
            info = lookup.get(kw, {'volume': 0, 'kd': 0, 'intent': 'N/A'})
            pending_kws.append({
                'keyword': item['keyword'],
                'volume': info['volume'],
                'kd': info['kd'],
                'intent': info['intent']
            })
    return pending_kws

if __name__ == '__main__':
    pending = get_pending()
    print(f"TOTAL_PENDING: {len(pending)}")
    for i, item in enumerate(pending[:150]): # Let's print the first 150 keywords
        print(f"{i+1}|{item['keyword']}|{item['volume']}|{item['kd']}|{item['intent']}")
