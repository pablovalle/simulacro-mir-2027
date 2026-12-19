#!/usr/bin/env python3
"""Integración y validación del banco MIR 2027.

Uso (Python 3, solo biblioteca estándar):

    python3 scripts/banco.py
        Valida data/01.json ... data/10.json (21 preguntas cada uno, IDs
        1..210 consecutivos) y genera data/banco.json de forma determinista.

    python3 scripts/banco.py --check
        Valida los parciales y compara data/banco.json con la concatenación
        ordenada esperada, sin escribir ni modificar nada. Devuelve 0 si
        coinciden exactamente y 1 si hay errores o desincronización.

    python3 scripts/banco.py --urls [--workers 8] [--timeout 15]
        Además de lo anterior, realiza un GET en paralelo a cada URL única del
        banco (tolerante a fallos: los errores de red, TLS, timeout o HTTP no
        abortan el resto). Informa del título HTML o de si es un PDF. Si se usa
        sin --check, también genera data/banco.json. Si alguna URL falla,
        devuelve 1 tras mostrar el informe completo.

    python3 scripts/banco.py --data-dir RUTA ...
        Permite usar otro directorio de datos (útil para pruebas sintéticas en
        un directorio temporal). Por defecto usa ./data junto a la raíz del
        repositorio.

La validación comprueba esquema exacto, tipos, opciones (4 no vacías y sin
duplicados exactos), índice correcta 0..3, fuente con título concreto (se
rechazan nombres genéricos de organismo/portal y URLs sueltas) y URL https://
válida perteneciente a la lista blanca de fuentes oficiales españolas:
*.gob.es, boe.es, aemps.es (incl. cima.aemps.es), ine.es, isciii.es,
guiasalud.es, sanidad.gob.es, portales autonómicos oficiales y dominios de
servicios/hospitales públicos autonómicos (incl. .gencat.cat/.cat, .euskadi.eus
y equivalentes). Las URLs http://, relativas, con credenciales o de dominios
ajenos se rechazan.

El JSON se escribe en UTF-8 sin BOM, con indentación de 2 espacios y salto de
línea final; --check exige que data/banco.json sea semánticamente idéntico a la
concatenación ordenada de data/01.json..data/10.json.
"""

from __future__ import annotations

import argparse
import codecs
import json
import os
import re
import socket
import sys
import tempfile
import unicodedata
from concurrent.futures import ThreadPoolExecutor, as_completed
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Callable, Iterable, Optional
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

TOTAL_FILES = 10
PER_FILE = 21
TOTAL_QUESTIONS = TOTAL_FILES * PER_FILE

SCHEMA_KEYS = frozenset(
    {
        "id",
        "area",
        "tema",
        "enunciado",
        "opciones",
        "correcta",
        "explicacion",
        "fuente",
        "url",
    }
)

# Sufijos de dominios institucionales oficiales españoles. Se acepta el dominio
# exacto o cualquier subdominio (con separador de punto, no por sufijo textual).
OFFICIAL_DOMAIN_SUFFIXES = frozenset(
    {
        # Estatales / agencias
        "gob.es",
        "boe.es",
        "aemps.es",
        "ine.es",
        "isciii.es",
        "insst.es",
        "guiasalud.es",
        "mscbs.es",
        "imserso.es",
        "ingesa.es",
        "seg-social.es",
        "seguridadsocial.es",
        # Comunidades autónomas y servicios de salud / hospitales públicos
        # con dominio propio o sufijo autonómico oficial.
        "gencat.cat",
        "catsalut.cat",
        "euskadi.eus",
        "osakidetza.eus",
        "xunta.gal",
        "sergas.gal",
        "sergas.es",
        "juntadeandalucia.es",
        "andalucia.es",
        "comunidad.madrid",
        "madrid.org",
        "asturias.es",
        "cantabria.es",
        "gva.es",
        "aragon.es",
        "castillalamancha.es",
        "castillayleon.es",
        "jcyl.es",
        "saludcastillayleon.es",
        "juntaex.es",
        "extremadura.es",
        "saludextremadura.es",
        "caib.es",
        "ibsalut.es",
        "gobiernodecanarias.org",
        "gobcan.es",
        "carm.es",
        "murciasalud.es",
        "navarra.es",
        "saludnavarra.es",
        "larioja.org",
        "riojasalud.es",
        "ceuta.es",
        "melilla.es",
        "jccm.es",
        "sescam.es",
        "scsalud.es",
        "sespa.es",
    }
)

