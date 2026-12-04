"""DLV-06/11: conditional studies and honest review/release prerequisites."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parents[1] / 'docs' / 'paper' / 'final'
spec = importlib.util.spec_from_file_location('q1_action_planner', HERE / 'check_action_dag.py')
planner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(planner)


class Q1ActionDagTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((HERE / 'Q1_ACTION_DAG.json').read_text(encoding='utf8'))

    def test_existing_evidence_has_no_native_requirement(self):
        p = planner.plan(self.data, 'existing_evidence')
        self.assertNotIn('NATIVE', p['order'])
        self.assertNotIn('DIAG', p['order'])
        self.assertIn('HREVIEW', p['order'])
        self.assertIn('RAW', p['order'])
        self.assertIn('BUILD', p['order'])

    def test_selected_study_cannot_return_early(self):
        for mode, required in [('prospective_audit', 'NATIVE'), ('targeted_diagnostic', 'DIAG')]:
            p = planner.plan(self.data, mode)
            self.assertIn(required, p['blocked']['RETURN'])
            self.assertNotIn('RETURN', p['ready'])
        p = planner.plan(self.data, 'prospective_audit', diagnostic_subset=True)
        self.assertIn('DIAG', p['blocked']['RETURN'])

    def test_repair_has_no_release_or_integration_route(self):
        p = planner.plan(self.data, 'scientific_repair')
        self.assertNotIn('RELEASE', p['order'])
        self.assertNotIn('INTEGRATE', p['order'])
        self.assertIn('REPAIR', p['blocked']['RETURN'])

    def test_prepared_human_packet_does_not_complete_review(self):
        p = planner.plan(self.data, 'existing_evidence')
        completed = set(p['order']) - {'HREVIEW', 'RELEASE'}
        p = planner.plan(self.data, 'existing_evidence', completed)
        self.assertEqual(p['blocked']['RELEASE'], ['HREVIEW'])
        self.assertFalse(p['release_completed'])

    def test_cycle_and_unearned_completion_are_rejected(self):
        bad = copy.deepcopy(self.data)
        bad['nodes'][0]['depends_on'] = ['RELEASE']
        with self.assertRaises(ValueError):
            planner.plan(bad, 'existing_evidence')
        with self.assertRaises(ValueError):
            planner.plan(self.data, 'existing_evidence', ['RELEASE'])
        with self.assertRaises(ValueError):
            planner.plan(self.data, 'existing_evidence', ['NATIVE'])


if __name__ == '__main__':
    unittest.main()
