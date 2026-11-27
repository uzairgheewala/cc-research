"""DLV-06/11: v2 wire preserves v1 record bounds and separates the query role."""
import copy
from analysis.q1_auditor_validation.contract import (
    Packet as OriginalPacket, Invalid, encoded, digest, exact, known,
)
from analysis.q1_prospective_audit.contract import loads

FORMAT = {'name':'q1.audit_episode_packet','version':'2.0'}
LIMITS = {'profile':'q1.audit_episode_limits','version':'2.0'}
PROCEDURE = 'q1.audit_episode_procedure/2.0'


class Packet(OriginalPacket):
    """Validate using the unchanged bounded codec; no paths or keys are followed."""
    def __init__(self, raw):
        try:
            original = loads(raw.decode('utf-8') if isinstance(raw,bytes) else raw) if isinstance(raw,(str,bytes)) else copy.deepcopy(raw)
            if not isinstance(original,dict) or original.get('format') != FORMAT or original.get('limits') != LIMITS:
                raise Invalid('packet_version')
            if original.get('observation',{}).get('map_version') != '2.0':
                raise Invalid('observation_version')
            wire = raw if isinstance(raw,bytes) else raw.encode('utf-8') if isinstance(raw,str) else encoded(raw)
            translated = copy.deepcopy(original)
            translated['format']['version']='1.0'
            translated['limits']['version']='1.0'
            translated['observation']['map_version']='1.0'
            if translated['question']['kind']=='record_warrant':
                if translated['question']['requested_strength']!='record_support':
                    raise Invalid('question_strength')
                translated['question']['kind']='attribution'
                translated['question']['requested_strength']='record_observation'
            super().__init__(translated)
            self.value=original
            self.subject=original['subject']
            self.question=original['question']
            self.wire=wire
        except Invalid:
            raise
        except (ValueError,TypeError,KeyError,AttributeError,UnicodeError,RecursionError):
            raise Invalid('packet_grammar') from None

    def result(self,*args,**kwargs):
        result=super().result(*args,**kwargs)
        result['format']['version']='2.0'
        result['procedure']=PROCEDURE
        return result


def upgrade(packet):
    """Explicit version migration, not a claim that an old result was corrected."""
    value=copy.deepcopy(packet)
    value['format']=copy.deepcopy(FORMAT)
    value['limits']=copy.deepcopy(LIMITS)
    value['observation']['map_version']='2.0'
    return value
