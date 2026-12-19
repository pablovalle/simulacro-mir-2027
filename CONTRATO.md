# Contrato mínimo — Banco MIR 2027 (web estática, GitHub Pages)

## 1. Alcance y estructura
- Web estática en HTML/CSS/JS vanilla, sin build ni backend, servida desde GitHub Pages con rutas relativas (`./data/banco.json`, sin `/` inicial).
- Banco: **210 preguntas originales** (200 ordinarias + 10 de reserva), **4 opciones** cada una, **1 correcta** y **explicación** obligatoria.
- Fuentes: **institucional oficial española** por pregunta (p. ej. MSCBS/Sanidad, BOE, AEMPS, INE, comunidades autónomas). Prohibidas fuentes no oficiales o de terceros.
- Contenido 100 % original: sin copiar enunciados ni opciones de exámenes oficiales ni de bancos comerciales (riesgo de derechos de autor).

## 2. Límites del contrato de datos
- Entrada de autoría (integración): `data/01.json` … `data/10.json`.
  - Cada archivo: **array de 21 objetos** (`{ ... }`), total 210 objetos.
  - Esquema de objeto (claves exactas, sin claves extra):
    - `id`: entero 1..210, único y consecutivo global (01.json: 1–21, 02.json: 22–42, …, 10.json: 190–210).
    - `area`: string no vacío.
    - `tema`: string no vacío.
    - `enunciado`: string no vacío (tronco de la pregunta).
    - `opciones`: array de **exactamente 4 strings** no vacíos, sin duplicados exactos.
    - `correcta`: entero **0..3** (índice de `opciones`).
    - `explicacion`: string no vacío (justifica la correcta y, si procede, el descarte).
    - `fuente`: string no vacío con **título concreto** del documento o norma (no solo el nombre del organismo).
    - `url`: string `https://` válida hacia fuente oficial española.
- Salida de integración: `data/banco.json`.
  - Formato: array de los 210 objetos anteriores en orden de `id` 1..210 (mismo esquema, sin transformaciones).
  - Generado por la integración a partir de `data/01.json`…`data/10.json`; **no se edita a mano**.
- Frontend: consume únicamente `./data/banco.json` mediante `fetch`; no conoce los `data/NN.json` individuales.
- Navegación/estado (examen, corrección, progreso) solo en memoria o `localStorage`; sin envío de datos a servidores.

## 3. Riesgos y mitigaciones
- **Fuentes no oficiales o inexistentes**: validar lista blanca de dominios oficiales (`*.gob.es`, `boe.es`, `aemps.es`, `ine.es`, `sanidad.gob.es`, portales autonómicos `*.es` oficiales) y comprobar URL (HTTP 200) y correspondencia con `fuente`.
- **Enlaces que caducan**: preferir URLs canónicas de BOE/portal; si una URL falla, el mantenedor la sustituye por otra oficial; no se acepta fuente genérica.
- **URLs `http://` o rutas absolutas**: prohibidas; el contrato exige `https://` y rutas relativas en el frontend.
- **Duplicados o copia de bancos oficiales**: revisión editorial y, si aplica, comprobación de originalidad; IDs únicos.
- **JSON roto / desincronización entre parciales y banco**: `banco.json` debe ser determinista y reproducir exactamente la concatenación ordenada; validación en integración.
- **Mayúsculas, acentos o comillas mal escapadas**: JSON válido (UTF-8 sin BOM) y strings no vacíos.
- **GitHub Pages y rutas**: sin rutas absolutas ni enlaces a recursos locales no relativos; `fetch` con `./data/banco.json` funciona en subruta de proyecto.
- **CORS/errores de red**: el frontend debe mostrar estado de error legible si falla `fetch` o validación de schema.
- **Pregunta sin explicación o con 2 correctas**: validación estructural (índice único) y editorial.

## 4. Criterios de aceptación y pruebas
1. **Estructural (integración):**
   - Existen `data/01.json`…`data/10.json`; cada uno es array de 21 objetos.
   - Total 210 objetos; `id` 1..210 único y en orden.
   - Cada objeto cumple esquema exacto: `area`, `tema`, `enunciado`, `opciones`, `correcta`, `explicacion`, `fuente`, `url`.
   - `opciones.length === 4`, strings no vacíos, sin duplicados; `correcta` entero 0..3.
   - `url` empieza por `https://` y su dominio pertenece a fuente oficial española; `fuente` tiene título concreto.
   - `data/banco.json` es array de 210 objetos idéntico a la concatenación ordenada de los parciales.
2. **Frontend (smoke en GitHub Pages / servidor estático):**
   - `index.html` carga con rutas relativas y sin errores de consola.
   - `fetch('./data/banco.json')` obtiene 210 preguntas y renderiza 4 opciones por pregunta.
   - Al elegir una opción se marca correcta/incorrecta, se muestra la explicación y la fuente con enlace `https://` abierto en pestaña nueva.
   - Funciona en subruta de GitHub Pages (p. ej. `/repo/`); sin peticiones a `data/01.json` desde el front.
3. **Editorial (muestra/auditoría):**
   - Revisión por muestreo de 210 preguntas: enunciado original, respuesta correcta justificada por la explicación y fuente concordante.
