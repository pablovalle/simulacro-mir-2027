"""Contrasta en CIMA los números de registro de las fichas técnicas enlazadas.

Solo comprueba el estado administrativo de esa presentación. No demuestra
por sí mismo la indicación, la financiación ni la validez de los distractores.
"""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlparse, parse_qs

import requests


def registro(url):
    u = urlparse(url)
    if u.hostname != 'cima.aemps.es':
        return None
    match = re.search(r'/(?:ft|p)/([A-Za-z0-9]+)/', u.path, re.I)
    if match:
        return match[1]
    return parse_qs(u.query).get('nregistro', [''])[0]


def consulta(numero):
    try:
        r = requests.get('https://cima.aemps.es/cima/rest/medicamento',
                         params={'nregistro': numero}, timeout=18)
        r.raise_for_status()
        d = r.json()
        estado = d['estado']
        fecha = datetime.fromtimestamp(estado['aut']/1000, tz=timezone.utc).date()
        if estado.get('rev') or estado.get('susp'):
            return False, f"{d['nombre']} · revisar estado {estado}"
        return True, f"{d['nombre']} · autorización registrada {fecha}"
    except (requests.RequestException, ValueError, KeyError, TypeError) as e:
        return False, f'No se pudo contrastar el registro. {e}'


if __name__ == '__main__':
    numeros = defaultdict(list)
    fallos = 0
    for q in json.loads(Path('data/banco.json').read_text()):
        n = registro(q['url'])
        if n:
            numeros[n].append(q['id'])
        elif n == '':
            print(f"Comprobar manualmente el vínculo de CIMA para el caso {q['id']}")
            fallos += 1
    with ThreadPoolExecutor(4) as pool:
        for numero, (ok, detalle) in zip(numeros, pool.map(consulta, numeros)):
            print('OK' if ok else 'REVISAR', numeros[numero], numero, detalle)
            fallos += int(not ok)
    print(f'{len(numeros)} registros consultados. {fallos} avisos.')
    sys.exit(1 if fallos else 0)
