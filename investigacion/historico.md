# Exámenes históricos MIR: cobertura y distribución por materias (2000–2026)

**Fecha de corte:** 19 de diciembre de 2026. **Último examen celebrado:** MIR 2026 (24 de enero de 2026).

Se analizan **27 exámenes MIR de Medicina (2000–2026)** y **6.243 registros de pregunta** (6.189 no anulados + 54 anuladas marcadas en 2015–2026). La unidad de tema disponible en la fuente es la **materia/asignatura del temario MIR** (33 etiquetas, incluidas dos residuales), no subtemas concretos como “insuficiencia cardiaca” o “diabetes mellitus”. No se publican enunciados, opciones ni respuestas.

## 1. Resumen ejecutivo

- **Cobertura:** 27 años consecutivos (2000–2026). Los últimos 5 exámenes (2022–2026) suman **1.050 preguntas**; los últimos 3 (2024–2026), **630**; el MIR 2026 tuvo **210 registros** (203 no anulados, 7 anulados).
- **Validación de recuentos:** el total y las anuladas coinciden **5/5** con los cuadernillos y plantillas oficiales del portal FSE de Sanidad para 2022–2026. El número de preguntas no anuladas coincide **10/10** con HEAD-QA v2 para 2014–2023. Los años 2000–2013 solo proceden de la web agregadora y no se pudieron contrastar con el cuadernillo oficial original.
- **Mayor peso histórico (2000–2026):** Digestivo y Cirugía General (555; 8,9 %), Estadística y Epidemiología (433; 6,9 %), Infecciosas y Microbiología (414; 6,6 %), Cardiología (396; 6,3 %) y Neumología (386; 6,2 %). El top 7 concentra el 45,5 % y el top 15 el 75,4 % del total histórico.
- **Mayor peso reciente (2022–2026):** Digestivo (75; 7,1 %), Cardiología (67; 6,4 %), Neurología (58; 5,5 %), Ginecología y Obstetricia (54; 5,1 %), Endocrinología (53; 5,0 %), Neumología (51; 4,9 %) e Infecciosas (51; 4,9 %). El top 7 baja al 39,0 % y el top 15 al 68,6 %: la distribución reciente está algo más repartida que la histórica.
- **Tendencias claras (exploratorias):** caen Estadística y Epidemiología (−3,5 pp en 2022–2026 frente a 2017–2021; pendiente −0,23 pp/año, p<0,001), Infecciosas (−1,2 pp; −0,14 pp/año), Hematología (−1,0 pp; −0,09 pp/año), Neumología (−0,6 pp; −0,07 pp/año) y Pediatría (−0,07 pp/año). Suben Geriatría (+1,8 pp; +0,14 pp/año), Traumatología (+0,8 pp; +0,06 pp/año), Medicina Preventiva (+0,8 pp; +0,06 pp/año) y, en el tramo reciente, Psiquiatría (+1,4 pp) aunque su pendiente de largo plazo es plana.
- **MIR 2026:** Digestivo 24, Cardiología 16, Neumología 13, Neurología 11, Medicina Preventiva 10, Ginecología 9 y Geriatría 9 son las materias más representadas.

## 2. Fuentes, corpus y cobertura

### Fuentes utilizadas