# Dominios propios de hospitales/consorcios públicos autonómicos (además de
# los que ya cuelgan de los sufijos autonómicos anteriores).
OFFICIAL_PUBLIC_HOSPITAL_DOMAINS = frozenset(
    {
        "hospitalclinic.cat",
        "hospitalclinic.org",
        "hospitalvallhebron.cat",
        "vallhebron.cat",
        "parcdelsalutmar.cat",
        "hospitaldelmar.cat",
        "bellvitgehospital.cat",
        "hospitalgermanstrias.cat",
        "santpau.cat",
        "hcsc.es",
        "h12o.es",
        "hospital12octubre.es",
        "hospitalramonycajal.es",
        "hospitalinfantaleonor.es",
        "hospitalregionaldemalaga.es",
        "hospitalvirgendelrocio.es",
        "manualclinico.hospitaluvrocio.es",
        "hospitalcruces.es",
        "hospitalcruces.eus",
        "hospitalmiguelservet.es",
        "hospitalrioortega.es",
        "hospitalvalme.es",
        "huvn.es",
        "hospitalreinasofia.es",
        "hospitaltorrecardenas.es",
        "huca.es",
        "hospitalninojesus.es",
    }
)

GENERIC_SOURCES = frozenset(
    {
        "boe",
        "boe.es",
        "boletin oficial del estado",
        "aemps",
        "aemps.es",
        "agencia espanola de medicamentos y productos sanitarios",
        "agencia espanola de medicamentos y productos sanitarios aemps",
        "cima",
        "cima aemps es",
        "ine",
        "ine.es",
        "instituto nacional de estadistica",
        "instituto nacional de estadistica ine",
        "isciii",
        "isciii es",
        "insst.es",
        "instituto de salud carlos iii",
        "instituto de salud carlos iii isciii",
        "guiasalud",
        "guia salud",
        "guiasalud.es",
        "sanidad",
        "salud",
        "ministerio de sanidad",
        "ministerio de sanidad y consumo",
        "ministerio de sanidad y politica social",
        "ministerio de sanidad servicios sociales e igualdad",
        "ministerio de sanidad consumo y bienestar social",
        "ministerio de sanidad consumo y bienestar social mscbs",
        "mscbs",
        "msc",
        "servicio nacional de salud",
        "sns",
        "servicio andaluz de salud",
        "sas",
        "sergas",
        "servizo galego de saude",
        "osakidetza",
        "servicio vasco de salud",
        "catsalut",
        "servei catala de la salut",
        "salut",
        "consejeria de sanidad",
        "consejeria de salud",
        "consejeria de sanidad universal y salud publica",
        "comunidad de madrid",
        "junta de andalucia",
        "generalitat de catalunya",
        "generalitat valenciana",
        "gobierno de aragon",
        "gobierno de canarias",
        "junta de castilla y leon",
        "junta de comunidades de castilla-la mancha",
        "junta de extremadura",
        "gobierno de navarra",
        "gobierno de la rioja",
        "principado de asturias",
        "gobierno de cantabria",
        "region de murcia",
        "govern de les illes balears",
        "ciudad autonoma de ceuta",
        "ciudad autonoma de melilla",
        "gobierno de espana",
        "administracion general del estado",
        "portal de transparencia",
    }
)

HOST_RE = re.compile(
    r"^(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$"
)
DOMAIN_ONLY_RE = re.compile(
    r"^(?:https?://)?(?:www\.)?[a-z0-9-]+(?:\.[a-z0-9-]+)+\.(?:[a-z]{2,})(?:/\S*)?$"
)

HTTP_USER_AGENT = (
    "Mozilla/5.0 (compatible; BancoMIR2027-validator/1.0; +https://github.com/)"
)
MAX_BODY_BYTES = 512 * 1024


class BancoError(Exception):
    """Error de lectura, validación o comparación del banco."""


