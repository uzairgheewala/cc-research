"""DLV-06/11: derive native diagnostic measurements from retained numeric objects."""
import importlib.util,json
from fractions import Fraction
from pathlib import Path

def check(here=None):
    here=Path(here or Path(__file__).resolve().parent)
    spec=importlib.util.spec_from_file_location('q1_boundary_derivation',here/'derive_boundary_objects.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    source=json.loads((here/'boundary_numeric_objects.json').read_text(encoding='utf8'))
    result=module.derive(source)
    saved=json.loads((here/'boundary-derivation.json').read_text(encoding='utf8'))
    if result!=saved:raise ValueError('changed boundary derivation')
    if result['unknowns']:raise ValueError('unresolved boundary arithmetic')
    completion=json.loads((here/'completion-evidence.json').read_text(encoding='utf8'))['b']
    for arm in ('binary','ternary'):
        a=result['summary'][arm];b=completion['methods'][arm]
        for derived,measured in [('unsupported_new_target_constraints','unsupported_constraints'),('supported_new_target_constraints','warranted_constraints'),('incompatible_actual_graphs','incompatible_graphs'),('assigned_actual_graphs','actual_graphs')]:
            if a[derived]!=b[measured]:raise ValueError('boundary independently derived '+arm+' '+derived)
    for derived,measured in [('numeric_endpoints','endpoints'),('shams_equal','shams'),('suppression_graphs_equal','suppression_graph_ties'),('paired_compatibility_improvements','adjacency_recoveries')]:
        if result['aggregate'][derived]!=completion['stats'][measured]:raise ValueError('boundary '+derived)
    for key,n in json.loads((here/'numbers.json').read_text(encoding='utf8'))['entries'].items():
        if n['source']!='S-BOUNDARY-DERIVATION':continue
        value=result
        for token in n['selector'].strip('/').split('/'):value=value[int(token)]if isinstance(value,list)else value[token]
        if Fraction(str(value))!=Fraction(n['value']):raise ValueError('boundary registry '+key)
    return {'status':'passed','numeric_endpoints':result['aggregate']['numeric_endpoints'],'qualified_blocks':len(result['references']),'recovery_blocks':result['aggregate']['recovery_block_count'],'scope':result['scope'],'source_and_receiver_authentication':'not established by numeric derivation'}

if __name__=='__main__':print(json.dumps(check(),indent=2))