| Fuente | Enlace | Qué aporta | Uso en este informe |
|---|---|---|---|
| Oposiciones Gratis – MIR | https://oposicionesgratis.com/mir · https://oposicionesgratis.com/mir/examenes · https://oposicionesgratis.com/mir/preguntas | Catálogo público 2000–2026 con materia y marca de anulada por pregunta | Fuente principal de recuentos por materia en los 27 exámenes (solo metadatos) |
| Ministerio de Sanidad – portal FSE | https://fse.sanidad.gob.es · API pública `/hera/api/datos/convocatoria/...` | Cuadernillos oficiales MIR y hojas de respuestas de convocatorias 2021–2025 (exámenes 2022–2026) | Validación independiente de totales y anuladas 2022–2026 |
| HEAD-QA v2 (HuggingFace) | https://huggingface.co/datasets/alesi12/head_qa_v2 | Banco académico abierto; fila `category=medicine`, convocatorias 2013–2022 (exámenes 2014–2023) | Validación independiente de preguntas no anuladas 2014–2023 |
| juanalvarez96/mir-questions-analysis (GitHub) | https://github.com/juanalvarez96/mir-questions-analysis | Cuaderno y scripts de análisis MIR 2014–2026; los datos y etiquetas por pregunta **no están versionados** en el repo | Referencia metodológica; no se usó como fuente de recuentos |
| Fardatxet/Entrenador_MIR (GitHub) | https://github.com/Fardatxet/Entrenador_MIR | 400 preguntas de 2024–2025 en JS | Duplica años ya cubiertos; no se usó para el histórico |
| foundation29org/MIR_AI_F29 (GitHub) | https://github.com/foundation29org/MIR_AI_F29 | Excel/PDF de 2024, 2025 y 2026 | Solo años recientes; no aporta histórico anterior a 2024 |

### Cobertura por examen

| Examen | Fecha | Total | No anuladas | Anuladas marcadas | Verificación independiente |
|---:|:---|---:|---:|---:|:---|
| 2000 | 8 abr 2000 | 251 | 251 | n/e | Solo web agregadora |
| 2001 | 7 abr 2001 | 259 | 259 | n/e | Solo web agregadora |
| 2002 | 23 feb 2002 | 251 | 251 | n/e | Solo web agregadora |
| 2003 | 15 feb 2003 | 245 | 245 | n/e | Solo web agregadora |
| 2004 | 31 ene 2004 | 251 | 251 | n/e | Solo web agregadora |
| 2005 | 22 ene 2005 | 245 | 245 | n/e | Solo web agregadora |
| 2006 | 21 ene 2006 | 251 | 251 | n/e | Solo web agregadora |
| 2007 | 20 ene 2007 | 253 | 253 | n/e | Solo web agregadora |
| 2008 | 19 ene 2008 | 254 | 254 | n/e | Solo web agregadora |
| 2009 | 24 ene 2009 | 253 | 253 | n/e | Solo web agregadora |
| 2010 | 23 ene 2010 | 230 | 230 | n/e | Solo web agregadora |
| 2011 | 29 ene 2011 | 224 | 224 | n/e | Solo web agregadora |
| 2012 | 28 ene 2012 | 227 | 227 | n/e | Solo web agregadora |
| 2013 | 2 feb 2013 | 227 | 227 | n/e | Solo web agregadora |
| 2014 | 1 feb 2014 | 227 | 227 | n/e | Web y HEAD-QA coinciden |
| 2015 | 31 ene 2015 | 235 | 228 | 7 | HEAD-QA coincide |
| 2016 | 6 feb 2016 | 235 | 231 | 4 | HEAD-QA coincide |
| 2017 | 28 ene 2017 | 235 | 232 | 3 | HEAD-QA coincide |
| 2018 | 10 feb 2018 | 235 | 231 | 4 | HEAD-QA coincide |
| 2019 | 2 feb 2019 | 235 | 230 | 5 | HEAD-QA coincide |
| 2020 | 25 ene 2020 | 185 | 181 | 4 | HEAD-QA coincide |
| 2021 | 27 mar 2021 | 185 | 183 | 2 | HEAD-QA coincide |
| 2022 | 29 ene 2022 | 210 | 207 | 3 | HEAD-QA y FSE coinciden |
| 2023 | 21 ene 2023 | 210 | 206 | 4 | HEAD-QA y FSE coinciden |
| 2024 | 20 ene 2024 | 210 | 205 | 5 | FSE oficial coincide |
| 2025 | 25 ene 2025 | 210 | 204 | 6 | FSE oficial coincide |
| 2026 | 24 ene 2026 | 210 | 203 | 7 | FSE oficial coincide |
| **Total** | | **6.243** | **6.189** | **54** | |

Notas de lectura: el tamaño del examen incluye reserva y cambia por convocatoria (235 = 225+10 hasta 2019; 185 = 175+10 en 2020–2021; 210 = 200+10 desde 2022). “n/e” significa que la web no marca anuladas antes de 2015. El MIR 2021 se celebró en marzo por la pandemia.

