"""Check packaged source integrity and explicitly constructed extension labels."""
import hashlib
import json
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def read(path):
    return json.loads((ROOT/path).read_text())

class ExternalIntegrityTests(unittest.TestCase):
    def test_grid_snapshot_matches_raw_source(self):
        raw=(ROOT/'provenance/neso.json').read_bytes()
        manifest=read('provenance/source_manifest.json')['neso']
        self.assertEqual(hashlib.sha256(raw).hexdigest(),manifest['sha256'])
        selected=[r for r in json.loads(raw)['data'] if r['from']>='2026-10-01T00:00Z' and r['to']<='2026-10-08T00:00Z']
        packaged=read('data/external/grid_snapshot.json')
        self.assertEqual(selected,packaged['data'])
        self.assertEqual(len(selected),336)
        self.assertTrue(all(r['intensity']['actual'] is not None for r in selected))
        values=[r['intensity']['actual'] for r in selected]
        self.assertEqual((min(values),max(values)),(45,247))
        self.assertEqual(packaged['summary']['unit'],'gCO2/kWh')

    def test_constructed_labels_and_source_provenance(self):
        cases=read('data/external/cases.json')
        refs=read('data/external/reference.json')
        mapping=read('provenance/story_mapping.json')
        self.assertEqual(len(cases),24)
        self.assertEqual(len(mapping),6)
        self.assertEqual({c['id'] for c in cases},{r['id'] for r in refs})
        from collections import Counter
        self.assertEqual(Counter(r['verdict'] for r in refs),dict.fromkeys(['always_conflict','conditional_conflict','no_conflict','insufficient_information'],6))
        for case in cases:
            self.assertIn('CO2',case['context'])
            self.assertEqual(case['provenance']['numeric_criteria'],'absent' if case['id'].endswith('-0') else 'constructed')
            if not case['id'].endswith('-0'):
                self.assertIn('research scenario assumptions',case['clauses']['6'])

if __name__=='__main__':
    unittest.main()
