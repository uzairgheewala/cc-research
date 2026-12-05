"""DLV-06: build either manuscript edition in fresh scratch, preserving old outputs."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE=Path(__file__).resolve().parent
PROJECTIONS={'numbers.json','sources.json','runtime-metadata.json','cohort.json','coverage.json',
    'claims.json','suffixes.json','figure-data.json','methods.json',
    'historical-bridge.json','historical-lock-snapshot.json','historical-endpoints.json',
    'templates.json','literature.json','diagnostics.json','transitions.json','audit-examples.json',
    'claim-qualifications.json','completion-evidence.json','original-claims.json','qualification-results.json','registry-contract.json',
    'boundary_numeric_objects.json','boundary-derivation.json'}
TEX_INPUTS={'report.tex','icml.tex','macros.tex','abstract.tex','manuscript.tex',
    'appendices.tex','method-appendix.tex','historical-appendix.tex','coverage-table.tex',
    'disclosures.tex','numbers.tex','bounds.tex','runtime-settings.tex','diagnostic-appendix.tex','diagnostic-responses.tex',
    'abstract-report.tex','abstract-icml.tex','refinement-appendix.tex','completion-appendix.tex','completion-results.tex'}
BUILD_INPUTS=PROJECTIONS|TEX_INPUTS|{'references.bib','check.py','diagnostic_check.py',
    'transition_check.py','audit_example_check.py','completion_check.py','qualification_check.py','boundary_check.py','derive_boundary_objects.py','build.py','README.md','RECONSTRUCTION.md','VENUE.md'}

def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()

def require(value,message):
    if not value:raise RuntimeError(message)

def run(command,cwd,log):
    result=subprocess.run(command,cwd=cwd,text=True,encoding='utf8',errors='replace',capture_output=True,timeout=180)
    log.write_text(result.stdout+result.stderr,encoding='utf8')
    require(result.returncode==0,f'Command failed; retained log: {log}\n'+result.stdout[-1800:]+result.stderr[-500:])
    return result.stdout

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--edition',choices=('report','icml','both'),default='both')
    p.add_argument('--icml-style-zip',type=Path)
    p.add_argument('--output-dir',required=True,type=Path)
    a=p.parse_args()
    out=a.output_dir.resolve();out.mkdir(parents=True,exist_ok=True)
    root=Path(tempfile.mkdtemp(prefix='candidate-',dir=out))
    checks=run([sys.executable,'-B',str(HERE/'check.py'),'--initialize'],HERE,root/'source-check.json')
    template=json.loads((HERE/'templates.json').read_text(encoding='utf8'))
    editions=('report','icml') if a.edition=='both' else (a.edition,)
    receipt={'schema':'q1.final.build/v1','utc':datetime.now(timezone.utc).isoformat(),
        'state':'compiled-unreviewed','scientific_release':False,'submitted':False,'published':False,
        'independent_manuscript_review':'not certified by compiler','visual_review':'pending','editions':{},
        'checks':json.loads(checks),'source_inputs':{}}
    requested=BUILD_INPUTS-{name+'.tex'for name in ('report','icml')if name not in editions}
    frozen={name:(HERE/name).read_bytes()for name in sorted(requested)}
    for name in ('check.py','admission.py'):
        source=HERE/'preparation'/name
        if source.exists():frozen['preparation/'+name]=source.read_bytes()
    receipt['source_inputs']={name:sha256(raw).hexdigest() for name,raw in frozen.items()}
    for edition in editions:
        work=root/edition;work.mkdir()
        for name,raw in frozen.items():
            target=work/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
        if edition=='report':
            for name,expected in template['course']['files'].items():
                source=HERE/name if (HERE/name).exists() else HERE.parent/'q1'/name
                require(digest(source)==expected,'Changed course template '+name)
                target=work/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
            engine='xelatex'
        else:
            require('\\icmlcorrespondingauthor{' in (work/'icml.tex').read_text(encoding='utf8'),'Missing ICML correspondence declaration')
            if all((HERE/name).is_file() for name in template['icml']['files']):
                for name,expected in template['icml']['files'].items():
                    require(digest(HERE/name)==expected,'Changed bundled ICML template '+name)
                    shutil.copy2(HERE/name,work/name)
            else:
                require(a.icml_style_zip is not None,'ICML edition requires --icml-style-zip; see templates.json')
                require(digest(a.icml_style_zip)==template['icml']['archive_sha256'],'ICML archive changed; review before adoption')
                with zipfile.ZipFile(a.icml_style_zip) as z:
                    for name,expected in template['icml']['files'].items():
                        raw=z.read(name)
                        require(sha256(raw).hexdigest()==expected,'Changed ICML template '+name)
                        (work/name).write_bytes(raw)
            engine='pdflatex'
        binary=shutil.which(engine);bibtex=shutil.which('bibtex')
        require(binary and bibtex,'Missing local TeX engine or BibTeX')
        tex=[binary,'-no-shell-escape','-interaction=nonstopmode','-halt-on-error',edition+'.tex']
        for i,cmd in enumerate((tex,[bibtex,edition],tex,tex),1):
            run(cmd,work,work/f'step-{i}.txt')
        log=(work/(edition+'.log')).read_text(encoding='utf8',errors='replace')
        for i in range(3):
            if 'Label(s) may have changed' not in log:break
            run(tex,work,work/f'convergence-{i}.txt')
            log=(work/(edition+'.log')).read_text(encoding='utf8',errors='replace')
        require(re.search(r'Citation .* undefined|Reference .* undefined|There were undefined|Label\(s\) may have changed',log) is None,'Unresolved citations/references')
        blg=(work/(edition+'.blg')).read_text(encoding='utf8',errors='replace')
        require(re.search(r"Warning--I didn't find|error message",blg) is None,'Bibliography resolution failed')
        pages=int(re.findall(r'Output written on .*?\.pdf \((\d+) pages?',log)[-1])
        main_page=None
        if edition=='icml':
            aux=(work/'icml.aux').read_text(encoding='utf8')
            m=re.search(r'\\newlabel\{end:main\}\{\{[^}]*\}\{(\d+)\}',aux)
            require(m is not None,'Missing main-body page boundary')
            main_page=int(m.group(1));require(main_page<=8,'ICML main body exceeds eight pages')
        pdf=work/(edition+'.pdf')
        (work/'.latexmkrc').write_text('$pdf_mode = '+('5' if edition=='report'else '1')+';\n',encoding='utf8')
        (work/'SOURCE_MANIFEST.json').write_text(json.dumps({
            'schema':'q1.source_bundle/v1','edition':edition,'engine':engine,
            'main_file':edition+'.tex','pdf_sha256':digest(pdf),'source_inputs':receipt['source_inputs'],
            'scope':'Source and conditional calculation inputs; no raw native archive or independent scientific authentication.',
            'review_state':'Compilation alone supplies no review; consult the separate version-bound release receipt.'},indent=2)+'\n',encoding='utf8')
        bundle=work/(edition+'-sources.zip')
        with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED) as z:
            for source in sorted(work.rglob('*')):
                allowed=(source.suffix in ('.sty','.bst') or source.name in BUILD_INPUTS or source.name in ('.latexmkrc','admission.py','SOURCE_MANIFEST.json'))
                if source.is_file() and allowed:
                    if source.name in ('report.tex','icml.tex') and source.name!=edition+'.tex':continue
                    z.write(source,source.relative_to(work))
        receipt['editions'][edition]={'pdf_sha256':digest(pdf),'pdf_bytes':pdf.stat().st_size,'pages':pages,
            'main_last_page':main_page,'source_zip_sha256':digest(bundle),'engine':Path(binary).name,
            'layout_warnings':re.findall(r'(?:Overfull|Underfull) [^\n]+',log)}
        shutil.copy2(pdf,root/(edition+'.pdf'));shutil.copy2(bundle,root/(edition+'-sources.zip'))
    require(all((HERE/name).read_bytes()==raw for name,raw in frozen.items()),'Source changed during build; outputs are not current')
    (root/'build-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8')
    print(json.dumps({'build_directory':str(root),'editions':receipt['editions'],'state':receipt['state']},indent=2))

if __name__=='__main__':main()