def _normalize_source(value: str) -> str:
    """Minúsculas, sin acentos, sin puntuación de borde y espacios colapsados."""
    text = unicodedata.normalize("NFKD", value)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.lower()
    text = re.sub(r"\([^)]*\)", " ", text)
    text = re.sub(r"[.,;:()\[\]{}]+", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def is_generic_source(fuente: str) -> bool:
    """True si la fuente es solo un organismo/portal genérico o una URL suelta."""
    if not isinstance(fuente, str):
        return True
    stripped = fuente.strip()
    if not stripped:
        return True
    raw_lower = stripped.lower().rstrip(".;:")
    if DOMAIN_ONLY_RE.fullmatch(raw_lower):
        return True
    normalized = _normalize_source(stripped)
    if not normalized:
        return True
    if normalized in GENERIC_SOURCES:
        return True
    # "BOE (organismo)" ya se reduce sin paréntesis; también se prueba con el
    # texto completo normalizado conservando paréntesis por si acaso.
    raw_normalized = unicodedata.normalize("NFKD", stripped)
    raw_normalized = "".join(
        ch for ch in raw_normalized if not unicodedata.combining(ch)
    ).lower()
    raw_normalized = re.sub(r"\s+", " ", raw_normalized).strip(" .;:")
    return raw_normalized in GENERIC_SOURCES


def is_official_host(host: str) -> bool:
    """Comprueba que el host sea de la lista blanca oficial española."""
    if not isinstance(host, str):
        return False
    host = host.lower().rstrip(".")
    if not host or not HOST_RE.fullmatch(host):
        return False
    all_allowed = OFFICIAL_DOMAIN_SUFFIXES | OFFICIAL_PUBLIC_HOSPITAL_DOMAINS
    for domain in all_allowed:
        if host == domain or host.endswith("." + domain):
            return True
    return False


def validate_url(url: Any) -> list[str]:
    """Devuelve lista de errores de una URL (vacía si es válida y oficial)."""
    if not isinstance(url, str) or not url.strip():
        return ["url debe ser un string no vacío"]
    errors: list[str] = []
    if url != url.strip():
        errors.append("url no debe tener espacios al inicio o al final")
    if any(ch.isspace() or ord(ch) < 32 for ch in url):
        errors.append("url no debe contener espacios ni caracteres de control")
    if "\\" in url:
        errors.append("url contiene barra invertida no permitida")
    if not url.startswith("https://"):
        errors.append("url debe empezar por https://")
        return errors
    try:
        parsed = urlsplit(url)
        host = parsed.hostname
        port = parsed.port  # fuerza validación del puerto si existe
    except ValueError as exc:
        return errors + [f"url mal formada: {exc}"]
    if parsed.scheme != "https":
        errors.append("url debe usar el esquema https")
    if parsed.username is not None or parsed.password is not None or "@" in parsed.netloc:
        errors.append("url no debe incluir credenciales (@) en el dominio")
    if not host:
        errors.append("url sin dominio")
    elif not is_official_host(host):
        errors.append(
            f"dominio no oficial español: {host!r} (no está en la lista blanca)"
        )
    if port is not None and not (1 <= port <= 65535):
        errors.append("puerto de url fuera de rango")
    return errors


def validate_question(obj: Any, expected_id: int, where: str) -> list[str]:
    """Valida un objeto pregunta y devuelve todos sus errores."""
    if not isinstance(obj, dict):
        return [f"{where}: debe ser un objeto JSON"]

    errors: list[str] = []
    keys = set(obj.keys())
    missing = sorted(SCHEMA_KEYS - keys)
    extra = sorted(keys - SCHEMA_KEYS)
    if missing:
        errors.append(f"{where}: faltan claves: {', '.join(missing)}")
    if extra:
        errors.append(f"{where}: claves extra no permitidas: {', '.join(extra)}")

    if "id" in obj:
        value = obj["id"]
        if type(value) is not int:
            errors.append(f"{where}: id debe ser entero (sin booleanos)")
        elif value != expected_id:
            errors.append(f"{where}: id={value}, se esperaba {expected_id}")
        elif not (1 <= value <= TOTAL_QUESTIONS):
            errors.append(f"{where}: id fuera de rango 1..{TOTAL_QUESTIONS}")

    for field in ("area", "tema", "enunciado", "explicacion", "fuente"):
        if field not in obj:
            continue
        value = obj[field]
        if not isinstance(value, str):
            errors.append(f"{where}: {field} debe ser string")
        elif not value.strip():
            errors.append(f"{where}: {field} no puede estar vacío")
        elif field == "fuente" and is_generic_source(value):
            errors.append(
                f"{where}: fuente debe ser un título concreto, no un organismo/"
                f"portal genérico ni una URL ({value!r})"
            )

    if "opciones" in obj:
        opciones = obj["opciones"]
        if not isinstance(opciones, list):
            errors.append(f"{where}: opciones debe ser un array")
        else:
            if len(opciones) != 4:
                errors.append(
                    f"{where}: opciones debe tener exactamente 4 elementos "
                    f"(tiene {len(opciones)})"
                )
            for idx, option in enumerate(opciones):
                if not isinstance(option, str):
                    errors.append(f"{where}: opciones[{idx}] debe ser string")
                elif not option.strip():
                    errors.append(f"{where}: opciones[{idx}] no puede estar vacía")
            if all(isinstance(o, str) for o in opciones):
                if len(set(opciones)) != len(opciones):
                    errors.append(f"{where}: opciones contiene duplicados exactos")

    if "correcta" in obj:
        correcta = obj["correcta"]
        if type(correcta) is not int:
            errors.append(f"{where}: correcta debe ser entero 0..3 (sin booleanos)")
        elif not (0 <= correcta <= 3):
            errors.append(f"{where}: correcta debe estar entre 0 y 3")

    if "url" in obj:
        for error in validate_url(obj["url"]):
            errors.append(f"{where}: {error}")

    return errors


def _reject_json_constant(value: str) -> None:
    raise ValueError(f"constante JSON no estándar no permitida: {value}")


def _no_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"clave JSON duplicada: {key!r}")
        result[key] = value
    return result


