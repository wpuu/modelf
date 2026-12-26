import json, math, statistics, collections, itertools, random, hashlib, re
from pathlib import Path
random.seed(42)
root=Path(__file__).resolve().parent.parent
source=root/'upstream/data/unified_reference.jsonl'
if hashlib.sha256(source.read_bytes()).hexdigest() != 'd3d749df723de233549c136d1d7457de48daa812f30bc11455bb82a231a8dba5':
    raise ValueError('Source changed. Use the upstream data from wpuu/modelf commit 80f9cdf to reproduce this analysis.')
records=[x for x in map(json.loads,source.read_text(encoding='utf-8').splitlines()) if x['model']['id']=='gpt-6.3-astra']
labels=['low','xhigh','max']
assert len(records)==3 and {r['request']['reasoning_effort'] for r in records}==set(labels)
rows=[]
lengths=collections.Counter()
def parse_numbers(text):
    runs=[]; current=[]; previous=0
    for match in re.finditer(r"[0-9]+",str(text)):
        separator=str(text)[previous:match.start()]
        if current and any(c.isalpha() for c in separator):
            runs.append(current); current=[]
        value=int(match.group())
        if 1<=value<=355: current.append(value)
        previous=match.end()
    if current: runs.append(current)
    return max(runs,key=len,default=[])

for r in records:
    label=r['request']['reasoning_effort']
    for s in r['samples']:
        parsed=parse_numbers(s['text']); expected=s['expected_count']
        lengths[(label,'over' if len(parsed)>expected else 'under' if len(parsed)<expected else 'equal')]+=1
        a=parsed[:expected] if expected>0 else parsed
        if len(a)<2: continue
        dif=[abs(a[i]-a[i-1]) for i in range(1,len(a))]
        # Response-only, scale-free numerical features. No identifiers, usage, timing or prompt metadata.
        features=[len(set(a))/len(a),sum(x%2 for x in a)/len(a),statistics.mean(dif),statistics.pstdev(a),sum(d==1 for d in dif)/len(dif),sum(a[i]==a[i-2] for i in range(2,len(a)))/max(1,len(a)-2)]
        rows.append(dict(label=label,env=s['condition'],query=s['challenge_id'],f=features))
assert len(rows)==108
bylabel={l:{s['challenge_id']:s for s in next(r for r in records if r['request']['reasoning_effort']==l)['samples']} for l in labels}
queries=set(bylabel['low']); assert all(set(bylabel[l])==queries for l in labels)
checks={k:all(len({str(bylabel[l][q].get(k)) for l in labels})==1 for q in queries) for k in ['condition','expected_count','system_prompt','prompt']}
assert all(checks.values())
envs=sorted(set(x['env'] for x in rows)); assert len(envs)==12
assert all(sum(x['label']==l and x['env']==e for x in rows)==3 for l in labels for e in envs)
def evaluate(data, selected):
    matrix={l:{k:0 for k in selected} for l in selected}; base={l:{k:0 for k in selected} for l in selected}
    for env in envs:
        train=[x for x in data if x['env']!=env and x['label'] in selected]; test=[x for x in data if x['env']==env and x['label'] in selected]
        means=[statistics.mean(x['f'][i] for x in train) for i in range(6)]
        scales=[statistics.pstdev(x['f'][i] for x in train) or 1 for i in range(6)]
        cent={l:[statistics.mean((x['f'][i]-means[i])/scales[i] for x in train if x['label']==l) for i in range(6)] for l in selected}
        majority=max(selected,key=lambda l:sum(x['label']==l for x in train))
        for x in test:
            z=[(x['f'][i]-means[i])/scales[i] for i in range(6)]
            pred=min(selected,key=lambda l:sum((z[i]-cent[l][i])**2 for i in range(6)))
            matrix[x['label']][pred]+=1; base[x['label']][majority]+=1
    def result(m):
        n=sum(sum(v.values()) for v in m.values()); correct=sum(m[l][l] for l in selected)
        return {'correct':correct,'total':n,'accuracy':round(correct/n,4),'matrix':m}
    return {'model':result(matrix),'majority_baseline':result(base)}
groups=[]
for e in envs:
    for l in labels:
        subset=[x['f'] for x in rows if x['env']==e and x['label']==l]
        groups.append({'env':e,'label':l,'f':[statistics.mean(x[i] for x in subset) for i in range(6)]})
out={'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'seed':42,'counts':{'records':len(records),'responses':len(rows),'environments':len(envs),'queries':len(queries)},'matching_checks':checks,'lengths':{l:{k:lengths[(l,k)] for k in ['under','equal','over']} for l in labels},'batches':[{'label':r['request']['reasoning_effort'],'record_id':r['id'],'channel':r['source']['channel'],'start':min(s['started_at'] for s in r['samples']),'end':max(s['finished_at'] for s in r['samples'])} for r in records], 'features':['unique_fraction','odd_fraction','mean_absolute_adjacent_difference','number_standard_deviation','adjacent_difference_one_fraction','lag2_equal_fraction'], 'evaluations':{}}
for name,data in [('single',rows),('three_question_mean',groups)]:
    out['evaluations'][name]={}
    for selected in [labels,*[list(p) for p in itertools.combinations(labels,2)]]:
        out['evaluations'][name]['_vs_'.join(selected)]=evaluate(data,selected)
(root/'effort/results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out,ensure_ascii=False,indent=2))