### Validación exacta de recuentos

| Examen | Web total | Web anuladas | Web no anuladas | HEAD-QA | FSE oficial total (no anuladas) |
|---:|---:|---:|---:|---:|---:|
| 2014 | 227 | 0 | 227 | 227 ✓ | — |
| 2015 | 235 | 7 | 228 | 228 ✓ | — |
| 2016 | 235 | 4 | 231 | 231 ✓ | — |
| 2017 | 235 | 3 | 232 | 232 ✓ | — |
| 2018 | 235 | 4 | 231 | 231 ✓ | — |
| 2019 | 235 | 5 | 230 | 230 ✓ | — |
| 2020 | 185 | 4 | 181 | 181 ✓ | — |
| 2021 | 185 | 2 | 183 | 183 ✓ | — |
| 2022 | 210 | 3 | 207 | 207 ✓ | 210 (207) ✓ |
| 2023 | 210 | 4 | 206 | 206 ✓ | 210 (206) ✓ |
| 2024 | 210 | 5 | 205 | — | 210 (205) ✓ |
| 2025 | 210 | 6 | 204 | — | 210 (204) ✓ |
| 2026 | 210 | 7 | 203 | — | 210 (203) ✓ |

Resultado: **HEAD-QA 10/10 años coinciden** en preguntas no anuladas; **FSE 5/5 exámenes coinciden** en total (210) y anuladas. La validación comprueba recuentos, no la calidad de las etiquetas de materia.

## 3. Recuentos por materia/tema: totales y recientes

Base: 6.243 registros (incluye las 54 anuladas; su peso es <0,9 % y no altera las conclusiones). Porcentajes calculados sobre el total de cada ventana. “Δ pp vs 2017–21” compara 2022–2026 con los cinco exámenes anteriores (2017–2021). “Tend.” es la pendiente de una regresión lineal de la cuota anual (% del examen) frente al año, en puntos porcentuales por año; *p* de dos colas, exploratoria.