def read_json_file(path: Path) -> Any:
    """Lee un JSON UTF-8 sin BOM y rechaza JSON inválido o duplicado."""
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise BancoError(f"{path}: no se puede leer ({exc})") from exc
    if raw.startswith(codecs.BOM_UTF8):
        raise BancoError(f"{path}: el JSON no debe tener BOM UTF-8")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise BancoError(f"{path}: no es UTF-8 válido ({exc})") from exc
    try:
        return json.loads(
            text,
            object_pairs_hook=_no_duplicate_keys,
            parse_constant=_reject_json_constant,
        )
    except (json.JSONDecodeError, ValueError) as exc:
        raise BancoError(f"{path}: JSON inválido ({exc})") from exc


def load_and_validate_partials(data_dir: Path) -> list[dict[str, Any]]:
    """Carga y valida data/01.json..data/10.json; lanza BancoError si falla."""
    if not data_dir.is_dir():
        raise BancoError(f"Directorio de datos inexistente: {data_dir}")

    errors: list[str] = []
    questions: list[dict[str, Any]] = []

    for number in range(1, TOTAL_FILES + 1):
        filename = f"{number:02d}.json"
        path = data_dir / filename
        if not path.is_file():
            errors.append(f"Falta el parcial obligatorio: {path}")
            continue
        try:
            data = read_json_file(path)
        except BancoError as exc:
            errors.append(str(exc))
            continue
        if not isinstance(data, list):
            errors.append(f"{path}: debe ser un array de {PER_FILE} objetos")
            continue
        if len(data) != PER_FILE:
            errors.append(
                f"{path}: debe contener exactamente {PER_FILE} objetos "
                f"(contiene {len(data)})"
            )
        base = (number - 1) * PER_FILE
        for index, obj in enumerate(data):
            expected_id = base + index + 1
            where = f"{filename}[{index}] (id esperado {expected_id})"
            item_errors = validate_question(obj, expected_id, where)
            if item_errors:
                errors.extend(item_errors)
            elif not errors:
                # Solo se acumulan objetos válidos si no hubo errores previos;
                # de todos modos, cualquier error hace fallar la integración.
                questions.append(obj)

    if errors:
        raise BancoError("\n".join(errors))

    # Salvaguardas finales de integridad global.
    ids = [q.get("id") for q in questions]
    if len(questions) != TOTAL_QUESTIONS:
        raise BancoError(
            f"Total de preguntas inválido: {len(questions)}; "
            f"se esperaban {TOTAL_QUESTIONS}"
        )
    if ids != list(range(1, TOTAL_QUESTIONS + 1)):
        raise BancoError("Los IDs globales no son únicos y consecutivos del 1 al 210")

    return questions


