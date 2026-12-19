"""Recuento léxico exploratorio del archivo MIR 2000–2012 de PortalesMedicos.

Instala requests y beautifulsoup4. Usa una caché temporal sin publicar los textos.
Ejecuta python3 scripts/archivo.py desde la raíz para obtener los recuentos.
"""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import re
from tempfile import gettempdir
from time import sleep
from unicodedata import normalize

from bs4 import BeautifulSoup
import requests

ARTICULOS = [4716, 4717, 4718, 4719, 4720, 446, 356, 1824, 1631, 4715, 4721, 4722, 4723]
BASE = 'https://www.portalesmedicos.com/publicaciones/articles/'
PATRONES = {
    'diabetes': r'\bdiabet(?:es|ic[oa]s?)\b',
    'hipertensión arterial o HTA': r'\b(?:hipertension arterial|hta)\b',
    'infarto de miocardio': r'\b(?:infarto (?:agudo )?de(?:l)? miocardio|iam)\b',
    'insuficiencia cardiaca': r'\binsuficiencia cardiaca\b',
    'VIH o sida': r'\b(?:vih|sida)\b',
    'tuberculosis': r'\btuberculosis\b',
    'EPOC': r'\bepoc\b',
    'fibrilación auricular': r'\bfibrilacion auricular\b',
    'enfermedad de Crohn': r'\bcrohn\b',
    'ictus': r'\bictus\b',
}


def descargar(url):
    carpeta = Path(gettempdir()) / 'archivo-preguntas-mir'
    carpeta.mkdir(exist_ok=True)
    ruta = carpeta / sha256(url.encode()).hexdigest()
    if not ruta.exists():
        sleep(0.35)
        r = requests.get(url, timeout=30)
        r.raise_for_status()
        ruta.write_bytes(r.content)
    return BeautifulSoup(ruta.read_bytes(), 'html.parser')


def examen(par):
    year, code = par
    base = f'{BASE}{code}/'
    slug = f'Examenes-de-Medicina.-Preguntas-y-respuestas-Examen-MIR-{year-1}---{year}'
    primera = descargar(f'{base}1/{slug}')
    enlaces = {int(a.text): a['href'] for a in primera.select('a[href]')
               if a.text.isdigit() and base in a['href']}
    cuerpos = []
    for pagina in range(1, max(enlaces)+1):
        soup = primera if pagina == 1 else descargar(enlaces[pagina])
        if not re.search(f'MIR {year-1} *- *{year}', soup.title.text, re.I):
            raise ValueError((year, pagina, soup.title.text))
        texto = ' '.join(soup.select_one('.pm-article-content').stripped_strings)
        texto = normalize('NFKD', texto.lower()).encode('ascii', 'ignore').decode()
        cuerpos.append(' '.join(texto.split()))
    if len(set(cuerpos)) != len(cuerpos):
        raise ValueError(f'Páginas repetidas en {year}')
    return year, len(cuerpos), ' '.join(cuerpos)


if __name__ == '__main__':
    with ThreadPoolExecutor(2) as pool:
        examenes = list(pool.map(examen, enumerate(ARTICULOS, 2000)))
    print('Año, páginas, caracteres:', [(y, n, len(t)) for y, n, t in examenes])
    for tema, patron in PATRONES.items():
        v = [len(re.findall(patron, t)) for _, _, t in examenes]
        print(tema, sum(v), sum(x > 0 for x in v), v)
