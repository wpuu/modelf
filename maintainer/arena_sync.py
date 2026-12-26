#!/usr/bin/env python3
"""Synchronize Arena's public agent capability overall leaderboard.

Source: https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset
Credit: LMArena, leaderboard-dataset, CC BY 4.0
https://creativecommons.org/licenses/by/4.0/
The effort field is derived from recognized suffixes in the original model name.
"""
import datetime as dt
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / 'arena' / 'catalog' / 'latest.json'
HISTORY = ROOT / 'arena' / 'history'
DATASET = 'lmarena-ai/leaderboard-dataset'
SOURCE = 'https://huggingface.co/datasets/' + DATASET
ROWS = 'https://datasets-server.huggingface.co/rows?'
TREE = 'https://huggingface.co/api/datasets/' + DATASET + '/tree/main/agent_capability'
EFFORT = re.compile(r'^(.*?)\s+\((minimal|low|medium|high|xhigh|max)\)$', re.I)


def fetch(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'modelf-arena-sync/1.0', 'Accept': 'application/json'})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def source_oid():
    files = fetch(TREE)
    matches = [item for item in files if item.get('path') == 'agent_capability/latest-00000-of-00001.parquet']
    if len(matches) != 1 or not matches[0].get('oid'):
        raise ValueError('Cannot identify the official latest parquet file')
    return matches[0]['oid']


def page(offset):
    query = urllib.parse.urlencode({'dataset': DATASET, 'config': 'agent_capability', 'split': 'latest', 'offset': offset, 'length': 100})
    return fetch(ROWS + query)


def collect():
    oid = source_oid()
    first = page(0)
    total = first.get('num_rows_total')
    if not isinstance(total, int) or total <= 0 or first.get('partial') is not False:
        raise ValueError('Incomplete source dataset')
    rows = []
    for offset in range(0, total, 100):
        result = first if offset == 0 else page(offset)
        batch = result.get('rows')
        if result.get('num_rows_total') != total or result.get('partial') is not False or not isinstance(batch, list) or len(batch) != min(100, total - offset):
            raise ValueError('Inconsistent or incomplete page')
        for i, entry in enumerate(batch, offset):
            if entry.get('row_idx') != i or entry.get('truncated_cells') != [] or not isinstance(entry.get('row'), dict):
                raise ValueError('Incomplete or out-of-order row')
            rows.append(entry['row'])
    if page(0) != first or source_oid() != oid:
        raise ValueError('Source changed while fetching; retry later')
    selected = [row for row in rows if row.get('category') == 'overall']
    if not selected:
        raise ValueError('No overall rows')
    dates = {row.get('leaderboard_publish_date') for row in selected}
    if len(dates) != 1:
        raise ValueError('Inconsistent leaderboard dates')
    date = dates.pop()
    if not isinstance(date, str) or dt.date.fromisoformat(date).isoformat() != date:
        raise ValueError('Invalid leaderboard date')
    models = []
    seen = set()
    for row in selected:
        name, organization, rank = row.get('model_name'), row.get('organization'), row.get('rank')
        if not isinstance(name, str) or not name.strip() or not isinstance(organization, str) or not organization.strip() or not isinstance(rank, int) or rank < 1 or name in seen:
            raise ValueError('Invalid or duplicated overall row')
        seen.add(name)
        match = EFFORT.fullmatch(name)
        models.append({'name': name, 'base_model': match.group(1) if match else name, 'effort': match.group(2).lower() if match else None, 'organization': organization, 'rank': rank, 'session_count': row.get('session_count')})
    return {'date': date, 'models': models, 'source': {'dataset': SOURCE, 'configuration': 'agent_capability', 'split': 'latest', 'category': 'overall', 'file': 'agent_capability/latest-00000-of-00001.parquet', 'file_oid': oid, 'attribution': 'LMArena, leaderboard-dataset', 'license': 'CC BY 4.0', 'license_url': 'https://creativecommons.org/licenses/by/4.0/'}}


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.tmp')
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    temporary.replace(path)


def main():
    current = collect()
    previous = json.loads(CATALOG.read_text(encoding='utf-8')) if CATALOG.exists() else None
    if previous:
        old_models = previous['models']
        if current['date'] < previous['date'] or len(current['models']) < len(old_models) * 0.8:
            raise ValueError('Possible downgrade: older date or more than 20% fewer models')
    if previous == current:
        print('No changes; ' + current['date'])
        return
    before = {item['name']: item for item in previous['models']} if previous else {}
    after = {item['name']: item for item in current['models']}
    event = {'date': current['date'], 'source_file_oid': current['source']['file_oid'], 'added': [after[k] for k in sorted(after.keys() - before.keys())], 'removed': [before[k] for k in sorted(before.keys() - after.keys())], 'changed': [{'before': before[k], 'after': after[k]} for k in sorted(before.keys() & after.keys()) if before[k] != after[k]]}
    history_path = HISTORY / (current['date'] + '.json')
    events = json.loads(history_path.read_text(encoding='utf-8')) if history_path.exists() else []
    if not isinstance(events, list):
        raise ValueError('Invalid history file')
    if event not in events:
        events.append(event)
        write_json(history_path, events)
    write_json(CATALOG, current)
    print('Synced %s models for %s' % (len(current['models']), current['date']))


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print('Arena sync failed: ' + str(exc), file=sys.stderr)
        sys.exit(1)
