import csv
import json
import urllib.request
from pathlib import Path

REVISION = '98b397aca56e6214c37f9c3c86c359be25511136'
URL = f'https://huggingface.co/datasets/lmarena-ai/agent-arena-10k/raw/{REVISION}/release_manifest.json'
with urllib.request.urlopen(URL, timeout=30) as response:
    manifest = json.load(response)
rows = [{
    'model': item['model'],
    'model_organization': item['model_organization'],
    'n_sessions': item['n_sessions'],
    'n_tool_calls': item['n_tool_calls'],
    'tool_calls_per_session': round(item['n_tool_calls'] / item['n_sessions'], 2),
} for item in manifest['models']]
rows.sort(key=lambda item: item['model'].casefold())
out = Path(__file__).resolve().parent
with (out / 'model_tool_calls.csv').open('w', newline='', encoding='utf-8-sig') as file:
    writer = csv.DictWriter(file, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
print(f"models={len(rows)} sessions={sum(x['n_sessions'] for x in rows)} tool_calls={sum(x['n_tool_calls'] for x in rows)}")
