"""Replay source-derived scenario trials and compare thresholds to observed grids."""
import json
from fractions import Fraction
from pathlib import Path
from checker import check
from evaluate import keyed, score

ROOT = Path(__file__).resolve().parent

def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))

def main():
    cases = read('data/external/cases.json')
    refs = read('data/external/reference.json')
    ids = {x['id'] for x in cases}
    keyed(refs, ids)
    direct = keyed(read('runs/external_direct.json'), ids)
    extracted = keyed(read('runs/external_extracted.json'), ids)
    derived = {}
    for case in cases:
        ident = case['id']
        facts = extracted[ident]['facts']
        if any(f.get('source') not in case['clauses'] for f in facts):
            raise ValueError(f'{ident}: extracted source outside input')
        derived[ident] = dict(id=ident, **check(facts))
    metrics = {arm: score(refs, predictions) for arm, predictions in
               [('direct', direct), ('hybrid', derived)]}
    observed = [r['intensity']['actual'] for r in read('data/external/grid_snapshot.json')['data']]
    context_analysis = []
    for ref in refs:
        if ref['threshold'] is None:
            continue
        boundary = Fraction(str(ref['threshold']))
        n = sum(g > boundary for g in observed)
        context_analysis.append(dict(id=ref['id'], threshold_gCO2_per_kwh=ref['threshold'],
            observations=len(observed), exceeding_boundary=n, at_boundary=sum(g == boundary for g in observed),
            fraction_exceeding=n/len(observed),
            interpretation='Candidate constant-intensity daily contexts; not measured daily violations'))
    for path, obj in [('runs/external_derived.json',list(derived.values())),
                      ('runs/external_metrics.json',metrics),
                      ('runs/grid_context_analysis.json',context_analysis)]:
        (ROOT / path).write_text(json.dumps(obj, default=str, indent=2)+'\n', encoding='utf-8')
    for arm,m in metrics.items():
        print(arm,{k:v for k,v in m.items() if k not in {'cases','confusion'}})
        print('mismatches',[r['id'] for r in m['cases'] if not all(r[k] for k in ['verdict_ok','threshold_ok','evidence_ok'])])
    print('Observed-context threshold comparisons:')
    for row in context_analysis:
        print(row['id'],row['threshold_gCO2_per_kwh'],row['exceeding_boundary'],row['at_boundary'])

if __name__ == '__main__':
    main()
