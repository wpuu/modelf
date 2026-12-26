"""Equal-length sensitivity analysis; writes only aggregate statistics."""
import contextlib
import io
import json
import statistics
from pathlib import Path

with contextlib.redirect_stdout(io.StringIO()):
    import analyze

records = analyze.records
labels = analyze.labels
samples = {}
for record in records:
    label = record['request']['reasoning_effort']
    for sample in record['samples']:
        numbers = analyze.parse_numbers(sample['text'])
        expected = sample['expected_count']
        numbers = numbers[:expected] if expected > 0 else numbers
        samples[(sample['challenge_id'], label)] = (sample['condition'], numbers)

rows = []
trimmed_queries = 0
for query in sorted(analyze.queries):
    common_length = min(len(samples[(query, label)][1]) for label in labels)
    trimmed_queries += any(len(samples[(query, label)][1]) > common_length for label in labels)
    for label in labels:
        env, numbers = samples[(query, label)]
        numbers = numbers[:common_length]
        differences = [abs(numbers[i] - numbers[i - 1]) for i in range(1, len(numbers))]
        features = [
            len(set(numbers)) / len(numbers),
            sum(x % 2 for x in numbers) / len(numbers),
            statistics.mean(differences),
            statistics.pstdev(numbers),
            sum(d == 1 for d in differences) / len(differences),
            sum(numbers[i] == numbers[i - 2] for i in range(2, len(numbers))) / max(1, len(numbers) - 2),
        ]
        rows.append({'env': env, 'label': label, 'f': features})

groups = []
for env in analyze.envs:
    for label in labels:
        subset = [row['f'] for row in rows if row['env'] == env and row['label'] == label]
        groups.append({
            'env': env, 'label': label,
            'f': [statistics.mean(item[i] for item in subset) for i in range(6)],
        })

result = {
    'modelf_version': '80f9cdf',
    'source_sha256': analyze.out['source_sha256'],
    'method': 'Each query trimmed to the minimum requestedNumbers length across all three labels.',
    'queries_with_further_trimming': trimmed_queries,
    'median_duplicate_fraction_per_response': {
        label: statistics.median(1 - row['f'][0] for row in rows if row['label'] == label)
        for label in labels
    },
    'evaluations': {},
}
for name, data in [('single', rows), ('three_question_mean', groups)]:
    result['evaluations'][name] = {
        '_vs_'.join(pair): analyze.evaluate(data, pair)
        for pair in [['low', 'max'], ['xhigh', 'max']]
    }
Path(__file__).with_name('sensitivity.json').write_text(
    json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8'
)
print(json.dumps(result, ensure_ascii=False, indent=2))