def serialize_banco(questions: list[dict[str, Any]]) -> str:
    """Serialización determinista: UTF-8, 2 espacios y salto final."""
    return json.dumps(questions, ensure_ascii=False, indent=2) + "\n"


def write_banco_atomic(path: Path, questions: list[dict[str, Any]]) -> None:
    """Escribe el banco de forma atómica y determinista."""
    text = serialize_banco(questions)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(
            prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent)
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
            os.replace(tmp_name, path)
        except Exception:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise
    except OSError as exc:
        raise BancoError(f"{path}: no se puede escribir ({exc})") from exc


def check_banco_file(path: Path, expected: list[dict[str, Any]]) -> None:
    """Comprueba que el banco existente coincide con la concatenación esperada."""
    if not path.is_file():
        raise BancoError(
            f"{path}: no existe; ejecuta primero sin --check para generarlo"
        )
    actual = read_json_file(path)
    if not isinstance(actual, list):
        raise BancoError(f"{path}: debe ser un array de preguntas")
    if actual == expected:
        return
    if len(actual) != len(expected):
        raise BancoError(
            f"{path}: no coincide; contiene {len(actual)} objetos y se esperaban "
            f"{len(expected)}"
        )
    for index, (got, want) in enumerate(zip(actual, expected)):
        if got != want:
            wanted_id = want.get("id") if isinstance(want, dict) else "?"
            if isinstance(got, dict) and isinstance(want, dict):
                changed = sorted(
                    key
                    for key in set(got) | set(want)
                    if got.get(key) != want.get(key)
                )
                detail = f"claves distintas: {', '.join(changed)}"
            else:
                detail = "tipo de objeto distinto"
            raise BancoError(
                f"{path}: no coincide con los parciales; primera diferencia en "
                f"índice {index} (id esperado {wanted_id}): {detail}"
            )
    raise BancoError(f"{path}: no coincide con los parciales")


def _content_type(headers: Any) -> str:
    if headers is None:
        return ""
    if hasattr(headers, "get_content_type"):
        try:
            return str(headers.get_content_type()).lower()
        except Exception:
            pass
    if hasattr(headers, "get"):
        try:
            value = headers.get("Content-Type", "")
        except Exception:
            value = ""
        return str(value).split(";", 1)[0].strip().lower()
    return ""


def _charset(headers: Any) -> Optional[str]:
    if headers is None:
        return None
    if hasattr(headers, "get_content_charset"):
        try:
            value = headers.get_content_charset()
            if value:
                return str(value)
        except Exception:
            pass
    if hasattr(headers, "get"):
        try:
            value = headers.get("Content-Type", "")
        except Exception:
            value = ""
        match = re.search(r"charset\s*=\s*['\"]?([A-Za-z0-9._-]+)", str(value), re.I)
        if match:
            return match.group(1)
    return None


class _TitleParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_title = False
        self.found = False
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, Optional[str]]]) -> None:
        if tag.lower() == "title" and not self.found and not self.in_title:
            self.in_title = True

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title" and self.in_title:
            self.in_title = False
            self.found = True

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.parts.append(data)


def extract_html_title(html_text: str) -> Optional[str]:
    """Extrae y normaliza el primer <title> de un HTML; None si no hay."""
    parser = _TitleParser()
    try:
        parser.feed(html_text)
        parser.close()
    except Exception:
        pass
    title = re.sub(r"\s+", " ", "".join(parser.parts)).strip()
    return title or None


