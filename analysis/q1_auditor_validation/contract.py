"""Exact bounded episode sidecar; input facts never come from a hidden key."""
import hashlib
import json
import re
from analysis.q1_prospective_audit.contract import loads, select, CaseError

FORMAT = {'name': 'q1.audit_episode_packet', 'version': '1.0'}
LIMITS = {'profile': 'q1.audit_episode_limits', 'version': '1.0'}
SUBJECT = set('product_id run_id attempt_id object_id selected_pointer domain_id coordinate_id cutoff_id output_role'.split())
KINDS = {'association','compatibility','support','application','attribution','retention','dependency','role','execution','structure'}
STRENGTH = {k: 'record_observation' for k in KINDS}
STRENGTH.update(compatibility='scientific_class',support='record_support',dependency='conditional_dependency')
ID = re.compile(r'[A-Za-z0-9_.-]{1,100}\Z')


def encoded(v):
    return json.dumps(v, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode('utf-8')


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def exact(v, keys):
    return type(v) is dict and set(v) == set(keys.split())


class Invalid(ValueError):
    pass


def need(ok, code):
    if not ok:
        raise Invalid(code)


class Packet:
    def __init__(self, raw):
        try:
            self.value = loads(raw.decode('utf-8') if isinstance(raw, bytes) else raw) if isinstance(raw, (str,bytes)) else raw
            self.wire = raw if isinstance(raw,bytes) else raw.encode('utf-8') if isinstance(raw,str) else encoded(raw)
            p = self.value
            need(len(encoded(p)) <= 1048576, 'packet_size')
            need(exact(p,'format assignment question subject observation artifacts references limits'), 'packet_fields')
            need(p['format'] == FORMAT and p['limits'] == LIMITS, 'packet_version')
            need(exact(p['assignment'],'id episode_id cluster_id view_id'), 'assignment')
            need(all(type(v) is str and ID.fullmatch(v) for v in p['assignment'].values()), 'assignment_id')
            need(p['assignment']['view_id'] in ('L0','L1','L2'), 'view')
            q=p['question']
            need(exact(q,'id kind target requested_strength') and q['kind'] in KINDS, 'question')
            need(type(q['id']) is str and ID.fullmatch(q['id']), 'question_id')
            need(type(q['target']) is list and len(q['target']) == 2 and len(set(q['target'])) == 2
                 and all(type(v) is str and 0<len(v)<=128 for v in q['target']), 'target')
            need(q['requested_strength'] == STRENGTH[q['kind']], 'question_strength')
            s=p['subject']
            need(type(s) is dict and set(s)==SUBJECT and all(type(v) is str and 0<len(v)<=256 for v in s.values()), 'subject')
            need(s['output_role'] in ('unspecified','representative','identified_fact','partial','dag'), 'output_role')
            need(s['selected_pointer'].startswith('/'), 'pointer')
            o=p['observation']
            need(exact(o,'map_id map_version frontier closure') and o['map_version']=='1.0', 'observation')
            need(type(o['map_id']) is str and len(o['map_id'])<=100, 'observation_id')
            need(type(o['frontier']) is list and len(o['frontier'])<=32
                 and all(type(v) is str and len(v)<=128 for v in o['frontier']), 'frontier')
            need(type(o['closure']) is list and len(o['closure'])<=8, 'closure')
            for c in o['closure']:
                need(exact(c,'channel complete receipt_id') and type(c['complete']) is bool
                     and c['channel'] in ('events','carriers') and type(c['receipt_id']) is str, 'closure_record')
            need(len({c['channel'] for c in o['closure']})==len(o['closure']), 'duplicate_closure')
            need(type(p['artifacts']) is list and len(p['artifacts'])<=16, 'artifacts')
            ids=[]
            for a in p['artifacts']:
                need(exact(a,'id text sha256 length availability source_binding access'), 'artifact_fields')
                need(type(a['id']) is str and ID.fullmatch(a['id']), 'artifact_id')
                ids.append(a['id'])
                need(type(a['sha256']) is str and re.fullmatch('[0-9a-f]{64}',a['sha256']), 'artifact_pin')
                need(type(a['length']) is int and 0<=a['length']<=262144, 'artifact_length')
                need(a['availability'] in ('available','missing') and a['access'] in ('local_authorized','restricted'), 'artifact_access')
                need((a['availability']=='missing' and a['text'] is None) or
                     (a['availability']=='available' and type(a['text']) is str and len(a['text'].encode())<=262144), 'artifact_text')
                need(type(a['source_binding']) is dict and set(a['source_binding'])==SUBJECT, 'artifact_binding')
            need(len(set(ids))==len(ids),'duplicate_artifact')
            need(type(p['references']) is list and len(p['references'])<=8, 'references')
            refs=[]
            for r in p['references']:
                need(exact(r,'id kind scope subject_refs assumptions material_refs coverage qualification'), 'reference_fields')
                need(type(r['id']) is str and ID.fullmatch(r['id']), 'reference_id')
                refs.append(r['id'])
                need(r['kind'] in ('scientific','designated_support','observation','dependency'), 'reference_kind')
                need(exact(r['scope'],'target audience'), 'reference_scope')
                need(type(r['subject_refs']) is list and type(r['assumptions']) is list and len(r['assumptions'])<=32
                     and all(type(x) is str and len(x)<=512 for x in r['assumptions']), 'reference_argument')
                need(type(r['material_refs']) is list and len(r['material_refs'])<=8
                     and all(type(x) is str for x in r['material_refs']), 'reference_material')
                need(r['coverage'] in ('complete','partial') and r['qualification'] in
                     ('qualified_conditional','incomplete','conflicting','incompatible_assumptions','unavailable'), 'reference_qualification')
            need(len(set(refs))==len(refs), 'duplicate_reference')
            self.subject=s;self.question=q;self.artifacts={a['id']:a for a in p['artifacts']}
            self.issues={};self.used=set();self.kernel_calls=0;self.native_evaluations=0
        except Invalid:
            raise
        except (CaseError,ValueError,TypeError,KeyError,RecursionError,UnicodeError):
            raise Invalid('packet_grammar') from None

    def read(self, id_):
        self.used.add(id_)
        a=self.artifacts.get(id_)
        if a is None:return None,'artifact_unavailable'
        if a['access']!='local_authorized':return None,'restricted'
        if a['availability']!='available':return None,'artifact_unavailable'
        raw=a['text'].encode()
        if len(raw)!=a['length'] or digest(raw)!=a['sha256']:return None,'artifact_pin_mismatch'
        if a['source_binding']!=self.subject:return None,'source_binding_mismatch'
        try:
            box=loads(a['text'])
            if not exact(box,'selected_pointer body'):return None,'artifact_grammar'
            if box['selected_pointer']!=self.subject['selected_pointer']:return None,'selected_field_mismatch'
            return select(box,box['selected_pointer']),None
        except (CaseError,ValueError,KeyError,IndexError,TypeError):return None,'selected_field_unavailable'

    def closed(self, channel):
        rows=[x for x in self.value['observation']['closure'] if x['channel']==channel]
        if len(rows)!=1 or not rows[0]['complete']:return False
        body,issue=self.read(rows[0]['receipt_id'])
        return not issue and body=={'channel':channel,'complete':True,'cutoff_id':self.subject['cutoff_id']}

    def result(self, predicate, value=None, state='unresolved', reasons=(), coverage=None):
        if state in ('unresolved','inapplicable','input_rejected','instrument_failed','not_delivered'):
            strength='withheld'
        else:strength=self.question['requested_strength']
        return {'format':{'name':'q1.audit_episode_account','version':'1.0'},
                'assignment':self.value['assignment'],'procedure':'q1.audit_episode_procedure/1.0',
                'input_digest':digest(self.wire), 'delivery':'delivered',
                'results':[{'question_id':self.question['id'],'state':state,
                            'proposition':{'predicate':predicate,'value':value,'target':self.question['target']},
                            'strength':strength,'reference_ids':[r['id'] for r in self.value['references']],
                            'evidence_ids':sorted(self.used),'assumptions':[a for r in self.value['references'] for a in r['assumptions']],
                            'reason_codes':list(reasons),'limitations':['Conditional on supplied source authority and named observations; no latent cause or universal guarantee.'],
                            'cutoff_id':self.subject['cutoff_id']}],
                'coverage':dict(coverage or {},kernel_calls=self.kernel_calls,native_function_evaluations=self.native_evaluations),
                'failures':[],'report_refs':[]}


def known(p, predicate, value, *, reasons=(), coverage=None):
    positive_finding = predicate in ('applied','dependent')
    state='supported_finding' if value==positive_finding else 'qualified_no_finding'
    return p.result(predicate,value,state,reasons,coverage)


def legacy(p, profile, bodies, task, domain, method):
    from analysis.q1_prospective_audit import assess
    p.kernel_calls+=1
    need(p.kernel_calls<=5, 'kernel_budget')
    binding={'subject':p.subject['object_id'],'product':p.subject['product_id'],
             'cutoff':p.subject['cutoff_id'],'domain':domain}
    sources=[]
    for id_,body in bodies.items():
        text=encoded(dict(binding,payload=body)).decode()
        sources.append({'id':id_,'text':text,'expected_sha256':digest(text.encode()),'expected_length':len(text.encode())})
    case={'format':{'name':'q1.passive_audit_case','version':'1.0.0'},'case_id':'i'+digest(encoded(p.value['assignment']))[:32],
          'question_id':'q'+digest(p.question['id'].encode())[:32],'profile':profile,'binding':binding,'sources':sources,'task':task}
    return assess(case,method=method)
