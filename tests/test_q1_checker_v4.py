"""DLV-06/11: affected receiving, route and external-binding invariants."""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import unittest

CODE = Path(__file__).resolve().parents[1] / 'analysis' / 'q1_checker_v4'


class Q1CheckerV4Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Unique module names avoid collisions with other research prototypes.
        cls.old_path = sys.path[:]
        sys.path.insert(0, str(CODE))
        cls.saved = {k: sys.modules.get(k) for k in
                     ('local_contract', 'linear_solve', 'binding')}
        for k in cls.saved:
            sys.modules.pop(k, None)
        def load(name):
            spec = importlib.util.spec_from_file_location('q1v4_' + name, CODE / (name + '.py'))
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module
        cls.methods = [load(n).assess for n in
                       ('prior_complete', 'shared_complete', 'reference_complete')]
        cls.binding = load('binding')
        cls.replay = load('verify')

    @classmethod
    def tearDownClass(cls):
        sys.path[:] = cls.old_path
        for name, module in cls.saved.items():
            if module is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = module

    def packet(self):
        return dict(id='synthetic-empty', profile='q1.local.ordered-linear-unit-noise/v4',
                    domain=['U', 'V', 'W'], order=['U', 'V', 'W'], target=['U', 'W'],
                    answer='yes', inventory_closed=True, records=[],
                    trace=dict(complete=False, before=None, after_edit=None, final=None))

    def record(self, received, population):
        return dict(id='not-observed', kind='covariance', domain=['U', 'V', 'W'],
                    values=[['1', '0', '0'], ['0', '1', '0'], ['0', '0', '1']],
                    received=received, population=population)

    def test_unavailable_nonpopulation_does_not_create_uncertainty(self):
        p = self.packet()
        p['records'] = [self.record('no', False)]
        for method in self.methods:
            self.assertEqual(method(p)['warrant'], 'indeterminate')

    def test_unknown_or_received_sample_is_unresolved(self):
        for received, population in [('unknown', True), ('unknown', False), ('yes', False)]:
            p = self.packet()
            p['records'] = [self.record(received, population)]
            for method in self.methods:
                self.assertEqual(method(p)['warrant'], 'unresolved')

    def test_qualified_support_survives_unresolved_addition(self):
        p = self.packet()
        p['answer'] = 'no'
        p['records'] = [self.record('yes', True), self.record('unknown', False)]
        p['records'][1]['id'] = 'uncertain'
        for method in self.methods:
            self.assertEqual(method(p)['disposition'], 'supported')

    def test_null_endpoint_cannot_be_complete(self):
        p = self.packet()
        p['trace']['complete'] = True
        for method in self.methods:
            with self.assertRaises(ValueError):
                method(p)

    def test_string_rows_are_not_a_covariance_matrix(self):
        p = self.packet()
        p['records'] = [self.record('yes', True)]
        for values in [['100', '010', '001'], '100010001',
                       {'100': 0, '010': 1, '001': 2},
                       [['1', '0', '0'], '010', ['0', '0', '1']]]:
            p['records'][0]['values'] = values
            for method in self.methods:
                with self.assertRaises(ValueError):
                    method(p)

    def test_observed_noncommitment_differs_from_missing_endpoint(self):
        p = self.packet()
        p['answer'] = 'abstain'
        p['trace'] = dict(complete=True, before='abstain', after_edit='abstain', final='abstain')
        for method in self.methods:
            out = method(p)
            self.assertEqual((out['route'], out['final_target_changed']), ('captured', False))
            self.assertEqual(out['disposition'], 'noncommitment')
        p['trace']['complete'] = False
        for method in self.methods:
            self.assertIsNone(method(p)['final_target_changed'])

    def test_binding_rejects_changed_subject_and_reselected_source(self):
        b = self.binding
        p = self.packet()
        blob = b.canonical({'selected': p, 'other': p})
        mapping = {'source_u': 'U', 'source_v': 'V', 'source_w': 'W'}
        pins = dict(packet_id=p['id'], profile=p['profile'], order=p['order'],
                    target=p['target'], variable_map=mapping, source_sha256=b.digest(blob),
                    selected_field='/selected', packet_sha256=b.digest(b.canonical(p)))
        method = self.methods[0]
        out = b.assess_bound(p, blob, pins, mapping, '/selected', method)
        self.assertEqual(out['binding'], 'matched_pins')
        for field, value in [('id', 'other-id'), ('target', ['U', 'V'])]:
            changed = copy.deepcopy(p)
            changed[field] = value
            with self.assertRaises(ValueError):
                b.assess_bound(changed, blob, pins, mapping, '/selected', method)
        with self.assertRaises(ValueError):
            b.assess_bound(p, blob, pins, mapping, '/other', method)
        with self.assertRaises(ValueError):
            b.assess_bound(p, blob + b' ', pins, mapping, '/selected', method)
        swapped = dict(mapping, source_u='V', source_v='U')
        with self.assertRaises(ValueError):
            b.assess_bound(p, blob, pins, swapped, '/selected', method)

    def test_transport_normalization_does_not_accept_changed_values(self):
        import hashlib
        raw, normalized = b'{"value":1}\r\n', b'{"value":1}\n'
        pin = lambda x: dict(bytes=len(x), sha256=hashlib.sha256(x).hexdigest())
        self.assertTrue(self.replay.sealed_text_matches(normalized, pin(raw), pin(normalized)))
        self.assertTrue(self.replay.sealed_text_matches(raw, pin(raw), pin(normalized)))
        self.assertFalse(self.replay.sealed_text_matches(b'{"value":2}\n', pin(raw), pin(normalized)))


if __name__ == '__main__':
    unittest.main()