| Materia | Total 2000–26 | % total | 2022–26 | % rec.5 | 2024–26 | 2026 | Δ pp vs 2017–21 | Tend. pp/año (p) |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| Digestivo y Cirugía General | 555 | 8,9 % | 75 | 7,1 % | 53 | 24 | −0,5 | −0,11 (0,009) |
| Estadística y Epidemiología | 433 | 6,9 % | 26 | 2,5 % | 13 | 3 | −3,5 | −0,23 (<0,001) |
| Infecciosas y Microbiología | 414 | 6,6 % | 51 | 4,9 % | 30 | 7 | −1,2 | −0,14 (<0,001) |
| Cardiología | 396 | 6,3 % | 67 | 6,4 % | 43 | 16 | +0,3 | −0,01 (0,681) |
| Neumología | 386 | 6,2 % | 51 | 4,9 % | 31 | 13 | −0,6 | −0,07 (0,009) |
| Ginecología y Obstetricia | 332 | 5,3 % | 54 | 5,1 % | 34 | 9 | −0,2 | −0,04 (0,093) |
| Neurología y Neurocirugía | 325 | 5,2 % | 58 | 5,5 % | 34 | 11 | +0,6 | −0,01 (0,683) |
| Endocrinología y Nutrición | 315 | 5,0 % | 53 | 5,0 % | 27 | 7 | +0,9 | −0,04 (0,072) |
| Hematología | 276 | 4,4 % | 30 | 2,9 % | 19 | 6 | −1,0 | −0,09 (<0,001) |
| Reumatología | 247 | 4,0 % | 43 | 4,1 % | 25 | 8 | 0,0 | +0,05 (0,090) |
| Pediatría | 234 | 3,7 % | 37 | 3,5 % | 22 | 8 | +0,4 | −0,07 (0,009) |
| Traumatología y Ortopedia | 227 | 3,6 % | 49 | 4,7 % | 28 | 6 | +0,8 | +0,06 (0,022) |
| Nefrología | 213 | 3,4 % | 34 | 3,2 % | 20 | 7 | −0,6 | −0,00 (0,917) |
| Psiquiatría | 202 | 3,2 % | 40 | 3,8 % | 22 | 7 | +1,4 | −0,00 (0,989) |
| Farmacología | 155 | 2,5 % | 24 | 2,3 % | 15 | 4 | −0,9 | +0,01 (0,567) |
| Medicina Preventiva y Salud Pública | 147 | 2,4 % | 36 | 3,4 % | 23 | 10 | +0,8 | +0,06 (0,026) |
| Urología | 139 | 2,2 % | 19 | 1,8 % | 14 | 4 | −0,3 | −0,03 (0,131) |
| Otorrinolaringología | 131 | 2,1 % | 29 | 2,8 % | 17 | 5 | +1,0 | +0,02 (0,271) |
| Inmunología | 125 | 2,0 % | 28 | 2,7 % | 14 | 4 | +0,5 | +0,03 (0,072) |
| Anestesia, Urgencias y Cuidados Críticos | 124 | 2,0 % | 31 | 3,0 % | 15 | 6 | −0,5 | +0,13 (<0,001) |
| Dermatología | 121 | 1,9 % | 28 | 2,7 % | 21 | 5 | +0,8 | +0,02 (0,304) |
| Oftalmología | 107 | 1,7 % | 19 | 1,8 % | 12 | 4 | +0,5 | −0,02 (0,040) |
| Fisiología y Bioquímica | 100 | 1,6 % | 27 | 2,6 % | 14 | 4 | +0,4 | +0,07 (<0,001) |
| Geriatría | 99 | 1,6 % | 41 | 3,9 % | 24 | 9 | +1,8 | +0,14 (<0,001) |
| Oncología | 95 | 1,5 % | 23 | 2,2 % | 11 | 3 | +0,3 | +0,04 (0,043) |
| Genética y Biología Molecular | 73 | 1,2 % | 17 | 1,6 % | 11 | 4 | −0,4 | +0,07 (<0,001) |
| Anatomía Patológica | 69 | 1,1 % | 8 | 0,8 % | 4 | 2 | −0,5 | −0,03 (0,073) |
| Angiología y Cirugía Vascular | 67 | 1,1 % | 13 | 1,2 % | 9 | 3 | −0,2 | +0,02 (0,094) |
| Medicina Legal y Bioética | 57 | 0,9 % | 21 | 2,0 % | 12 | 5 | +0,5 | +0,08 (<0,001) |
| Cirugía Plástica y Maxilofacial | 42 | 0,7 % | 12 | 1,1 % | 7 | 2 | −0,1 | +0,05 (<0,001) |
| Sin clasificar | 22 | 0,4 % | 0 | 0,0 % | 0 | 0 | −1,0 | +0,02 (0,279) |
| Rehabilitación y Medicina Física | 8 | 0,1 % | 6 | 0,6 % | 6 | 4 | +0,6 | +0,02 (0,075) |
| Medicina general | 7 | 0,1 % | 0 | 0,0 % | 0 | 0 | −0,1 | +0,00 (0,616) |

### Matriz de los últimos 5 exámenes (top 15 por total 2022–2026)

| Materia | 2022 | 2023 | 2024 | 2025 | 2026 | Total |
|:---|---:|---:|---:|---:|---:|---:|
| Digestivo y Cirugía General | 11 | 11 | 16 | 13 | 24 | 75 |
| Cardiología | 13 | 11 | 13 | 14 | 16 | 67 |
| Neurología y Neurocirugía | 13 | 11 | 9 | 14 | 11 | 58 |
| Ginecología y Obstetricia | 9 | 11 | 13 | 12 | 9 | 54 |
| Endocrinología y Nutrición | 11 | 15 | 9 | 11 | 7 | 53 |
| Infecciosas y Microbiología | 8 | 13 | 10 | 13 | 7 | 51 |
| Neumología | 10 | 10 | 10 | 8 | 13 | 51 |
| Traumatología y Ortopedia | 12 | 9 | 12 | 10 | 6 | 49 |
| Reumatología | 8 | 10 | 8 | 9 | 8 | 43 |
| Geriatría | 9 | 8 | 9 | 6 | 9 | 41 |
| Psiquiatría | 9 | 9 | 8 | 7 | 7 | 40 |
| Pediatría | 9 | 6 | 8 | 6 | 8 | 37 |
| Medicina Preventiva y Salud Pública | 7 | 6 | 6 | 7 | 10 | 36 |
| Nefrología | 9 | 5 | 6 | 7 | 7 | 34 |
| Anestesia, Urgencias y Cuidados Críticos | 8 | 8 | 4 | 5 | 6 | 31 |

