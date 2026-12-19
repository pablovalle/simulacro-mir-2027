"""Verifica que los ficheros que sirve Pages coinciden con la copia local."""
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
import sys
from urllib.parse import urljoin, urlsplit
from urllib.request import urlopen
from hashlib import sha256

BASE = 'https://pablovalle.github.io/simulacro-mir-2027/'


class Recursos(HTMLParser):
    def __init__(self):
        super().__init__()
        self.archivos = set()

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'img', 'link', 'a', 'source'):
            for nombre, destino in attrs:
                if nombre not in ('href','src') or not destino or destino.startswith('#'):
                    continue
                if urlsplit(destino).scheme:
                    continue
                url = urljoin(BASE, destino)
                if not url.startswith(BASE):
                    raise ValueError(f'Fuera del proyecto: {destino}')
                ruta = urlsplit(url[len(BASE):]).path
                if ruta:
                    self.archivos.add(ruta)


def comprobar(nombre):
    contenido = Path(nombre).read_bytes()
    huella = sha256(contenido).hexdigest()[:12]
    url = urljoin(BASE, '' if nombre == 'index.html' else nombre)
    with urlopen(url + '?revision=' + huella, timeout=30) as r:
        if r.read() != contenido:
            raise ValueError(f'Distinta versión en Pages: {url}')
        if nombre.endswith('.json') and r.headers.get_content_type() != 'application/json':
            raise ValueError(f'Formato no válido: {url}')
    print(f'OK {nombre} {huella}')


if __name__ == '__main__':
    recursos = Recursos()
    for pagina in ['index.html', 'estudio.html']:
        recursos.feed(Path(pagina).read_text())
    archivos = recursos.archivos | {str(p) for p in Path('assets/fonts').glob('*.woff2')} | {'index.html','estudio.html','data/banco.json','data/tendencias.json'}
    if '--local' in sys.argv:
        for nombre in sorted(archivos):
            if not Path(nombre).is_file():
                raise FileNotFoundError(nombre)
        print(f'{len(archivos)} recursos locales encontrados')
    else:
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(comprobar, sorted(archivos)))
