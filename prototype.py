"""Inspect the carbon-budget checker using recorded extractions or supplied facts.

This CLI replays saved LLM extractions. It does not call a model or infer facts
from new natural-language stories automatically. Use the supplied extraction
prompts with a separately configured model for new stories.
"""
import argparse
import json
from pathlib import Path

from checker import check

ROOT = Path(__file__).resolve().parent
SETS = (
    ('synthetic_initial', 'data/cases.json', 'data/reference.json', 'runs/extracted.json', 'runs/direct.json'),
    ('synthetic_stress', 'data/stress_cases.json', 'data/stress_reference.json', 'runs/stress_extracted.json', 'runs/stress_direct.json'),
    ('source_derived_augmented', 'data/external/cases.json', 'data/external/reference.json', 'runs/external_extracted.json', 'runs/external_direct.json'),
)


def read(relative):
    return json.loads((ROOT / relative).read_text(encoding='utf-8'))


def load_all():
    result = []
    for name, case_path, ref_path, extraction_path, direct_path in SETS:
        cases = read(case_path)
        refs = {r['id']: r for r in read(ref_path)}
        extractions = {r['id']: r for r in read(extraction_path)}
        direct = {r['id']: r for r in read(direct_path)}
        ids = {r['id'] for r in cases}
        if not (len(ids) == len(cases) and ids == set(refs) == set(extractions) == set(direct)):
            raise ValueError(f'{name}: missing or duplicate case records')
        for case in cases:
            ident = case['id']
            result.append(dict(id=ident, dataset=name, input=case,
                primary_analysis=ident not in ('A09', 'B09'),
                accounting_basis='CO2' if name == 'source_derived_augmented' else 'CO2e',
                reference=refs[ident], facts=extractions[ident]['facts'], direct=direct[ident]))
    if len(result) != 64 or len({r['id'] for r in result}) != 64:
        raise ValueError('Expected exactly 64 uniquely identified cases')
    return result


def replay(row):
    return dict(id=row['id'], dataset=row['dataset'],
                primary_analysis=row['primary_analysis'],
                accounting_basis=row['accounting_basis'],
                input=row['input'], saved_extracted_facts=row['facts'],
                checker_result=check(row['facts']))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--case', metavar='ID', help='Replay one of the 64 cases, e.g. A01 or EXT03-2')
    group.add_argument('--all', action='store_true', help='Replay all 64 saved extractions')
    group.add_argument('--list', action='store_true', help='List the included cases and datasets')
    group.add_argument('--facts', type=Path, help='Check a JSON facts list or an object with a facts field')
    parser.add_argument('--output', type=Path, help='Write JSON to this file instead of stdout')
    args = parser.parse_args()
    if args.facts:
        obj = json.loads(args.facts.read_text(encoding='utf-8'))
        facts = obj['facts'] if isinstance(obj, dict) else obj
        if not isinstance(facts, list):
            parser.error('Facts input must be a JSON list or an object containing a facts list')
        payload = check(facts)
    else:
        rows = load_all()
        if args.list:
            payload = [dict(id=r['id'], dataset=r['dataset'], primary_analysis=r['primary_analysis']) for r in rows]
        elif args.case:
            found = next((r for r in rows if r['id'] == args.case), None)
            if found is None:
                parser.error('Unknown case ID. Use --list to see valid IDs.')
            payload = replay(found)
        else:
            payload = [replay(r) for r in rows]
    text = json.dumps(payload, indent=2, ensure_ascii=False, default=str) + '\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding='utf-8')
        print(f'Wrote {args.output}')
    else:
        print(text, end='')


if __name__ == '__main__':
    main()