## 4. Tendencias e interpretación

- **Estadística y Epidemiología es la caída más nítida:** 433 preguntas en 27 años (6,9 %), pero solo 26 en 2022–2026 (2,5 %); frente a 6,0 % en 2017–2021, cae 3,5 pp. Por año: 21–24 preguntas por examen hasta 2015, 8 en 2016, 19 en 2017, 14–15 en 2018–2019 y 3–7 en 2022–2026. Pendiente −0,23 pp/año (p<0,001).
- **Infecciosas y Microbiología también desciende:** de 20–24 preguntas/examen en 2000–2006 a 7–13 en 2022–2026 (−1,2 pp; −0,14 pp/año, p<0,001). Hematología baja de 11–14 a 4–7 (−1,0 pp; −0,09 pp/año). Neumología cae de 13–19 a 8–13 (−0,6 pp; −0,07 pp/año).
- **Geriatría gana peso de forma sostenida:** 99 preguntas históricas (1,6 %) y 41 en 2022–2026 (3,9 %); +1,8 pp frente a 2017–2021 y +0,14 pp/año (p<0,001). En 2026 aportó 9 preguntas.
- **Traumatología y Medicina Preventiva suben moderadamente:** +0,8 pp cada una en la comparación reciente; pendientes +0,06 pp/año (p=0,022 y p=0,026). Endocrinología rebota en la ventana reciente (+0,9 pp), aunque su pendiente de largo plazo es ligeramente negativa (−0,04 pp/año, p=0,072).
- **Psiquiatría:** +1,4 pp en 2022–2026 frente a 2017–2021 (40 preguntas; 3,8 %), pero con tendencia lineal plana (p=0,99): el salto es reciente y no monótono (2022–2023 con 9 por examen, 2024–2026 con 7–9). No debe leerse como tendencia estructural creciente.
- **Anestesia, Urgencias y Cuidados Críticos:** pendiente positiva de largo plazo (+0,13 pp/año, p<0,001) porque pasó de 0–3 preguntas/examen en 2000–2008 a 5–9 en 2019–2023; en 2024–2026 baja a 4–6 y la ventana reciente queda −0,5 pp respecto a 2017–2021. Es un ejemplo de que una pendiente lineal no resume bien un cambio no monótono.
- **Estabilidad de los grandes bloques:** Digestivo (8,9 % histórico; 7,1 % reciente), Cardiología (6,3 %; 6,4 %) y Neurología (5,2 %; 5,5 %) se mantienen en cabeza. La concentración del top 7 cae del 45,5 % histórico al 39,0 % reciente; el top 15, del 75,4 % al 68,6 %.
- **Lectura cauta:** son tendencias descriptivas sobre 27 años y 33 categorías, con comparaciones múltiples y tamaños anuales distintos (235 → 185 → 210). No implican causalidad ni permiten predecir el reparto de 2027.

## 5. Limitaciones

