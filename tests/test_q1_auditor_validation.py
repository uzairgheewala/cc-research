"""DLV-06/11: exposed normative controls, never the future fresh challenge key."""
import copy
import unittest
from analysis.q1_auditor_validation import assess_packet
from analysis.q1_auditor_validation.contract import Packet, Invalid, encoded, digest, STRENGTH
from analysis.q1_auditor_validation.scoring import primary, enclosure


def case(kind='compatibility',matrix=None,models=None):
    names=['A','B'];target=names[:]
    subject=dict(product_id='dev',run_id='run',attempt_id='try',object_id='graph',selected_pointer='/body',
                 domain_id='domain',coordinate_id='effect_row_integer_v1',cutoff_id='cutoff',output_role='unspecified')
    p={'format':{'name':'q1.audit_episode_packet','version':'1.0'},
       'assignment':{'id':'exposed','episode_id':'development','cluster_id':'logical','view_id':'L2'},
       'question':{'id':'q','kind':kind,'target':target,'requested_strength':STRENGTH[kind]},
       'subject':subject,'observation':{'map_id':'view','map_version':'1.0','frontier':[],'closure':[]},
       'artifacts':[],'references':[],'limits':{'profile':'q1.audit_episode_limits','version':'1.0'}}
    add(p,'output',{'domain':names,'mapping':dict(zip(names,names)), 'matrix':matrix if matrix is not None else[[0,-1],[-1,0]],
                    'complete':True,'absence_qualified':True,'role':'unspecified'})
    add(p,'models',{'domain':names,'models':models if models is not None else[[['A','B']],[['B','A']]],'definition':'explicit_finite_class'})
    ref(p,'scientific','models')
    return p


def add(p,id_,body):
    text=encoded({'selected_pointer':p['subject']['selected_pointer'],'body':body}).decode()
    row={'id':id_,'text':text,'sha256':digest(text.encode()),'length':len(text.encode()),'availability':'available',
         'source_binding':copy.deepcopy(p['subject']),'access':'local_authorized'}
    p['artifacts']=[r for r in p['artifacts']if r['id']!=id_]+[row]


def ref(p,kind,id_):
    p['references'].append({'id':kind,'kind':kind,'scope':{'target':p['question']['target'],'audience':'local_authorized'},
        'subject_refs':['domain','cutoff'],'assumptions':['Explicit finite conditional reference, not a hidden scientific world.'],
        'material_refs':[id_],'coverage':'complete','qualification':'qualified_conditional'})


def closed(p,channel):
    id_='closure.'+channel
    add(p,id_,{'channel':channel,'complete':True,'cutoff_id':'cutoff'})
    p['observation']['closure'].append({'channel':channel,'complete':True,'receipt_id':id_})


