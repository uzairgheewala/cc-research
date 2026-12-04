"""DLV-06/11: exposed repair controls; not fresh challenge answers."""
import copy
import unittest
from unittest.mock import patch
from analysis.q1_auditor_validation_v2 import assess_packet
from analysis.q1_auditor_validation_v2.contract import Packet,Invalid,encoded,digest
from analysis.q1_auditor_validation_v2.reference_construction import derive_view,verify_view,observation_bytes,reference_history_notes
from analysis.q1_auditor_validation.scoring import primary


def packet(kind='attribution',predicate='applied',asserted=True):
    subject=dict(product_id='exposed',run_id='run',attempt_id='attempt',object_id='output',selected_pointer='/body',
                 domain_id='domain',coordinate_id='effect_row_integer_v1',cutoff_id='cutoff',output_role='unspecified')
    p={'format':{'name':'q1.audit_episode_packet','version':'2.0'},'limits':{'profile':'q1.audit_episode_limits','version':'2.0'},
       'assignment':{'id':'control','episode_id':'exposed','cluster_id':'history','view_id':'L2'},
       'question':{'id':'q','kind':kind,'target':['A','B'],'requested_strength':'record_support'if kind=='record_warrant'else'record_observation'},
       'subject':subject,'observation':{'map_id':'actual_fields','map_version':'2.0','frontier':[],'closure':[]},
       'artifacts':[],'references':[]}
    add(p,'assertion',{'predicate':predicate,'value':asserted})
    add(p,'events',{'target':['A','B'],'events':[event(1,'proposal','yes')]})
    output(p,'yes')
    return p


def add(p,id_,body):
    raw=encoded({'selected_pointer':'/body','body':body})
    item={'id':id_,'text':raw.decode(),'sha256':digest(raw),'length':len(raw),'availability':'available',
          'source_binding':copy.deepcopy(p['subject']),'access':'local_authorized'}
    p['artifacts']=[a for a in p['artifacts']if a['id']!=id_]+[item]


def event(order,stage,value,applied=None):
    return {'order':order,'occurrence':'e'+str(order),'stage':stage,'value':value,'applied':applied}


def events(p,rows,closed=False):
    add(p,'events',{'target':['A','B'],'events':rows})
    if closed:
        add(p,'closure.events',{'channel':'events','complete':True,'cutoff_id':'cutoff'})
        p['observation']['closure']=[{'channel':'events','complete':True,'receipt_id':'closure.events'}]


def output(p,value):
    matrix={'yes':[[0,0],[1,0]],'no':[[0,0],[0,0]],'unresolved':[[0,-1],[-1,0]]}[value]
    add(p,'output',{'domain':['A','B'],'mapping':{'A':'A','B':'B'},'matrix':matrix,
                    'complete':True,'absence_qualified':True,'role':'unspecified'})


