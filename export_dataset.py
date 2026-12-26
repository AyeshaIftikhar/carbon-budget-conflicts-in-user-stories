"""Export all three sets without erasing their distinct provenance."""
import csv
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def main():
    rows=[]
    for name,case_file,ref_file in [('synthetic_initial','cases.json','reference.json'),('synthetic_stress','stress_cases.json','stress_reference.json'),('source_derived_augmented','external/cases.json','external/reference.json')]:
        cases=json.loads((ROOT/'data'/case_file).read_text(encoding='utf-8'))
        refs={r['id']:r for r in json.loads((ROOT/'data'/ref_file).read_text(encoding='utf-8'))}
        for case in cases:
            ref=refs[case['id']]
            rows.append(dict(id=case['id'],dataset=name,
                primary_analysis=case['id'] not in ['A09','B09'],
                accounting_basis='CO2' if name.startswith('source_') else 'CO2e',
                family=case.get('family',case.get('workflow',case.get('scope',''))),
                source_record=case.get('source_record'),
                context=case.get('context',''),clauses=case['clauses'],
                reference_verdict=ref['verdict'],reference_threshold=ref['threshold'],
                reference_evidence=ref['evidence']))
    (ROOT/'data/combined_cases.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
    with (ROOT/'data/combined_cases.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        for row in rows:
            writer.writerow({k:json.dumps(v) if isinstance(v,(dict,list)) else v for k,v in row.items()})
    print('Exported',len(rows),'cases;',sum(r['primary_analysis'] for r in rows),'primary cases')
if __name__=='__main__': main()
