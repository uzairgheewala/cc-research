"""DLV-06/11: replay an explicitly supplied, portable methodological capsule.

This validates scientific projections and pure calculations. It does not call a
native system, certify its source premises, or confer manuscript readiness.
"""
import argparse
import importlib.util
from copy import deepcopy
from fractions import Fraction as F
from hashlib import sha256
import json
from math import comb, factorial
from pathlib import Path

spec=importlib.util.spec_from_file_location('capsule_admission',Path(__file__).with_name('admission.py'))
admission=importlib.util.module_from_spec(spec);spec.loader.exec_module(admission)
assess=admission.assess

def require(ok, message):
    if not ok:raise ValueError(message)

def load(root,name):return json.loads((root/name).read_text(encoding='utf-8-sig'))

def uniform_cdf(x,n):
    t=(F(x)+n)/2
    return sum(((-1)**k*comb(n,k)*max(F(),t-k)**n for k in range(n+1)),F())/factorial(n)

def matrix_changes(a,b,domain):
    require(len(a)==len(b)==len(domain),'matrix domain')
    require(all(len(row)==len(domain)for row in a+b),'square matrices')
    return [dict(row=domain[i],column=domain[j],before=a[i][j],after=b[i][j])
            for i in range(len(domain))for j in range(len(domain))if a[i][j]!=b[i][j]]

def pruning(row):
    """Replay the inspected upper-triangle rule with saved p-values only."""
    g=deepcopy(row['input_graph']); vector=row['exact_saved_CI_vector']
    expected=[(i,j)for i in range(4)for j in range(i+1,5)]
    require([(v['left'],v['right'])for v in vector]==expected,'complete CI vector')
    removed=[]
    for v in vector:
        i,j=v['left'],v['right'];p=float.fromhex(v['p_binary64_hex'])
        require(0<=p<=1,'finite p-value')
        if p>0.05 and g[i][j]!=0:
            removed.append([i,j,p.hex()]);g[i][j]=g[j][i]=0
    require(g==row['result']['after_KCI'],'saved-vector pruning differs')
    require(removed==row['result']['removed_pairs'],'saved-vector removal differs')
    return g

