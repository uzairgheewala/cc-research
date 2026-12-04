"""DLV-06/11: own-episode projection witnesses, not an answer-key generator."""
import copy
from .contract import Packet,encoded,digest


def observation_bytes(packet):
    """Assignment labels are excluded; every evidence/subject/question byte stays."""
    value=copy.deepcopy(packet)
    value.pop('assignment',None)
    return encoded(value)


def derive_view(full, *, view_id, keep_artifacts):
    """Derive this episode's literal deletion view; never borrow its twin's full."""
    Packet(full)
    if view_id not in('L0','L1','L2'):raise ValueError('view_id')
    if type(keep_artifacts)is not list or len(set(keep_artifacts))!=len(keep_artifacts):raise ValueError('artifact_selection')
    available={a['id']for a in full['artifacts']}
    if not set(keep_artifacts)<=available:raise ValueError('unknown_artifact')
    view=copy.deepcopy(full)
    view['assignment']['view_id']=view_id
    view['assignment']['id']=full['assignment']['id']+'.'+view_id
    view['artifacts']=[a for a in view['artifacts']if a['id']in keep_artifacts]
    view['references']=[r for r in view['references']if set(r['material_refs'])<=set(keep_artifacts)]
    view['observation']['closure']=[c for c in view['observation']['closure']if c['receipt_id']in keep_artifacts]
    view['observation']['frontier']=list(keep_artifacts)
    Packet(view)
    witness={'parent_episode_id':full['assignment']['episode_id'],'parent_packet_sha256':digest(encoded(full)),
             'projected_packet_sha256':digest(encoded(view)),'kept_artifacts':keep_artifacts[:],
             'kind':'own_episode_literal_artifact_deletion_v2','not_a_reference_key':True}
    return view,witness


def verify_view(full,view,witness):
    if witness['parent_episode_id']!=full['assignment']['episode_id']:return False
    rebuilt,expected=derive_view(full,view_id=view['assignment']['view_id'],keep_artifacts=witness['kept_artifacts'])
    return rebuilt==view and expected==witness


def reference_history_notes(packet):
    """Describe qualification defects independently of the candidate's verdict."""
    p=Packet(packet)
    notes=[]
    events,error=p.read('events')
    output,out_error=p.read('output')
    if not error and isinstance(events,dict)and isinstance(events.get('events'),list):
        finals=[e for e in events['events']if isinstance(e,dict)and e.get('stage')=='final']
        if finals and not out_error and isinstance(output,dict):
            try:
                names=[output['mapping'][x]for x in output['domain']]
                a,b=map(names.index,p.question['target'])
                forward,reverse=output['matrix'][b][a],output['matrix'][a][b]
                mark='yes'if(forward,reverse)==(1,0)else'no'if(forward,reverse)==(0,0)and output['complete']and output['absence_qualified']else'unresolved'
                if finals[-1].get('value')in('yes','no')and mark in('yes','no')and finals[-1]['value']!=mark:
                    notes.append('same_cutoff_event_output_conflict')
                elif mark=='unresolved':notes.append('endpoint_not_definite')
            except(KeyError,ValueError,IndexError,TypeError):notes.append('endpoint_unqualified')
    execution,e=p.read('execution')
    if not e and isinstance(execution,dict)and(execution.get('state')=='not_run'or execution.get('opportunity')is False):
        notes.append('execution_inapplicable_not_qualified_opportunity')
    for ref in packet['references']:
        if ref['kind']!='scientific':continue
        for material in ref['material_refs']:
            model,e=p.read(material)
            if not e and isinstance(model,dict)and model.get('models')==[]:
                notes.append('empty_reference_class_not_no_opportunity')
    return notes
