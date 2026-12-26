"""Compare the fixed 10K release with the dated public Agent Capability catalog."""
from pathlib import Path
import json
import re
import urllib.request
from collections import Counter

HERE = Path(__file__).resolve().parent
REV = '98b397aca56e6214c37f9c3c86c359be25511136'
SOURCE = f'https://huggingface.co/datasets/lmarena-ai/agent-arena-10k/raw/{REV}/release_manifest.json'
BASE = '46f248f2c37fbfc69e69b91519b2aec8cb12850d'
COVERAGE = f'https://raw.githubusercontent.com/wpuu/modelf/{BASE}/arena/mapping/coverage.json'


def read(url):
    with urllib.request.urlopen(url, timeout=45) as handle:
        return json.load(handle)


def main():
    release = read(SOURCE)
    catalog = read(COVERAGE)
    assert len(release['models']) == 32 and sum(x['n_sessions'] for x in release['models']) == 10000
    models = catalog['models']
    by_name = {m['name'].casefold(): m for m in models}
    by_base = {m['base_model'].casefold() for m in models}
    assert len(by_name) == len(models)
    matches = []
    counts = Counter()
    for item in release['models']:
        label = item['model']
        base = re.sub(r'\s+\((low|medium|high|xhigh|max|minimal)\)$', '', label, flags=re.I)
        match = by_name.get(label.casefold())
        if match:
            status = '同配置'
        elif base.casefold() in by_base:
            status = '同名，配置不同'
        else:
            status = '未直接对上'
        counts[status] += 1
        if match and match['dubias_id']:
            counts['有指纹映射'] += 1
        if match and match['same_effort_samples']:
            counts['同档标签'] += 1
        sample = match['same_effort_samples'] if match else None
        matches.append(f"| {label} | {item['n_sessions']} | {status} | "
                       f"{(match or {}).get('dubias_id') or '—'} | {sample if sample is not None else '—'} |")
    lines = [
        '# 10K 会话与 Arena 总榜的覆盖差异', '',
        f"10K 采集窗口为 {release['window_start']} 至 {release['window_end']}。"
        f"对照 {catalog['date']} 的 Agent Capability 总榜及 Dubias {catalog['dubias_commit'][:8]}。",
        '', f"32 项历史配置里，{counts['同配置']} 项与总榜同名同配置，"
        f"{counts['同名，配置不同']} 项只有基础型号相同，{counts['未直接对上']} 项未直接对上。"
        f"同配置中 {counts['有指纹映射']} 项有指纹映射，{counts['同档标签']} 项还有明确的同档数字样本。",
        '', '这里只忽略英文大小写，不猜测别名或版本关系。未标档的名称一致也不能说明实际推理设置一致。'
        '“未直接对上”不表示下架。最后一列为 Dubias 参考回答数，0 表示该指纹未找到对应档位，— 表示未匹配或档位未标明。',
        '', '| 10K 历史配置 | 会话数 | 总榜对照 | 对应指纹 | 同档数字样本 |',
        '|---|---:|---|---|---:|', *matches, '',
        f'来源为 LMArena [10K 发布清单]({SOURCE}) 和 [Agent Capability 总榜](https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset)'
        f'（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)），按配置名称与[固定版本的映射表]({COVERAGE})对照。未复制会话和文件。'
    ]
    (HERE / 'coverage.md').write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
    print(dict(counts))


if __name__ == '__main__':
    main()
