"""DLV-06/11: add a release entry without changing the pinned historical atlas.

Run after site/build.py. No scientific numbers or tracker statuses are changed.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
index = ROOT / 'site/_build/index.html'
page = index.read_text(encoding='utf-8')
marker = 'id="q1-code-release"'
banner = '''<aside id="q1-code-release" style="max-width:1200px;margin:16px auto;padding:12px 24px;background:#fff;border-left:4px solid #1D5C99">
<strong>Final Q1 code and evidence:</strong>
<a href="https://github.com/uzairgheewala/cc-research/blob/main/docs/Q1_CODE_RELEASE.md">verification guide</a> ·
<a href="https://github.com/crucis-lab/crucis">single submission entry point</a>.
This atlas retains historical results; the revised final report PDF is pending.
</aside>'''
if marker not in page:
    if '<body>' not in page:
        raise ValueError('expected built atlas body')
    index.write_text(page.replace('<body>', '<body>\n'+banner, 1), encoding='utf-8', newline='\n')
print(json.dumps({'q1_code_entry': 'present', 'historical_renderer_and_tracker': 'unchanged',
                  'final_report_binding': 'pending'}))
