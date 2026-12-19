# Simulacro MIR 2027 · Medicina

[Hacer el simulacro](https://pablovalle.github.io/simulacro-mir-2027/) · [Explorar tendencias y novedades](https://pablovalle.github.io/simulacro-mir-2027/estudio.html)

Examen de práctica independiente para la convocatoria del **23 de enero de 2027**. Sigue el formato de la [Orden SND/854/2026](https://www.boe.es/buscar/doc.php?id=BOE-A-2026-17429). Las preguntas son originales y los casos clínicos son ficticios.

## Cómo usarlo

- En **examen** tienes 4 horas y 30 minutos. Puedes revisar tu selección antes de terminar. El tiempo sigue corriendo al cerrar la pestaña.
- En **práctica** puedes consultar la respuesta, el razonamiento y la referencia de cada pregunta al corregirla.
- Las primeras 200 preguntas dan 3 puntos por acierto, restan 1 por error y dejan los blancos a cero. Las netas se calculan restando un tercio de punto por fallo al número de aciertos. Por ejemplo, 140 aciertos, 45 errores y 15 blancos dan 375 puntos brutos y 125 netas.
- El desglose por especialidad permite repasar todos los casos de un área. Las 10 reservas se corrigen por separado. En la prueba oficial la comisión determina qué reservas sustituyen a las preguntas anuladas. El simulacro no estima la puntuación normalizada ni el número de orden.
- El progreso queda en el almacenamiento local de ese navegador. Si borras los datos del sitio o cambias de dispositivo, no se transfiere el intento.

## Cómo se eligieron los temas

El [análisis histórico](investigacion/historico.md) estudia los temas de exámenes anteriores. El [gráfico por especialidad](https://pablovalle.github.io/simulacro-mir-2027/estudio.html#materias) compara además los recuentos de [ApruebaMIR](https://apruebamir.com/mir-en-datos) y [RadarMIR](https://radarmir.com/estadisticas) en su propia clasificación. Ambos cubren años comunes y sus totales no deben sumarse. La proporción se calcula dentro de cada periodo para tener en cuenta los cambios de longitud de la prueba.

El [repaso de novedades](investigacion/novedades.md) explica por qué ciertos cambios en España merecen estudio. La distribución del simulacro es docente. Combina áreas frecuentes y menos representadas, sin atribuir probabilidades a preguntas futuras. Los hallazgos de exploraciones y pruebas de imagen se describen en texto.

Material educativo elaborado con ayuda de IA. Incluye referencias para contrastar las correcciones. La revisión puede dejar errores y no equivale a una validación clínica oficial. La autorización de un medicamento para una indicación, su comercialización y su financiación pública son conceptos distintos. Para comunicar una posible errata, [abre una incidencia](https://github.com/pablovalle/simulacro-mir-2027/issues/new) indicando el comienzo del enunciado y una referencia española, sin datos personales.

## Mantenimiento

La web es estática y se publica desde la raíz de la rama `main` en GitHub Pages. Se debe acceder por HTTP o HTTPS, ya que el navegador carga los datos mediante `fetch`. Las claves de respuesta son públicas. No hay cuentas ni se envían respuestas a un servidor de corrección.

Los diez archivos de autoría siguen el [esquema del banco](CONTRATO.md). Los identificadores internos son estables y el orden de presentación intercala especialidades. Para regenerar los datos y la página de estudio desde la raíz se utiliza Python 3 con `requests`, `beautifulsoup4` y `Markdown`.

```sh
python3 scripts/banco.py
python3 scripts/banco.py --check
python3 -m unittest discover -s tests
python3 scripts/tendencias.py
python3 scripts/estudio.py
```

El cálculo de tendencias necesita acceso a las dos fuentes. Revisa sus periodos y categorías antes de actualizar la serie almacenada. Para modificar la página de estudio, edita los informes, la plantilla de `scripts` o sus recursos en `assets` y vuelve a generarla.

El [análisis léxico de 2000 a 2012](investigacion/archivo.md) se reproduce con `python3 scripts/archivo.py`. Para comprobar los archivos enlazados antes de publicar, ejecuta `python3 scripts/verificar_pages.py --local`. Después del despliegue, usa `python3 scripts/verificar_pages.py` para contrastar el contenido publicado con los archivos locales.

Las pruebas de interacción en Chromium se ejecutan con Node.js, `npm ci` y `npx playwright-core install chromium --only-shell`, seguidos de `npm test`. También puedes indicar un Chromium ya instalado con `CHROMIUM=/ruta/al/ejecutable npm test`. Simulan una subruta de Pages mediante interceptación local, con el banco real. Comprueban ambos modos, el reloj, las reservas, el almacenamiento, los filtros, el ajuste a pantallas pequeñas y las 210 correcciones. Para verificar también las fuentes por HTTP se puede usar `python3 scripts/banco.py --check --urls`. Un estado HTTP correcto no demuestra por sí solo validez clínica.

Con `python3 scripts/cima.py` se consultan los registros reconocibles de las fichas de CIMA citadas. El estado administrativo no sustituye la comprobación de la indicación en la sección 4.1 ni el estudio de las contraindicaciones de la sección 4.3.

Las fuentes tipográficas Inter y Fraunces se sirven desde el propio repositorio con sus [licencias OFL](assets/fonts/).

Consulta también los [recuentos por concepto en los cuadernillos oficiales de 2022–2026](investigacion/temas.md). Tras descargar los cuadernos con [el procedimiento del informe histórico](investigacion/historico.md), ejecuta `python3 scripts/temas.py` con Poppler instalado. El programa comprueba la secuencia de números de las 210 preguntas y sus cuatro opciones antes de contar menciones en cada examen.

Para repetir las pruebas sobre la versión pública en un perfil de Chromium desechable y sin interceptar las peticiones, usa `PAGES_URL=https://pablovalle.github.io/simulacro-mir-2027/ npm test`. La prueba contrasta el contenido completo del cuestionario con el banco local.
