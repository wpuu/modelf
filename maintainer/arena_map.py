"""Join public configuration names to reference metadata, never to scores."""
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARENA = ROOT / 'arena'
DATA = ROOT / 'upstream/data'
ORG = dict(claude='anthropic', gpt='openai', gemini='google', grok='xai',
           glm='zai', qwen='alibaba', kimi='moonshot', hunyuan='tencent',
           muse='meta', mimo='xiaomi', step='stepfun', deepseek='deepseek',
           minimax='minimax', ergo='amazon', mistral='mistral')
# Exact dated variants only. Never equate an unsuffixed name with a dated release.
ALIASES = {
    'deepseek-v4.1-flash-20261017': 'deepseek-v4.1-flash-1017',
    'deepseek-v4.1-flash-20261214': 'deepseek-v4.1-flash-1214',
    'gpt-6.1-sol': 'gpt-6-astra',
}


def normal(name):
    return re.sub(r'[\s_-]+', '-', name.strip().casefold())


def cell(value):
    return str(value).replace('|', '／').replace('\n', ' ').replace('<', '＜').replace('>', '＞')


def main():
    catalog = json.loads((ARENA / 'catalog/latest.json').read_text(encoding='utf-8'))
    snapshot = json.loads((ROOT / 'SNAPSHOT.json').read_text(encoding='utf-8'))
    counts = defaultdict(Counter)
    by_request = defaultdict(Counter)
    families = {}
    shared = {}
    digest = hashlib.sha256()
    with (DATA / 'unified_reference.jsonl').open('rb') as f:
        for line in f:
            digest.update(line)
            batch = json.loads(line)
            model, request = batch['model'], batch['request']
            identity = model['id']
            families[identity] = model['family']
            if model.get('display_name') and '/' in model['display_name']:
                shared[identity] = model['display_name']
            requested = normal((request.get('model') or '').split('/')[-1])
            for sample in batch['samples']:
                effort = sample.get('reasoning_effort')
                if effort is None:
                    effort = request.get('reasoning_effort')
                level = 'unknown' if effort is None else effort.strip().casefold() or 'default'
                counts[identity][level] += 1
                by_request[identity, requested][level] += 1
    if (digest.hexdigest() != snapshot['binding']['reference_sha256']
            or set(counts) != set(snapshot['binding']['model_ids'])):
        raise ValueError('Reference snapshot does not match manifest')
    rows = []
    for model in catalog['models']:
        base = normal(model['base_model'])
        identity = base if base in counts else ALIASES.get(base)
        if identity not in counts or ORG.get(families.get(identity)) != model['organization'].casefold():
            identity = None
        if identity != base and identity == 'gpt-6-astra' and (
                identity not in shared or (identity, base) not in by_request):
            identity = None
        match = ('unresolved' if not identity else 'shared' if identity in shared
                 else 'exact' if identity == base else 'dated_alias')
        levels = by_request[identity, base] if match == 'shared' else counts.get(identity, {})
        level = model['effort']
        number = levels.get(level, 0) if level and identity else None
        rows.append(dict(name=model['name'], base_model=model['base_model'], effort=level,
                         dubias_id=identity, mapping=match, shared_label=shared.get(identity),
                         reference_efforts=dict(sorted(levels.items())), same_effort_samples=number))
    summary = dict(configurations=len(rows), base_models=len({x['base_model'] for x in rows}),
                   published_efforts=sum(x['effort'] is not None for x in rows),
                   mapped=sum(bool(x['dubias_id']) for x in rows),
                   shared=sum(x['mapping'] == 'shared' for x in rows),
                   unresolved=sum(not x['dubias_id'] for x in rows),
                   explicit_effort_matches=sum(bool(x['same_effort_samples']) for x in rows))
    result = dict(date=catalog['date'], dubias_commit=snapshot['commit'],
                  reference_sha256=digest.hexdigest(), summary=summary, models=rows)
    out = ARENA / 'mapping'
    out.mkdir(exist_ok=True)
    (out / 'coverage.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n',
                                       encoding='utf-8', newline='\n')
    lines = ['# Arena 档位与 Dubias 样本覆盖', '',
             f"榜单日期 {catalog['date']} · Dubias 版本 {snapshot['commit'][:8]}。"
             f"共 {summary['base_models']} 个基础型号、{len(rows)} 项配置。",
             '', f"- {summary['mapped']} 项有名称映射，其中 {summary['shared']} 项与其他型号共用指纹。"
             f"另有 {summary['unresolved']} 项待确认。",
             f"- {summary['published_efforts']} 项公开标注了思考档位，其中 "
             f"{summary['explicit_effort_matches']} 项能找到同档标签的参考回答。",
             '', '按型号名称和厂商核对。共用指纹的型号仅统计对应请求名下的样本。'
             '同档数量按请求参数统计，不能证明实际路由、档位识别能力或会话身份。'
             '0 表示缺少该档标签，— 表示官方未列档位或尚无映射。', '',
             '| Arena 配置 | Dubias 指纹 | 映射 | 同档回答数 |',
             '|---|---|---|---:|']
    labels = dict(exact='同名', shared='共用指纹', dated_alias='日期别名', unresolved='待确认')
    for row in rows:
        n = row['same_effort_samples']
        lines.append(f"| {cell(row['name'])} | {cell(row['dubias_id'] or '—')} | "
                     f"{labels[row['mapping']]} | {n if n is not None else '—'} |")
    lines += ['', '来源为 [Arena 官方榜单](https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset)（lmarena-ai，'
              '[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)），筛选 Agent Capability 总榜后与 '
              '[Dubias 公开参考批次](../../upstream/data/) 对照。']
    (out / 'README.md').write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
    print(summary)


if __name__ == '__main__':
    main()