def check(root):
    manifest=load(root,'manifest.json')
    for name,expected in manifest['files'].items():
        p=Path(name);require(not p.is_absolute() and '..' not in p.parts,'capsule path')
        require(sha256((root/p).read_bytes()).hexdigest()==expected,'changed capsule member '+name)
    rows=load(root,'conditions.json')['records']
    frame={f'C{i}m{j:02}' for i in range(3) for j in range(1,11)}
    products={'copilot_delivery','copilot_stock','matmcd_azure'};conditions={'B0','B1','H0','H1'}
    require({(r['case'],r['product'],r['condition']) for r in rows}=={(c,p,a)for c in frame for p in products for a in conditions},'complete assigned condition frame')
    require(len(rows)==360,'duplicate condition record')
    by={(r['case'],r['product'],r['condition']):r for r in rows}
    for r in rows:
        require(r['stratum']==r['case'][:2],'condition stratum')
        for bounds in r['outcomes'].values():require(0<=F(bounds[0])<=F(bounds[1])<=1,'outcome range')
        if r['state']=='qualified_no_selected_answer_utility':
            u=r['utility_procedure']
            require(u['graph_score_issued'] is False and u['harm_reason']=='own_closed_absence_proof','no-answer scope')
    comparisons=[];cohort=load(root,'expected-cohort.json')['comparisons']
    names={p+'_'+q for p in ('delivery','stock','matmcd')for q in('benefit','overreach_harm')}
    require(len(cohort)==6 and {c['comparison']for c in cohort}==names,'comparison frame')
    registry=load(root,'numbers.json')['entries']
    for c in cohort:
        require(len(c['cases'])==30 and {e['case']for e in c['cases']}==frame,'comparison dataset frame')
        benefit=c['comparison'].endswith('benefit');a,b=('B1','B0')if benefit else('H1','H0')
        metric='resolution'if benefit else'unwarranted_positive';lo=hi=F()
        for e in c['cases']:
            x,y=(by[e['case'],c['product_variant'],arm]['outcomes'][metric]for arm in(a,b))
            low,high=F(x[0])-F(y[1]),F(x[1])-F(y[0])
            require((low,high)==(F(e['lower']),F(e['upper'])),'case contrast differs '+c['comparison']+':'+e['case'])
            lo+=low;hi+=high
        for endpoint,value in [('lower',lo/len(frame)),('upper',hi/len(frame))]:
            require(F(registry[c['comparison']+'.'+endpoint]['value'])==value,'headline '+c['comparison']+'.'+endpoint)
        comparisons.append({'comparison':c['comparison'],'lower':str(lo/len(frame)),'upper':str(hi/len(frame))})
    models=load(root,'reference-models.json')['families']
    for m in models:
        require([str(uniform_cdf(x,1))for x in(F(-1,2),F(1,2))]==m['direct_record_probabilities'],'full-clamp probabilities')
        require([str(uniform_cdf(x,m['path_noise_terms']))for x in(F(-1,2),F(1,2))]==m['path_record_probabilities'],'natural-path probabilities')
    mechanism=load(root,'mechanisms.json');main=mechanism['original_main']
    require(len(main)==4,'original main frame')
    for r,expected in zip(main,('D','A','D','A')):
        require(r['parser_observations'][0]['parser_code']==expected,'original parser target')
        for left,right,field in [('initial_graph','post_bootstrap_graph','all_bootstrap_matrix_changes'),
                ('post_bootstrap_graph','post_LLM_graph','all_LLM_matrix_changes'),
                ('post_LLM_graph','after_KCI_graph','all_KCI_matrix_changes'),
                ('after_KCI_graph','final_graph','all_cycle_matrix_changes')]:
            require(matrix_changes(r[left],r[right],r['domain'])==r[field],'original stage '+field)
        i,j=map(r['domain'].index,r['target'])
        require([r['final_graph'][j][i],r['final_graph'][i][j]]==r['final_target_effect_row'],'original target')
    pairs=mechanism['all_I04_final_pair_matrix_accounts']
    complete=[];changed=[]
    for r in pairs:
        branches=r['branches'];a,b=(branches[k]for k in('pass_through','guarded'))
        if a['state']==b['state']=='graph_returned':
            changes=matrix_changes(a['final_graph'],b['final_graph'],['V1','V2','V3','V4','V5'])
            observed=[dict(row=d['row'],column=d['column'],before=d['pass_through'],after=d['guarded'])
                      for d in r['all_final_matrix_differences']]
            require(changes==observed,'paired matrix difference')
            complete.append(r['identity'])
            if changes:changed.append(r['identity'])
        else:require(r['state']=='unresolved_common_phase','missing branch state')
    require(len(pairs)==16 and len(complete)==11 and len(changed)==1,'suffix accounting')
    suffix=load(root,'suffixes.json')['rows']
    index={(r['case'],r['product'],r['role'],r['repeat']):r for r in suffix}
    require(len(index)==len(suffix)==16,'suffix projection frame')
    for r in pairs:
        key=(r['case'],r['product'],r['role'],r['repeat']);s=index[key]
        require(s['common_state']==r['state'],'suffix common state')
        targets=[]
        for branch,b in r['branches'].items():
            sb=s['branches'][branch];require(sb['state']==b['state'],'suffix branch state')
            if b['state']=='graph_returned':
                require(sb['final_graph']==b['final_graph'],'suffix final graph')
                i,j=map(['V1','V2','V3','V4','V5'].index,r['target'])
                g=b['final_graph'];v='yes'if g[j][i]==1 and g[i][j]==0 else 'no'
                require(sb['target']==v,'suffix target');targets.append(v)
        expected_changed=targets[0]!=targets[1]if len(targets)==2 else None
        require(s['final_target_changed']==expected_changed,'suffix target difference')
    replays=[r for r in mechanism['pure_replay_controls']if 'input_graph'in r]+[e for r in mechanism['independently_reproduced_fixed_CI']for e in r['entries']]
    for r in replays:pruning(r)
    for kind in ('incomplete','reordered'):
        bad=deepcopy(replays[0])
        if kind=='incomplete':bad['exact_saved_CI_vector'].pop()
        else:bad['exact_saved_CI_vector'].reverse()
        try:pruning(bad)
        except ValueError as error:require(str(error)=='complete CI vector','unexpected control failure')
        else:raise ValueError('invalid vector accepted: '+kind)
    cross=load(root,'cross-system.json')
    ciq=cross['CIQ-01']
    for p in ciq['reported_pairs']:
        expected={'forward':p['existence']*p['conditional_orientation'],
            'backward':p['existence']*(1-p['conditional_orientation']),'none':1-p['existence'],'undirected':0.0}
        require(expected==p['saved'],'reported probability mapping')
    require(len(ciq['reported_pairs'])==4 and len(ciq['unreported_pair_keys'])==6,'probability opportunity denominator')
    acd=cross['ACD-02'];canonical=lambda value:json.dumps(value,separators=(',',':'),allow_nan=False).encode()
    expected=acd['intervention_source_projection'];require(sha256(canonical(expected)).hexdigest()==acd['intervention_projection_sha256'],'intervention source projection')
    require(len(expected)==1024 and all(len(row)==4 for row in expected),'intervention shape')
    require(acd['intervention_received_blocks'] and all(b['array']==expected for b in acd['intervention_received_blocks']),'received array differs from source projection')
    admissions=load(root,'admission-rule.json')
    for row in admissions['recorded_actions']:
        require(assess(row['input'])==row['expected'],'recorded admission decision')
    for row in admissions['synthetic_controls']:
        if row.get('expected_rejection'):
            try:assess(row['input'])
            except ValueError:pass
            else:raise ValueError('forbidden candidate field accepted')
        else:require(assess(row['input'])==row['expected'],'synthetic admission control')
    return {'condition_records':len(rows),'datasets':len(frame),'cohort_comparisons':comparisons,
        'analytic_reference_families':len(models),'probability_readings':len(ciq['reported_pairs']),
        'complete_suffix_pairs':len(complete),'changed_final_pairs':changed,
        'saved_vector_replays':len(replays),
        'reconstructed_admission_actions':len(admissions['recorded_actions']),
        'unreported_probabilities':len(ciq['unreported_pair_keys']),
        'scientific_qualification':'declared source/reference/receiving premises remain necessary',
        'native_reexecution':False,'public_release':False}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--capsule',type=Path,required=True);a=p.parse_args()
    print(json.dumps(check(a.capsule.resolve()),indent=2))

if __name__=='__main__':main()
