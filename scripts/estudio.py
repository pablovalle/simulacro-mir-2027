"""Publica los informes locales en estudio.html. Requiere Markdown para Python."""
from pathlib import Path
import re
import markdown

def informe(nombre):
    texto = Path('investigacion', nombre+'.md').read_text()
    texto = re.sub(r'^# .*?\n', '', texto, count=1)
    if nombre == 'historico':
        texto = texto.split('## 6. Método reproducible')[0]
        texto += '\n[Informe completo y pasos de reproducción](https://github.com/pablovalle/simulacro-mir-2027/blob/main/investigacion/historico.md)'
        texto = re.sub(r'(?<!\()(https://[^\s)]+)', r'<\1>', texto)
    texto = re.sub(r'^(#+) ', r'#\1 ', texto, flags=re.M)
    return markdown.markdown(texto, extensions=['tables','sane_lists','fenced_code'])

base = Path('scripts/estudio.html.in').read_text()
for nombre in ['historico','archivo','novedades','temas']:
    base = base.replace('<!-- '+nombre+' -->', informe(nombre))
Path('estudio.html').write_text(base)
