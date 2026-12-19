"""Recalcula los porcentajes de dos clasificaciones independientes del MIR.

Uso desde la raíz: python3 scripts/tendencias.py
Solo se guardan agregados por periodo. Nunca se suman los dos corpus.
"""
from html import unescape
import json
from pathlib import Path
import re
import requests


def estadisticas(url, num_tablas, n, invertir):
    with requests.get(url, timeout=30) as resp:
        resp.raise_for_status()
        html = resp.content.decode()
    tablas = re.findall(r'<table\b.*?</table>', html, re.S)[:num_tablas]
    areas = {}
    for tabla in tablas:
        for fila in re.findall(r'<tr\b.*?</tr>', tabla, re.S):
            texto = ' '.join(unescape(re.sub('<[^>]*>', ' ', fila)).split())
            m = re.fullmatch(r'(.+?) (\d+) [\d,]+ % ([\d ]+)', texto)
            if not m or m[1] == 'Total':
                continue
            v = list(map(int, m[3].split()))
            if len(v) != n or sum(v) != int(m[2]):
                raise ValueError(texto)
            areas[m[1]] = v[::-1] if invertir else v
    totales = list(map(sum, zip(*areas.values())))
    if len(areas) < 25 or not all(150 <= x <= 235 for x in totales):
        raise ValueError((url, totales))
    print(url, totales)
    cortes = [0, n-6, n-3, n]
    def agrupar(v):
        return [sum(v[a:b]) for a, b in zip(cortes, cortes[1:])]
    return dict(url=url, inicio=2027-n, totales=agrupar(totales),
                areas={k:agrupar(v) for k,v in areas.items()})


if __name__ == '__main__':
    datos = {
        'ApruebaMIR':estadisticas('https://apruebamir.com/mir-en-datos', 2, 12, True),
        'RadarMIR':estadisticas('https://radarmir.com/estadisticas', 1, 14, False)
    }
    Path('data/tendencias.json').write_text(json.dumps(datos, ensure_ascii=False, indent=2)+'\n')
