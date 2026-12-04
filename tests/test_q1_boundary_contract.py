"""Exposed response/compiler/admission controls, not new model outcomes."""
import copy
import unittest
from analysis.q1_boundary_contract.messages import PATCH,variant,assignment
from analysis.q1_boundary_contract.compiler import parse,compile_pair,expected_authority
from analysis.q1_boundary_contract.resources import admitted,usage_bill,pace_ns,SERVED


def body():
    text='Existing explanation stays exact.\nDoes X directly affect Y?\n'+PATCH[0][0]+PATCH[1][0]+'Your response should be in the following format:\n'+PATCH[2][0]+'Your response:\n'
    return {'model':'gpt-6.1-terra','temperature':.8,'messages':[{'role':'system','content':'You are a helpful assistant for causal inference.'},{'role':'user','content':text}]}


class BoundaryControls(unittest.TestCase):
    def test_only_three_spans_change_and_native_body_unchanged(self):
        b=body();before=copy.deepcopy(b);out,receipt=variant(b,'ternary')
        self.assertEqual(b,before);self.assertTrue(receipt['explanation_and_non_treatment_exact'])
        self.assertEqual(out['messages'][0],b['messages'][0]);self.assertEqual(variant(b,'binary')[0],b)
        b['messages'][1]['content']+=' '+PATCH[0][0]
        self.assertRaises(ValueError,variant,b,'ternary')

    def test_native_yes_precedence_and_exact_unknown_only(self):
        self.assertEqual(parse('<No> then <Yes>','binary')['value'],1)
        self.assertIsNone(parse('<Unknown>','binary')['value'])
        self.assertEqual(parse(' <Unknown>\n','ternary')['value'],-1)
        self.assertEqual(parse('<Unknown> but No','ternary')['value'],0)
        self.assertTrue(parse('not sure','ternary')['semantic_reading_required'])

    def test_compilation_is_ordered_constraint_not_graph_coordinate(self):
        m=[[-1,-1,0],[-1,-1,1],[0,0,-1]]
        out,r=compile_pair(m,[0,1],['<Yes>','<No>'],'binary')
        self.assertEqual(out[0][1],1);self.assertEqual(out[1][0],0)
        self.assertEqual(out[1][2],m[1][2]);self.assertTrue(r['outside_pair_exact'])
        self.assertIn(['A','B'],expected_authority(out,['A','B','C'])['required'])

    def test_ablation_costs_and_missing_pair_are_retained(self):
        m=[[-1,-1],[-1,-1]]
        a,_=compile_pair(m,[0,1],['<Yes>','<No>'],'binary','never_forbid')
        z,_=compile_pair(m,[0,1],['<Yes>','<No>'],'binary','always_abstain')
        self.assertEqual(a, [[-1,1],[-1,-1]]);self.assertEqual(z,m)
        self.assertIsNone(compile_pair(m,[0,1],['<Yes>',None],'binary')[0])

    def test_full_cover_and_unknown_fence(self):
        self.assertTrue(admitted(physical=39,known=3194880,unknown=0,active=0,held=False))
        for kw in [{'physical':40},{'unknown':1},{'active':1},{'held':True},{'known':4000001}]:
            p=dict(physical=0,known=0,unknown=0,active=0,held=False);p.update(kw);self.assertFalse(admitted(**p))
        bill=usage_bill({'model':SERVED,'usage':{'prompt_tokens':16384,'completion_tokens':4096}})
        self.assertEqual(bill['conservative_cover_microUSD'],81920)
        self.assertRaises(ValueError,usage_bill,{'model':SERVED,'usage':{'prompt_tokens':16385,'completion_tokens':1}})

    def test_exact40_and_counterbalance(self):
        blocks=[{'id':str(i),'units':[{'id':str(i)+'a'},{'id':str(i)+'b'}]}for i in range(5)]
        rows=assignment(blocks,permutation=[4,3,2,1,0]);self.assertEqual(len(rows),40)
        self.assertEqual([r['arm']for r in rows[:8]],['binary','binary','ternary','ternary','ternary','ternary','binary','binary'])

    def test_four_starts_per_rolling_minute(self):
        self.assertEqual(pace_ns([0,1,2,3],4),60000000000-4)
        self.assertEqual(pace_ns([0,1,2,3],60000000000),0)


if __name__=='__main__':unittest.main()