1. **Cobertura histórica desigual en verificación:** 2000–2013 proviene solo de la web agregadora; no se recuperaron los cuadernillos oficiales originales de esos años en el portal FSE (que solo ofrece convocatorias 2021–2025). Algunos años antiguos tienen recuentos menores (p. ej., 2011: 224; 2012–2014: 227) que no se pudieron auditar contra el original; pueden reflejar anuladas, reservas o huecos de la fuente.
2. **Anuladas no marcadas antes de 2015:** la web solo etiqueta anuladas desde 2015 (54 en total, 2015–2026). Para 2000–2014 no existe columna fiable de anuladas.
3. **Granularidad de “tema”:** los recuentos son por **materia/asignatura** (33 etiquetas, incluyendo “Sin clasificar” con 22 registros y “Medicina general” con 7, ambos concentrados en años antiguos). No hay etiquetas públicas por subtema en el corpus descargado. El repo juanalvarez96 describe 607 temas canónicos etiquetados con LLM, pero no publica los datos ni las etiquetas por pregunta, así que no se reproducen esos recuentos para no inventarlos.
4. **Calidad de etiquetas:** la asignación de materia es de la fuente agregadora, no auditada pregunta a pregunta por este trabajo. La validación independiente cubre recuentos oficiales (FSE/HEAD-QA), no la clasificación temática.
5. **Definiciones temporales:** “examen_year” es el año de celebración (enero; 2021 en marzo); la convocatoria del Ministerio es el año anterior. HEAD-QA usa el año de convocatoria (se sumó 1 para comparar). Los cálculos incluyen preguntas de reserva y, en la tabla principal, las anuladas marcadas (<0,9 %).
6. **Muestra y estadística:** 27 puntos anuales; p-valores OLS sin corrección por multiplicidad; cambios en el número de preguntas por examen (235/185/210) hacen que los porcentajes sean más comparables que los conteos brutos.
7. **Disponibilidad:** la web agregadora puede cambiar estructura o retirar contenido; el script cachea HTML/PDF temporalmente fuera del repo y no redistribuye enunciados.

## 6. Método reproducible

Script: `scripts/historico.py` (solo biblioteca estándar + `pandas`, `pyarrow`, `pymupdf`, `numpy`, `scipy`). No escribe datos ni enunciados dentro del repo; cachea todo en `/tmp/mir_historico` por defecto.

```bash
# Dependencias (o usar uv run scripts/historico.py)
python3 -m venv /tmp/mir_venv
/tmp/mir_venv/bin/pip install pandas pyarrow pymupdf numpy scipy

# Descarga/lee metadatos, valida contra HEAD-QA y FSE, e imprime tablas
/tmp/mir_venv/bin/python scripts/historico.py --cache /tmp/mir_historico

# Opciones útiles (si ya se validó o no hay red hacia Sanidad)
/tmp/mir_venv/bin/python scripts/historico.py --cache /tmp/mir_historico --skip-fse
/tmp/mir_venv/bin/python scripts/historico.py --cache /tmp/mir_historico --skip-headqa

# Limpiar la caché temporal
rm -rf /tmp/mir_historico
```

Pasos del script:

1. **Metadatos de la web (2000–2026):** recorre las páginas filtradas por año de `oposicionesgratis.com/mir/preguntas` (paginación de 20 en 20), extrae únicamente `año`, `materia` y marca `anulada` de la cabecera de cada tarjeta, y guarda el HTML bruto solo en caché temporal. El total esperado es 6.243 tarjetas = 6.189 no anuladas + 54 anuladas marcadas.
2. **Validación HEAD-QA:** descarga `es/train-00000-of-00001.parquet` de `alesi12/head_qa_v2`, filtra `category == "medicine"`, cuenta por año de convocatoria y compara con las no anuladas de la web para los exámenes 2014–2023.
3. **Validación FSE:** solicita token anónimo `client_no_identification` al portal FSE, descarga hojas de respuestas y cuadernillo `opcionSelect=C` de convocatorias 2021–2025 (exámenes 2022–2026), cuenta preguntas del PDF (210 en cada caso) y anuladas (respuesta vacía en la plantilla). No guarda enunciados.
4. **Cálculo:** agrega por materia y año; calcula total, cuota, ventanas 2022–2026 y 2024–2026, diferencia frente a 2017–2021, pendiente OLS de cuota anual y p-valor; imprime las tablas de cobertura, validación, distribución, tendencias y matriz reciente.

**Nota de publicación:** este informe solo contiene agregados; no reproduce enunciados, opciones ni respuestas de los exámenes.