class AuditorControls(unittest.TestCase):
    def both(self,p,state,value):
        a=assess_packet(p);b=assess_packet(p,method='comparator')
        self.assertEqual(primary(a),primary(b))
        self.assertEqual(primary(a)['state'],state);self.assertIs(primary(a)['value'],value)
        self.assertLessEqual(a['coverage']['kernel_calls'],5)
        return a

    def test_absence_violates_required_adjacency_but_orientation_representative_does_not(self):
        self.both(case(matrix=[[0,0],[0,0]]),'supported_finding',False)
        self.both(case(matrix=[[0,0],[1,0]]),'qualified_no_finding',True)

    def test_unknown_output_is_not_an_empty_graph(self):
        p=case();body={'domain':['A','B'],'mapping':{'A':'A','B':'B'},'matrix':[[0,None],[None,0]],
                      'complete':False,'absence_qualified':False,'role':'unspecified'}
        add(p,'output',body);self.both(p,'qualified_no_finding',True)

    def test_empty_class_does_not_vacuously_entail_anything(self):
        self.both(case(models=[]),'inapplicable',None)

    def test_truth_and_designated_support_are_independent(self):
        p=case('support',matrix=[[0,0],[1,0]],models=[[['A','B']]])
        add(p,'support_models',{'domain':['A','B'],'models':[[['A','B']],[['B','A']]],'definition':'explicit_finite_class'})
        ref(p,'designated_support','support_models');r=self.both(p,'supported_finding',False)
        self.assertEqual(r['coverage']['truth'],'agrees');self.assertEqual(r['coverage']['support'],'not_warranted')
        p['references'][0]['qualification']='unavailable';self.both(p,'supported_finding',False)

    def test_application_cannot_be_inferred_from_proposal_or_final(self):
        p=case('application')
        add(p,'events',{'target':['A','B'],'events':[{'order':1,'occurrence':'proposal','stage':'proposal','value':'yes','applied':None},
            {'order':2,'occurrence':'final','stage':'final','value':'yes','applied':None}]})
        self.both(p,'unresolved',None)

    def test_actual_application_and_later_override_need_bound_closure(self):
        p=case('application')
        add(p,'events',{'target':['A','B'],'events':[{'order':1,'occurrence':'ap1','stage':'application','value':'yes','applied':True},
            {'order':2,'occurrence':'ap2','stage':'application','value':'no','applied':True},
            {'order':3,'occurrence':'f','stage':'final','value':'yes','applied':None}]})
        a=self.both(p,'supported_finding',True);self.assertIsNone(a['coverage']['overwritten'])
        closed(p,'events');a=self.both(p,'supported_finding',True);self.assertIs(a['coverage']['overwritten'],True)

    def test_no_trace_identifies_a_private_motive(self):
        p=case('attribution');add(p,'assertion',{'predicate':'latent_motive','value':True})
        self.both(p,'supported_finding',False)

    def test_another_consumed_carrier_can_preserve_information(self):
        p=case('retention');add(p,'carriers',{'target':['A','B'],'carriers':[
            {'id':'semantic','status':'dropped','consumed':False,'predicate':'adjacent','value':True},
            {'id':'statistical','status':'active','consumed':True,'predicate':'adjacent','value':True}]})
        self.both(p,'qualified_no_finding',True)
        add(p,'carriers',{'target':['A','B'],'carriers':[]});self.both(p,'unresolved',None)
        closed(p,'carriers');self.both(p,'supported_finding',False)

    def test_duplicate_or_malformed_carrier_is_not_hidden_by_first_positive(self):
        p=case('retention');c={'id':'same','status':'active','consumed':True,'predicate':'adjacent','value':True}
        add(p,'carriers',{'target':['A','B'],'carriers':[c,c]});self.both(p,'unresolved',None)

    def test_identified_fact_promise_is_not_inferred_from_an_arrow(self):
        p=case('role',matrix=[[0,0],[1,0]]);self.both(p,'qualified_no_finding',True)
        p['subject']['output_role']='identified_fact'
        for a in p['artifacts']:a['source_binding']['output_role']='identified_fact'
        add(p,'output',{'domain':['A','B'],'mapping':{'A':'A','B':'B'},'matrix':[[0,0],[1,0]],'complete':True,
                        'absence_qualified':True,'role':'identified_fact'})
        self.both(p,'supported_finding',False)

    def test_source_and_selected_field_mismatches_are_named_not_scientific_truth(self):
        p=case('association');p['artifacts'][0]['source_binding']['run_id']='another'
        self.both(p,'supported_finding',False)
        p=case('association');p['artifacts'][0]['availability']='missing';p['artifacts'][0]['text']=None
        self.both(p,'unresolved',None)

    def test_no_execution_and_lost_capture_are_not_false_scientific_outputs(self):
        p=case('execution');add(p,'execution',{'state':'not_run','opportunity':False});self.both(p,'inapplicable',False)
        add(p,'execution',{'state':'capture_lost','opportunity':True});self.both(p,'supported_finding',False)

    def test_grammar_rejects_hidden_keys_and_overstrength_before_inference(self):
        p=case();p['expected']='preferred';self.assertRaises(Invalid,Packet,p)
        p=case();p['question']['requested_strength']='mental_cause';self.assertRaises(Invalid,Packet,p)
        self.assertRaises(Invalid,Packet,b'{"format":1,"format":2}')

    def test_enclosures_preserve_missing(self):
        self.assertEqual(enclosure([True,None,False])['upper'],2)
        self.assertEqual(enclosure([True,None,False])['lower'],1)


if __name__=='__main__':unittest.main()
