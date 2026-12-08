"""Structural checks for a portable review package; no remote calls."""
import csv,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    missing=[]
    for doc in ROOT.rglob('*.md'):
        if 'node_modules' in doc.parts:continue
        for ref in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
            if '://' in ref or ref.startswith('#'):continue
            if not (doc.parent/ref.split('#')[0]).exists():missing.append((str(doc.relative_to(ROOT)),ref))
    assert not missing,missing
    html=(ROOT/'Signal-Harbor-Interactive-Demo.html').read_text()
    assert not re.search(r'<script[^>]+src=',html)
    assert 'href="style.css"' not in html
    assert 'window.SIGNAL_DATA=' in html
    defs=json.loads((ROOT/'qlik/app-objects.json').read_text())
    fields=set()
    for file in (ROOT/'data/curated').glob('*.csv'):
        with file.open() as f:names=next(csv.reader(f))
        fields.update('Quarantine'+n if file.stem=='quarantine' else n for n in names)
    fields.update(['PaymentDate','PaymentTimestamp','QlikRiskScore'])
    for obj in defs['objects']:
        cube=obj['qHyperCubeDef']
        for dim in cube['qDimensions']:
            for field in dim['qDef']['qFieldDefs']:assert field in fields,(obj['qInfo']['qId'],field)
        assert len(cube['qDimensions'])+len(cube['qMeasures'])==cube['qInitialDataFetch'][0]['qWidth']
    assert not list(ROOT.rglob('*.qvf')),'Do not label non-native files as QVF'
    print('Documentation links, portable HTML, Qlik dimension references and chart shapes passed.')
if __name__=='__main__':main()
