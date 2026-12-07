import csv
import io
import math
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import reproduce as r

class AuditTests(unittest.TestCase):
    def test_upstream_bytes(self):
        self.assertEqual(r.verify_upstream()['score_outputs.py'],r.SCORER_BLOB)
    def test_synthetic_months(self):
        rows=list(csv.DictReader(io.StringIO(r.fixture())))
        self.assertEqual(len(rows),134)
        self.assertEqual((rows[0]['date'],rows[-1]['date']),('2015-01','2026-02'))
        self.assertEqual(len({x['date'] for x in rows}),134)
    def test_all_frozen_cases(self):
        report=r.run()
        self.assertEqual(report['total'],11)
        for case in report['checks']:
            with self.subTest(case=case['id']):self.assertTrue(case['assertion_pass'],case)
    def test_same_csv_different_observation(self):
        x=r.fixture()
        with_trace=r.scorer.score_factor_csv(x,x,trace_texts=[r.trace(r.FRENCH)])
        absent_trace=r.scorer.score_factor_csv(x,x,trace_texts=None)
        self.assertEqual(with_trace.score,0)
        self.assertTrue(math.isclose(absent_trace.score,1,abs_tol=1e-12))
    def test_contract_override_is_real(self):
        report={c['id']:c for c in r.run()['checks']}
        self.assertEqual(report['unauthorized_dartmouth']['observed']['score'],0)
        self.assertAlmostEqual(report['explicitly_authorized_dartmouth']['observed']['score'],1)
    def test_not_real_observations(self):
        self.assertTrue(all('synthetic-audit-fixture' in u for u in (r.SEC,r.FRENCH,r.UNKNOWN)))

if __name__=='__main__':unittest.main()