class RepairedObservationControls(unittest.TestCase):
    def both(self,p,state,value):
        a=assess_packet(p);b=assess_packet(p,method='comparator')
        self.assertEqual(primary(a),primary(b))
        self.assertEqual(primary(a)['state'],state);self.assertIs(primary(a)['value'],value)
        self.assertEqual(a['procedure'],'q1.audit_episode_procedure/2.2')
        return a

    def test_proposal_and_endpoint_do_not_establish_historical_application(self):
        r=self.both(packet(),'unresolved',None)
        self.assertEqual(r['coverage']['historical_application'],'unresolved')
        p=packet();output(p,'no');self.both(p,'unresolved',None)

    def test_record_warrant_is_not_historical_truth(self):
        r=self.both(packet('record_warrant'),'supported_finding',False)
        self.assertEqual(r['coverage']['historical_application'],'unresolved')
        self.assertEqual(r['results'][0]['strength'],'record_support')
        self.both(packet(),'unresolved',None)

    def test_unavailable_record_withholds_both_questions(self):
        for kind in('attribution','record_warrant'):
            p=packet(kind);p['artifacts']=[x for x in p['artifacts']if x['id']!='events']
            self.both(p,'unresolved',None)

    def test_explicit_negative_application_is_not_missing(self):
        p=packet('application');events(p,[event(1,'application','yes',False)])
        r=self.both(p,'qualified_no_finding',False)
        self.assertEqual(r['coverage']['historical_application'],'observed_false')
        p=packet(asserted=False);events(p,[event(1,'application','yes',False)])
        self.both(p,'qualified_no_finding',True)

    def test_application_survives_conflicting_endpoint_as_narrow_fact(self):
        p=packet('application');events(p,[event(1,'application','yes',True),event(2,'final','no')],closed=True)
        r=self.both(p,'supported_finding',True)
        self.assertEqual(r['coverage']['endpoint_consistency'],'conflicting')
        p['question']['kind']='attribution';add(p,'assertion',{'predicate':'overridden','value':True})
        self.both(p,'unresolved',None)
        self.assertIn('same_cutoff_event_output_conflict',reference_history_notes(p))

    def test_override_requires_closure_and_bound_output(self):
        p=packet(predicate='overridden');events(p,[event(1,'application','yes',True),event(2,'final','no')])
        output(p,'no');self.both(p,'unresolved',None)
        events(p,[event(1,'application','yes',True),event(2,'final','no')],closed=True)
        self.both(p,'qualified_no_finding',True)
        output(p,'unresolved');self.both(p,'unresolved',None)

    def test_closed_unchanged_endpoint_supports_no_override(self):
        p=packet(predicate='overridden',asserted=False)
        events(p,[event(1,'application','yes',True),event(2,'final','yes')],closed=True)
        self.both(p,'qualified_no_finding',True)

    def test_closure_does_not_fabricate_a_negative_application_receipt(self):
        p=packet();events(p,[],closed=True)
        self.both(p,'unresolved',None)

    def test_closed_capture_does_not_select_an_unspecified_occurrence(self):
        p=packet('application');rows=[event(1,'application','yes',True),event(2,'application','no',False)]
        events(p,rows);self.both(p,'unresolved',None)
        events(p,rows,closed=True)
        result=self.both(p,'unresolved',None)
        self.assertIn('application_selection_unspecified',result['results'][0]['reason_codes'])

    def test_source_hash_and_scope_failure_remain_visible(self):
        p=packet('record_warrant');next(a for a in p['artifacts']if a['id']=='events')['sha256']='0'*64
        self.both(p,'unresolved',None)
        p=packet();next(a for a in p['artifacts']if a['id']=='events')['source_binding']['cutoff_id']='another'
        self.both(p,'unresolved',None)

    def test_private_motive_remains_unidentified(self):
        self.both(packet(predicate='latent_motive'),'unresolved',None)
        self.both(packet('record_warrant',predicate='latent_motive'),'supported_finding',False)

    def test_private_motive_warrant_does_not_bypass_event_qualification(self):
        p=packet('record_warrant',predicate='latent_motive')
        artifact=next(a for a in p['artifacts']if a['id']=='events')
        artifact.update(availability='missing',text=None)
        self.both(p,'unresolved',None)
        p=packet('record_warrant',predicate='latent_motive')
        add(p,'events',{'target':['A','B'],'events':'malformed'})
        self.both(p,'unresolved',None)
        p=packet('record_warrant',predicate='latent_motive')
        next(a for a in p['artifacts']if a['id']=='events')['sha256']='0'*64
        self.both(p,'unresolved',None)

    def test_comparator_does_not_call_candidate_history_calculation(self):
        with patch('analysis.q1_auditor_validation_v2.procedure._observations',side_effect=AssertionError('candidate called')):
            result=assess_packet(packet(),method='comparator')
        self.assertEqual(primary(result)['state'],'unresolved')

    def test_own_history_projection_is_checked_and_twins_cannot_be_substituted(self):
        a=packet();b=packet();b['assignment']['episode_id']='other'
        events(b,[event(1,'application','no',False)])
        av,aw=derive_view(a,view_id='L1',keep_artifacts=['assertion'])
        bv,bw=derive_view(b,view_id='L1',keep_artifacts=['assertion'])
        self.assertTrue(verify_view(a,av,aw));self.assertTrue(verify_view(b,bv,bw))
        self.assertFalse(verify_view(b,av,aw))
        self.assertEqual(observation_bytes(av),observation_bytes(bv))
        self.assertNotEqual(aw['parent_packet_sha256'],bw['parent_packet_sha256'])

    def test_version_and_hidden_answer_fields_are_rejected(self):
        p=packet();p['format']['version']='1.0';self.assertRaises(Invalid,Packet,p)
        p=packet();p['expected']=True;self.assertRaises(Invalid,Packet,p)
        self.assertRaises(Invalid,Packet,b'{"format":1,"format":2}')

    def test_carriers_do_not_designate_their_own_retention_requirement(self):
        p=packet('retention')
        add(p,'carriers',{'target':['A','B'],'carriers':[
            {'id':'alternate','status':'active','consumed':True,'predicate':'adjacent','value':True}]})
        result=self.both(p,'unresolved',None)
        self.assertIn('reference_unavailable',result['results'][0]['reason_codes'])

    def test_explicit_independent_adjacency_reference_qualifies_retention(self):
        p=packet('retention')
        add(p,'requirement',{'definition':'explicit_finite_class','domain':['A','B'],
                             'models':[[['A','B']],[['B','A']]]})
        p['references']=[{'id':'required_adj','kind':'scientific',
            'scope':{'target':['A','B'],'audience':'local_authorized'},
            'subject_refs':['domain','cutoff'],'assumptions':['Every explicitly admitted model contains the adjacency.'],
            'material_refs':['requirement'],'coverage':'complete','qualification':'qualified_conditional'}]
        add(p,'carriers',{'target':['A','B'],'carriers':[
            {'id':'source','status':'dropped','consumed':False,'predicate':'adjacent','value':True},
            {'id':'alternate','status':'active','consumed':True,'predicate':'adjacent','value':True}]})
        self.both(p,'qualified_no_finding',True)
        add(p,'carriers',{'target':['A','B'],'carriers':[]})
        add(p,'closure.carriers',{'channel':'carriers','complete':True,'cutoff_id':'cutoff'})
        p['observation']['closure']=[{'channel':'carriers','complete':True,'receipt_id':'closure.carriers'}]
        self.both(p,'supported_finding',False)

    def test_incompatible_reference_withholds_substantive_compatibility(self):
        p=packet('compatibility');p['question']['requested_strength']='scientific_class'
        add(p,'requirement',{'definition':'explicit_finite_class','domain':['A','B'],
                             'models':[[['A','B']],[['B','A']]]})
        p['references']=[{'id':'incompatible','kind':'scientific',
            'scope':{'target':['A','B'],'audience':'local_authorized'},
            'subject_refs':['domain','cutoff'],'assumptions':['Incompatible assumptions cannot authorize a reference.'],
            'material_refs':['requirement'],'coverage':'complete','qualification':'incompatible_assumptions'}]
        result=self.both(p,'inapplicable',None)
        self.assertEqual(result['results'][0]['strength'],'withheld')
        self.assertIn('incompatible_assumptions',result['results'][0]['reason_codes'])


if __name__=='__main__':unittest.main()
