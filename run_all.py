"""Replay and verify the complete 64-case prototype without a network or API key."""
import csv
import json
import subprocess
import sys
from pathlib import Path

from checker import check
from evaluate import score
from prototype import load_all

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / 'outputs'


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, default=str)+'\n', encoding='utf-8')


def main():
    OUTPUT.mkdir(exist_ok=True)
    logs = []
    commands = [
        ['-m', 'unittest', 'discover', '-v'],
        ['evaluate.py'], ['evaluate_external.py'], ['export_dataset.py'],
    ]
    for command in commands:
        completed = subprocess.run([sys.executable, *command], cwd=ROOT,
            capture_output=True, text=True)
        logs.append('$ python '+ ' '.join(command)+'\n'+completed.stdout+completed.stderr)
        (OUTPUT / 'replay_log.txt').write_text('\n'.join(logs), encoding='utf-8')
        if completed.returncode:
            print(logs[-1], file=sys.stderr)
            raise SystemExit(completed.returncode)
        print('PASS:', 'python '+ ' '.join(command))

    rows = load_all()
    refs = [r['reference'] for r in rows]
    primary = [r['reference'] for r in rows if r['primary_analysis']]
    predictions = {
        'direct': {r['id']: r['direct'] for r in rows},
        'hybrid': {r['id']: dict(id=r['id'], **check(r['facts'])) for r in rows},
    }
    metrics = {analysis: {arm: score(labels, pred) for arm, pred in predictions.items()}
               for analysis, labels in [('primary_62', primary), ('all_64_original_interpretations', refs)]}
    metrics['notes'] = [
        'A09 and B09 are ambiguous and excluded from primary scoring.',
        'Alternative interpretations are scored separately in runs/metrics.json.',
        'These are replays of recorded outputs, not fresh LLM experiments.',
        'Numeric inputs in the augmented scenarios are constructed research assumptions.',
        'No general accuracy advantage over direct LLM reasoning is established.',
    ]
    dump(OUTPUT / 'metrics_all.json', metrics)
    details = []
    case_scores = {arm: {r['id']:r for r in metrics['all_64_original_interpretations'][arm]['cases']}
                   for arm in predictions}
    for row in rows:
        ident = row['id']
        details.append(dict(id=ident, dataset=row['dataset'],
            primary_analysis=row['primary_analysis'], accounting_basis=row['accounting_basis'],
            expected=row['reference'], direct=predictions['direct'][ident],
            hybrid=predictions['hybrid'][ident],
            direct_score=case_scores['direct'][ident], hybrid_score=case_scores['hybrid'][ident]))
    dump(OUTPUT / 'results_64.json', details)
    flat = []
    for row in details:
        flat.append(dict(id=row['id'], dataset=row['dataset'], primary_analysis=row['primary_analysis'],
            accounting_basis=row['accounting_basis'], expected_verdict=row['expected']['verdict'],
            expected_threshold=row['expected']['threshold'], direct_verdict=row['direct']['verdict'],
            direct_threshold=row['direct']['threshold'], hybrid_verdict=row['hybrid']['verdict'],
            hybrid_threshold=str(row['hybrid']['threshold']) if row['hybrid']['threshold'] is not None else None,
            direct_verdict_ok=row['direct_score']['verdict_ok'], hybrid_verdict_ok=row['hybrid_score']['verdict_ok'],
            direct_threshold_ok=row['direct_score']['threshold_ok'], hybrid_threshold_ok=row['hybrid_score']['threshold_ok'],
            direct_evidence_ok=row['direct_score']['evidence_ok'], hybrid_evidence_ok=row['hybrid_score']['evidence_ok']))
    with (OUTPUT / 'results_64.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=flat[0].keys())
        writer.writeheader(); writer.writerows(flat)
    # Inputs and labels are deliberately separate for future blinded trials.
    dump(ROOT / 'data/scenarios_64.json',
         [dict(id=r['id'], dataset=r['dataset'], accounting_basis=r['accounting_basis'],
               input=r['input']) for r in rows])
    dump(ROOT / 'data/labels_64.json',
         [dict(id=r['id'], dataset=r['dataset'], primary_analysis=r['primary_analysis'],
               reference=r['reference']) for r in rows])
    dump(ROOT / 'examples/facts_A01.json', {'facts':rows[0]['facts']})
    print('\nIncluded: 24 initial + 16 stress + 24 augmented = 64 cases.')
    print('Primary analysis: 62 cases; A09 and B09 retained for sensitivity analysis.')
    for arm, values in metrics['primary_62'].items():
        print(f"{arm}: verdicts {values['verdict_correct']}/{values['n']}; "
              f"finite thresholds {values['threshold_correct']}/{values['numeric_cases']}; "
              f"exact evidence {values['evidence_correct']}/{values['numeric_cases']}; "
              f"macro-F1 {values['macro_f1']:.4f}")
    print('Reports: outputs/results_64.csv, outputs/results_64.json, outputs/metrics_all.json')


if __name__ == '__main__':
    main()
