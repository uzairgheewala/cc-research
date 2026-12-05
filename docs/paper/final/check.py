"""DLV-06: portable checks of the disclosed scientific projection, not Native replay."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import argparse
import importlib.util
import json
from math import comb
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
REGISTRY_CONTRACT_SHA256 = 'a374fa09662ab5904f538ed99eb18fd0b1e1daf67726775e8895c33d434a9d8c'

def read(name):
    return json.loads((HERE/name).read_text(encoding='utf8'))

def require(ok, message):
    if not ok:
        raise ValueError(message)

def check():
    raw=(HERE/'registry-contract.json').read_bytes()
    require(sha256(raw).hexdigest()==REGISTRY_CONTRACT_SHA256,'changed adopted registry contract')
    contract=json.loads(raw)
    for name,adopted in contract['objects'].items():
        require(read(name)==adopted,'changed adopted registry metadata/value '+name)
    numbers = read('numbers.json')['entries']
    sources = read('sources.json')['sources']
    source_ids = {s['id'] for s in sources}
    require(len(source_ids)==len(sources), 'duplicate source identity')
    for s in sources:
        require(re.fullmatch('[0-9a-f]{64}',s['sha256']) is not None,'source digest')
        require(Path(s['filename']).name==s['filename'],'nonportable source identity')
        if s['id'] in ('S-METHOD','S-HIST','S-HIST-LOCK','S-HIST-ENDPOINT','S-DIAG','S-TRANSITIONS','S-AUDIT','S-COMPLETION','S-QUALIFICATION','S-BOUNDARY-NUMERIC','S-BOUNDARY-DERIVATION'):
            require(sha256((HERE/s['filename']).read_bytes()).hexdigest()==s['sha256'],'changed local source '+s['id'])
    for key,n in numbers.items():
        Fraction(n['value'])
        require(n['source'] in source_ids and bool(n['selector']) and bool(n['operation']),key+' provenance')
    methods=read('methods.json')
    for key,value in methods['parameters'].items():
        require(Fraction(numbers['method.'+key]['value'])==Fraction(value),'method binding '+key)
    bridge=read('historical-bridge.json');lock=read('historical-lock-snapshot.json')
    require(sha256((HERE/'historical-lock-snapshot.json').read_bytes()).hexdigest()==bridge['original_lock_sha256'],'historical lock identity')
    for key,row in bridge['entries'].items():
        require(lock['values'][row['original_key']]==row['exact_locked_value']==numbers[key]['display'],'historical display '+key)
        require(Fraction(str(row['exact_raw_value']))==Fraction(numbers[key]['value']),'historical value '+key)
        for source,pin in row['locked_sources'].items():
            require(pin['sha256']==pin['locked_sha256']==lock['sources'][source]['sha256'],'historical source pin')
    endpoints=read('historical-endpoints.json')
    for key,value in endpoints['parameters'].items():
        require(Fraction(str(value))==Fraction(numbers['endpoint.'+key]['value']),'endpoint binding '+key)
    for name in ('pre_cycle_all','final_completed'):
        row=endpoints['endpoints'][name];n=row['n'];p=Fraction(endpoints['parameters']['null_probability'])
        q=next(k for k in range(n+1)if sum(Fraction(comb(n,j))*p**j*(1-p)**(n-j)for j in range(k+1))>=Fraction(endpoints['parameters']['percentile_percent'])/100)
        require(q==row['q95_data_only'],'historical binomial point rule')
        passed=(n>=int(endpoints['parameters']['minimum_n'])and Fraction(row['labels_only'],n)>=Fraction(endpoints['parameters']['supported_share'])and row['data_only']<=q)
        require(passed==(name=='final_completed'),'endpoint diagnostic classification')
    cohort = read('cohort.json')
    require(cohort['sampling_coverage'] is None,'sampling coverage must not be invented')
    comparisons = cohort['comparisons']
    expected = {'delivery_benefit','delivery_overreach_harm','stock_benefit',
                'stock_overreach_harm','matmcd_benefit','matmcd_overreach_harm'}
    require({r['comparison'] for r in comparisons}==expected and len(comparisons)==len(expected),'comparison frame')
    frame = {f'C{i}m{j:02}' for i in range(3) for j in range(1,11)}
    for r in comparisons:
        cases=r['cases']; role=r['comparison']
        require(len(cases)==len(frame) and {c['case'] for c in cases}==frame,'assigned frame '+role)
        require(Counter(c['stratum'] for c in cases)=={'C0':10,'C1':10,'C2':10},'mechanism weights')
        for c in cases:
            require(c['stratum']==c['case'][:2],'stratum mapping')
            require(-1<=Fraction(c['lower'])<=Fraction(c['upper'])<=1,'case bound')
        for side in ('lower','upper'):
            value=sum((Fraction(c[side]) for c in cases),Fraction())/len(cases)
            require(value==Fraction(numbers[role+'.'+side]['value']),'exact mean '+role+'.'+side)
    for r in read('figure-data.json')['rows']:
        for side in ('lower','upper'):
            require(Fraction(r[side+'_fraction'])==Fraction(numbers[r['comparison']+'.'+side]['value']),'figure disagreement')
        require(r['sampling_coverage'] is None and r['not_a_population_CI'] is True,'figure scope')
    census=read('coverage.json')['rows']
    require(len({(r['product_variant'],r['lane']) for r in census})==len(census),'duplicate census cell')
    require(sum(r['tasks'] for r in census)==int(numbers['main_task_identities']['value']),'task census')
    suffix=read('suffixes.json')['rows']
    complete=[r for r in suffix if all(v['state']=='graph_returned' for v in r['branches'].values())]
    require(len(suffix)==int(numbers['I04_assigned_common_settings']['value']),'suffix assigned frame')
    require(sum(v['state']=='graph_returned' for r in suffix for v in r['branches'].values())==int(numbers['I04_returned_graphs']['value']),'captured graphs')
    require(len(complete)==int(numbers['I04_complete_pairs']['value']),'complete suffix pairs')
    changed=0
    for r in complete:
        a,b=(r['branches'][key] for key in ('pass_through','guarded'))
        require(a['target'] in ('yes','no') and b['target'] in ('yes','no'),'target capture')
        require((a['target']!=b['target'])==r['final_target_changed'],'target difference')
        changed+=a['target']!=b['target']
    require(changed==int(numbers['suffix.final_target_change_count']['value']),'changed pairs')
    claims=read('claims.json')['claims']
    require(len({c['id'] for c in claims})==len(claims),'claim identities')
    tex='\n'.join(p.read_text(encoding='utf8') for p in HERE.glob('*.tex') if p.name!='numbers.tex')
    keys=set(re.findall(r'\\nm\{([^}]+)\}',tex))
    require(keys<=numbers.keys(),'unbound numbers '+str(keys-numbers.keys()))
    labels=set(re.findall(r'\\label\{([^}]+)\}',tex))
    for c in claims:
        require(set(c['sources'])<=source_ids,'claim sources')
        require(c['manuscript_anchor'] in labels,'missing claim anchor '+c['id'])
    qualifications=read('claim-qualifications.json')
    for row in qualifications['qualifications']:
        require(set(row['affected_claims'])<={c['id'] for c in claims},'qualification claims')
        require(bool(row['unchanged']) and bool(row['not_established']),'qualification scope')
    require(qualifications['outside_scrutiny'].startswith('excluded'),'outside review must not be fabricated')
    citations={key.strip() for group in re.findall(r'\\cite\w*\{([^}]+)\}',tex) for key in group.split(',')}
    bib=re.findall(r'^@\w+\{([^,]+),',(HERE/'references.bib').read_text(encoding='utf8'),re.M)
    require(len(bib)==len(set(bib)) and set(bib)==citations,'missing, duplicate or unused bibliography entry')
    # Only the explicitly projected files enter this scan, never source trees.
    for p in HERE.glob('*.json'):
        text=p.read_text(encoding='utf8')
        require(re.search(r'[A-Za-z]:\\\\|/Users/|/home/',text) is None,'absolute path in '+p.name)
    spec=importlib.util.spec_from_file_location('final_diagnostic_check',HERE/'diagnostic_check.py')
    diagnostic=importlib.util.module_from_spec(spec);spec.loader.exec_module(diagnostic)
    diagnostic_receipt=diagnostic.check_diagnostics(HERE)
    spec=importlib.util.spec_from_file_location('final_transition_check',HERE/'transition_check.py')
    transition=importlib.util.module_from_spec(spec);spec.loader.exec_module(transition)
    transition_receipt=transition.check_transitions(HERE)
    spec=importlib.util.spec_from_file_location('final_audit_check',HERE/'audit_example_check.py')
    audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)
    audit_receipt=audit.check(HERE)
    spec=importlib.util.spec_from_file_location('final_completion_check',HERE/'completion_check.py')
    completion=importlib.util.module_from_spec(spec);spec.loader.exec_module(completion)
    completion_receipt=completion.check(HERE)
    spec=importlib.util.spec_from_file_location('final_qualification_check',HERE/'qualification_check.py')
    qualification=importlib.util.module_from_spec(spec);spec.loader.exec_module(qualification)
    qualification_receipt=qualification.check(HERE)
    spec=importlib.util.spec_from_file_location('final_boundary_check',HERE/'boundary_check.py')
    boundary=importlib.util.module_from_spec(spec);spec.loader.exec_module(boundary)
    boundary_receipt=boundary.check(HERE)
    # Evaluate adopted pointers against independently recomputed projections.
    # This rejects a registry edit even if its source digest remains correct.
    def pointer(obj,path):
        for token in path.strip('/').split('/'):
            token=token.replace('~1','/').replace('~0','~')
            obj=obj[int(token)] if isinstance(obj,list) else obj[token]
        return obj
    for key,n in numbers.items():
        if n['source']=='S-TRANSITIONS':
            require(Fraction(str(pointer(read('transitions.json'),n['selector'])))==Fraction(n['value']),'transition binding '+key)
        elif n['source']=='S-AUDIT':
            value=pointer(read('audit-examples.json'),n['selector'])
            if n['operation'].startswith('length'):value=len(value)
            require(Fraction(str(value))==Fraction(n['value']),'audit binding '+key)
    return {'checks':'passed','comparisons':len(comparisons),'assigned_datasets':len(frame),
            'task_identities':sum(r['tasks'] for r in census),'complete_suffix_pairs':len(complete),
            'claim_anchors':len(claims),'component_diagnostics':{k:diagnostic_receipt[k]for k in ('status','chains','pc_arms','number_bindings_checked')},
            'transitions':transition_receipt,'worked_audit':{'records':len(audit_receipt['records']),'synthetic_controls':len(audit_receipt['tests'])},
            'completion':completion_receipt,
            'qualification':qualification_receipt,
            'boundary_derivation':boundary_receipt,
            'raw_source_qualification':'not reproduced by this check',
            'independent_manuscript_review':'not certified by this calculation','public_evidence_closure':False}

def tex_numbers():
    rows=['% Generated by check.py --generate; exact rational displays.']
    for key,n in read('numbers.json')['entries'].items():
        f=Fraction(n['value'])
        if 'display'in n:
            value=n['display'];require(re.fullmatch(r'-?\d+(?:\.\d+)?',value)is not None,'unsafe numeric display')
        else:value=str(f.numerator) if f.denominator==1 else (('-' if f<0 else '')+r'\frac{'+str(abs(f.numerator))+'}{'+str(f.denominator)+'}')
        rows.append(r'\expandafter\def\csname nm@'+key+r'\endcsname{\ensuremath{'+value+'}}')
    return '\n'.join(rows)+'\n'

def tex_bounds():
    rows=[r'\begin{tikzpicture}[x=2.65cm,y=.68cm,font=\small]',
          r'\foreach \y in {1,...,6} {',r'  \draw[gray!20] (-1,\y)--(1,\y);',r'}',
          r'\draw[gray,dashed] (0,.45)--(0,6.6);',r'\draw[gray,->] (-1,0)--(1.08,0);']
    for x in (-1,0,1):
        rows.append(fr'\draw ({x},.10)--({x},-.10) node[below] {{$'+str(x)+'$};')
    labels=['Delivery: resolution','Delivery: overreach','Stock: resolution','Stock: overreach','MATMCD: resolution','MATMCD: overreach']
    for i,r in enumerate(read('figure-data.json')['rows']):
        y=6-i;lo=float(Fraction(r['lower_fraction']));hi=float(Fraction(r['upper_fraction']))
        color='auditblue' if 'benefit' in r['comparison'] else 'auditred'
        rows.extend([fr'\node[anchor=east] at (-1.08,{y}) {{{labels[i]}}};',
            fr'\draw[{color},line width=1.5pt] ({lo},{y})--({hi},{y});',
            fr'\draw[{color}] ({lo},{y}-.14)--({lo},{y}+.14);',
            fr'\draw[{color}] ({hi},{y}-.14)--({hi},{y}+.14);',
            fr'\node[anchor=west] at (1.10,{y}) {{$[\nm{{{r["comparison"]}.lower}},\nm{{{r["comparison"]}.upper}}]$}};'])
    rows.extend([r'\node[anchor=north] at (0,-.68) {Change in assigned-dataset outcome fraction};',
                 r'\path ([shift={(-5pt,-4pt)}]current bounding box.south west)',
                 r'      rectangle ([shift={(5pt,4pt)}]current bounding box.north east);',
                 r'\end{tikzpicture}'])
    return '\n'.join(rows)+'\n'


def main():
    p=argparse.ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--generate',action='store_true',help='explicitly regenerate author TeX outputs')
    mode.add_argument('--initialize',action='store_true',help='create missing TeX outputs; reject existing discrepancies')
    a=p.parse_args()
    receipt=check()
    expected={'numbers.tex':tex_numbers(),'bounds.tex':tex_bounds()}
    if a.initialize:
        # Check every existing file before creating any missing file.
        for name,content in expected.items():
            if (HERE/name).exists():
                require((HERE/name).read_text(encoding='utf8')==content,'stale generated '+name)
        for name,content in expected.items():
            if not (HERE/name).exists():
                with (HERE/name).open('x',encoding='utf8',newline='\n') as f:f.write(content)
    for name,content in expected.items():
        if a.generate:(HERE/name).write_text(content,encoding='utf8',newline='\n')
        else:
            require((HERE/name).is_file(),'missing generated '+name+'; run check.py --initialize first')
            require((HERE/name).read_text(encoding='utf8')==content,'stale generated '+name)
    receipt['inputs']={name:sha256((HERE/name).read_bytes()).hexdigest() for name in (
        'cohort.json','numbers.json','coverage.json','suffixes.json','claims.json','sources.json','figure-data.json','diagnostics.json','diagnostic_check.py',
        'transitions.json','transition_check.py','audit-examples.json','audit_example_check.py')}
    print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
