"""Bundle a portable HTML review artifact. No remote resources or install."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def build():
    html=(ROOT/'demo/index.html').read_text()
    html=html.replace('<link rel="stylesheet" href="style.css">','<style>'+(ROOT/'demo/style.css').read_text()+'</style>')
    import base64
    icon=base64.b64encode((ROOT/'demo/icon.svg').read_bytes()).decode()
    html=html.replace('href="icon.svg"','href="data:image/svg+xml;base64,'+icon+'"')
    for f in ['data.js','metrics.js','app.js']:
        content=(ROOT/'demo'/f).read_text().replace('</script','<\\/script')
        html=html.replace(f'<script src="{f}"></script>','<script>'+content+'</script>')
    (ROOT/'Signal-Harbor-Interactive-Demo.html').write_text(html)
    print('Portable demo:',len(html.encode()),'bytes')
if __name__=='__main__':build()
