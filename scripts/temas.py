"""Recuento por enunciado en los cinco cuadernos FSE obtenidos por historico.py.

Se requiere pdftotext (Poppler). Solo se imprimen agregados. Uso:
python3 scripts/temas.py [/tmp/mir_historico/fse]
"""
from pathlib import Path
import re
from subprocess import check_output
import sys
import unicodedata

TERMINOS = {
    'Diabetes': r'diabetes|diabetic[ao]s?|dm[12]|dm tipo [12]',
    'Presión arterial elevada': r'hipertension arterial|hta',
    'Fibrilación auricular': r'fibrilacion auricular',
    'Insuficiencia cardiaca': r'insuficiencia cardiaca',
    'Infarto de miocardio': r'infarto (?:agudo )?de(?:l)? miocardio|iam|iamcest|iamsest',
    'Ictus': r'ictus|accidente cerebrovascular|accidente vascular cerebral',
    'EPOC': r'epoc|enfermedad pulmonar obstructiva cronica',
    'Enfermedad renal crónica': r'enfermedad renal cronica|insuficiencia renal cronica|erc',
    'Cáncer de mama': r'(?:cancer|carcinoma|neoplasia) (?:de mama|mamari[ao])',
    'Cáncer de pulmón': r'(?:cancer|carcinoma|neoplasia) (?:de pulmon|pulmonar)',
    'VIH': r'vih(?:-[12])?|sida|virus de la inmunodeficiencia humana',
    'Tuberculosis': r'tuberculosis|tuberculos[ao]s?',
    'Vacunas': r'vacun\w*',
    'Cribado': r'cribados?|screening|despistaje',
    'Inmunoterapia': r'inmunoterapia',
    'Fragilidad': r'fragilidad|fragil|fragiles',
    'Obesidad': r'obesidad|obes[ao]s?',
    'Anticoagulación': r'anticoagula\w*',
    'Pancreatitis': r'pancreatitis',
    'EII': r'enfermedad inflamatoria intestinal|colitis ulcerosa|crohn',
    'Deterioro cognitivo': r'deterioro cognitivo|demencia\w*|alzheimer',
    'Gliflozinas o iSGLT2': r'\w*gliflozina|i?sglt-?2',
    'GLP-1': r'glp-?1|semaglutida|liraglutida|dulaglutida',
}


def leer(pdf):
    bruto = check_output(['pdftotext','-raw',str(pdf),'-']).decode().replace('\f','\n')
    inicio = bruto.index('\n1.', bruto.index('\n8. '))
    texto = bruto[inicio:]
    marcas = list(re.finditer(r'^(\d{1,3})\.(?=\s)', texto, re.M))
    esperadas = [k for n in range(1,211) for k in (n,1,2,3,4)]
    if [int(m[1]) for m in marcas] != esperadas:
        raise ValueError(f'No se pudieron aislar 210 enunciados y 840 opciones en {pdf}')
    for i in range(0,len(marcas),5):
        bloque = texto[marcas[i].end():marcas[i+1].start()]
        bloque = re.sub(r'([a-záéíóúñ])-\s*\n([a-záéíóúñ])', r'\1\2', bloque)
        bloque = unicodedata.normalize('NFD',bloque.casefold())
        yield ' '.join(''.join(c for c in bloque if not unicodedata.combining(c)).split())


if __name__ == '__main__':
    ruta = Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/mir_historico/fse')
    examenes = [list(leer(ruta / f'Cuaderno_{conv}_M_0_C.pdf')) for conv in range(2021,2026)]
    print('| Concepto | 2022 | 2023 | 2024 | 2025 | 2026 | Total |')
    print('|---|---:|---:|---:|---:|---:|---:|')
    for tema, patron in TERMINOS.items():
        regex = re.compile(r'\b(?:'+patron+r')\b')
        valores = [sum(bool(regex.search(p)) for p in examen) for examen in examenes]
        print('|',tema,'|',' | '.join(map(str,valores)),'|',sum(valores),'|')