def _decode_body(data: bytes, charset: Optional[str]) -> str:
    encodings = []
    if charset:
        encodings.append(charset)
    encodings.extend(["utf-8", "latin-1"])
    for encoding in encodings:
        try:
            return data.decode(encoding, errors="strict")
        except (LookupError, UnicodeDecodeError):
            continue
    return data.decode("utf-8", errors="replace")


def fetch_url_info(url: str, timeout: float = 15.0) -> dict[str, Any]:
    """GET real a una URL y devuelve estado, tipo, título o marca PDF."""
    request = Request(
        url,
        headers={
            "User-Agent": HTTP_USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/pdf;q=0.9,*/*;q=0.8",
            "Accept-Language": "es-ES,es;q=0.9,ca;q=0.8,eu;q=0.7",
        },
        method="GET",
    )
    with urlopen(request, timeout=timeout) as response:
        status = getattr(response, "status", None)
        if status is None:
            getcode = getattr(response, "getcode", None)
            status = getcode() if callable(getcode) else None
        headers = getattr(response, "headers", None)
        final_url = (
            response.geturl() if hasattr(response, "geturl") else url
        )
        content_type = _content_type(headers)
        charset = _charset(headers)
        body = response.read(MAX_BODY_BYTES)
        if isinstance(body, str):
            body = body.encode("utf-8", errors="replace")

    is_pdf = (
        content_type == "application/pdf"
        or bytes(body).lstrip()[:5] == b"%PDF-"
    )
    if is_pdf:
        return {
            "status": status,
            "final_url": final_url,
            "content_type": content_type,
            "kind": "pdf",
            "title": None,
        }

    title = extract_html_title(_decode_body(body, charset))
    if "html" in content_type or title is not None:
        kind = "html"
    else:
        kind = content_type or "otro"
    return {
        "status": status,
        "final_url": final_url,
        "content_type": content_type,
        "kind": kind,
        "title": title,
    }


def check_url(
    url: str,
    timeout: float = 15.0,
    fetcher: Optional[Callable[[str, float], dict[str, Any]]] = None,
) -> dict[str, Any]:
    """Comprueba una URL sin propagar excepciones (tolerante a fallos)."""
    func = fetcher or fetch_url_info
    try:
        info = func(url, timeout)
        if not isinstance(info, dict):
            raise TypeError("el comprobador devolvió un resultado no válido")
        status = info.get("status")
        if status is not None and not (200 <= int(status) < 300):
            return {
                "url": url,
                "ok": False,
                "status": status,
                "error": f"HTTP {status}",
            }
        result = dict(info)
        result["url"] = url
        result["ok"] = True
        return result
    except HTTPError as exc:
        return {
            "url": url,
            "ok": False,
            "status": getattr(exc, "code", None),
            "error": f"HTTP {getattr(exc, 'code', '?')} {getattr(exc, 'reason', '')}".strip(),
        }
    except (socket.timeout, TimeoutError) as exc:
        return {
            "url": url,
            "ok": False,
            "error": f"timeout: {exc or 'tiempo agotado'}",
        }
    except URLError as exc:
        reason = getattr(exc, "reason", exc)
        if isinstance(reason, (socket.timeout, TimeoutError)):
            return {"url": url, "ok": False, "error": f"timeout: {reason}"}
        return {"url": url, "ok": False, "error": f"URLError: {reason}"}
    except Exception as exc:  # red, TLS, descarga, parseo... nunca abortar el lote
        return {
            "url": url,
            "ok": False,
            "error": f"{type(exc).__name__}: {exc}",
        }


def check_urls(
    urls: Iterable[str],
    timeout: float = 15.0,
    workers: int = 8,
    fetcher: Optional[Callable[[str, float], dict[str, Any]]] = None,
) -> list[dict[str, Any]]:
    """Comprueba URLs únicas con GET en paralelo, conservando su orden."""
    unique: list[str] = []
    seen: set[str] = set()
    for url in urls:
        if url not in seen:
            seen.add(url)
            unique.append(url)
    if not unique:
        return []
    max_workers = max(1, min(int(workers), len(unique)))
    results: list[Optional[dict[str, Any]]] = [None] * len(unique)
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(check_url, url, timeout, fetcher): index
            for index, url in enumerate(unique)
        }
        for future in as_completed(futures):
            index = futures[future]
            url = unique[index]
            try:
                results[index] = future.result()
            except Exception as exc:
                results[index] = {
                    "url": url,
                    "ok": False,
                    "error": f"error interno: {type(exc).__name__}: {exc}",
                }
    return [item for item in results if item is not None]


def urls_by_question(questions: list[dict[str, Any]]) -> dict[str, list[Any]]:
    mapping: dict[str, list[Any]] = {}
    for question in questions:
        url = question.get("url")
        if isinstance(url, str):
            mapping.setdefault(url, []).append(question.get("id"))
    return mapping


def format_url_report(
    results: list[dict[str, Any]], mapping: dict[str, list[Any]]
) -> str:
    lines: list[str] = []
    ok_count = 0
    for result in results:
        url = result.get("url", "?")
        ids = mapping.get(url, [])
        id_label = ",".join(str(item) for item in ids)
        suffix = f" [ids {id_label}]" if id_label else ""
        if result.get("ok"):
            ok_count += 1
            if result.get("kind") == "pdf":
                detail = "PDF"
            else:
                title = result.get("title")
                if title:
                    detail = f"Título: {title}"
                else:
                    content_type = result.get("content_type") or "sin título"
                    detail = f"HTML sin <title> ({content_type})"
            status = result.get("status")
            status_text = f"HTTP {status} | " if status is not None else ""
            lines.append(f"[OK] {url}{suffix} -> {status_text}{detail}")
        else:
            error = result.get("error") or "error desconocido"
            lines.append(f"[FALLO] {url}{suffix} -> {error}")
    failures = len(results) - ok_count
    lines.append(
        f"Resumen URLs: {len(results)} comprobadas | {ok_count} OK | "
        f"{failures} fallos"
    )
    return "\n".join(lines)


def main(argv: Optional[list[str]] = None) -> int:
    default_data_dir = Path(__file__).resolve().parent.parent / "data"
    parser = argparse.ArgumentParser(
        description=(
            "Valida e integra data/01.json..data/10.json en data/banco.json "
            "según CONTRATO.md"
        )
    )
    parser.add_argument(
        "--data-dir",
        default=str(default_data_dir),
        help="Directorio con 01.json..10.json y banco.json (por defecto ./data)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="No escribe: valida y compara banco.json con los parciales",
    )
    parser.add_argument(
        "--urls",
        action="store_true",
        help="Hace GET en paralelo a las URLs únicas e informa título o PDF",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=8,
        help="Número de hilos para --urls (por defecto 8)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=15.0,
        help="Timeout en segundos por URL para --urls (por defecto 15)",
    )
    args = parser.parse_args(argv)

    if args.workers < 1:
        print("Error: --workers debe ser un entero >= 1", file=sys.stderr)
        return 2
    if args.timeout <= 0:
        print("Error: --timeout debe ser mayor que 0", file=sys.stderr)
        return 2

    data_dir = Path(args.data_dir)
    try:
        questions = load_and_validate_partials(data_dir)
    except BancoError as exc:
        print(f"Error de validación:\n{exc}", file=sys.stderr)
        return 1

    banco_path = data_dir / "banco.json"
    if args.check:
        try:
            check_banco_file(banco_path, questions)
        except BancoError as exc:
            print(f"Error de comprobación:\n{exc}", file=sys.stderr)
            return 1
        print(
            f"OK: {banco_path} coincide con los {TOTAL_QUESTIONS} objetos de "
            "01.json..10.json"
        )
    else:
        try:
            write_banco_atomic(banco_path, questions)
        except BancoError as exc:
            print(f"Error de escritura:\n{exc}", file=sys.stderr)
            return 1
        print(
            f"OK: generado {banco_path} con {len(questions)} preguntas "
            f"(ids 1..{TOTAL_QUESTIONS})"
        )

    if args.urls:
        mapping = urls_by_question(questions)
        results = check_urls(
            mapping.keys(),
            timeout=args.timeout,
            workers=args.workers,
        )
        print(format_url_report(results, mapping))
        if any(not result.get("ok") for result in results):
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
