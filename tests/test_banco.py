#!/usr/bin/env python3
"""Pruebas de integración de scripts/banco.py con datos sintéticos.

Todas las pruebas crean sus propios parciales 01.json..10.json en un
directorio temporal (nunca leen ni modifican data/ real). Ejecutar con:

    python3 -m unittest tests/test_banco.py -v
    python3 -m unittest discover -s tests -p 'test_*.py' -v
"""

from __future__ import annotations

import codecs
import contextlib
import copy
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import threading
import unittest
from email.message import Message
from pathlib import Path
from unittest import mock
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "banco.py"

spec = importlib.util.spec_from_file_location("banco", SCRIPT)
assert spec is not None and spec.loader is not None
banco = importlib.util.module_from_spec(spec)
sys.modules["banco"] = banco
spec.loader.exec_module(banco)

OFFICIAL_URLS = [
    "https://www.sanidad.gob.es/areas/promocionPrevencion/ejemplo",
    "https://www.boe.es/buscar/act.php?id=BOE-A-1986-10499",
    "https://cima.aemps.es/cima/publico/detalle.html?nregistro=12345",
    "https://www.aemps.gob.es/medicamentosUsoHumano/ejemplo/",
    "https://www.ine.es/dyngs/INEbase/es/ejemplo.htm",
    "https://www.isciii.es/QueHacemos/ejemplo/Paginas/default.aspx",
    "https://scielo.isciii.es/scielo.php?script=sci_arttext",
    "https://guiasalud.es/ejemplo",
    "https://salut.gencat.cat/es/ejemplo/",
    "https://www.gencat.cat/salut/ejemplo/",
    "https://www.hospitalclinic.cat/es/ejemplo",
    "https://www.hospitalvallhebron.cat/es/ejemplo",
    "https://www.euskadi.eus/ejemplo/",
    "https://www.osakidetza.euskadi.eus/ejemplo/",
    "https://www.comunidad.madrid/hospital/ramonycajal/ejemplo",
    "https://www.saludcastillayleon.es/es/ejemplo",
    "https://www.juntadeandalucia.es/salud/ejemplo",
    "https://www.sergas.gal/ejemplo",
]


def make_question(qid: int, url: str | None = None) -> dict:
    return {
        "id": qid,
        "area": f"Área sintética {(qid - 1) // 21 + 1}",
        "tema": f"Tema sintético {qid}",
        "enunciado": f"¿Enunciado sintético original número {qid}?",
        "opciones": [
            f"Opción A sintética {qid}",
            f"Opción B sintética {qid}",
            f"Opción C sintética {qid}",
            f"Opción D sintética {qid}",
        ],
        "correcta": qid % 4,
        "explicacion": f"Explicación sintética que justifica la respuesta {qid}.",
        "fuente": f"Norma sintética {qid}/2024, de 1 de enero, de prueba",
        "url": url or OFFICIAL_URLS[(qid - 1) % len(OFFICIAL_URLS)],
    }


def make_questions() -> list[dict]:
    return [make_question(qid) for qid in range(1, 211)]


def write_partials(data_dir: Path, questions: list[dict]) -> None:
    data_dir.mkdir(parents=True, exist_ok=True)
    for number in range(1, 11):
        chunk = questions[(number - 1) * 21 : number * 21]
        path = data_dir / f"{number:02d}.json"
        path.write_text(
            json.dumps(chunk, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )


def run_cli(data_dir: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--data-dir", str(data_dir), *args],
        capture_output=True,
        text=True,
        timeout=30,
    )


def fake_headers(content_type: str) -> Message:
    headers = Message()
    headers["Content-Type"] = content_type
    return headers


class FakeResponse:
    def __init__(
        self,
        body: bytes,
        content_type: str,
        status: int = 200,
        url: str = "https://www.sanidad.gob.es/ejemplo",
    ) -> None:
        self.body = body
        self.headers = fake_headers(content_type)
        self.status = status
        self.url = url

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, *exc_info: object) -> bool:
        return False

    def read(self, amount: int = -1) -> bytes:
        if amount is None or amount < 0:
            return self.body
        return self.body[:amount]

    def geturl(self) -> str:
        return self.url

    def getcode(self) -> int:
        return self.status


class BancoIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.data_dir = Path(self.tmp.name) / "data"
        self.questions = make_questions()
        write_partials(self.data_dir, self.questions)

    def test_genera_banco_valido_y_check_coincide(self) -> None:
        result = run_cli(self.data_dir)
        self.assertEqual(result.returncode, 0, result.stderr)
        banco_path = self.data_dir / "banco.json"
        self.assertTrue(banco_path.is_file())
        raw = banco_path.read_bytes()
        self.assertFalse(raw.startswith(codecs.BOM_UTF8))
        self.assertTrue(raw.endswith(b"\n"))
        actual = json.loads(raw.decode("utf-8"))
        self.assertEqual(actual, self.questions)
        self.assertEqual([q["id"] for q in actual], list(range(1, 211)))
        self.assertEqual(len(actual), 210)

        before = banco_path.read_bytes()
        check = run_cli(self.data_dir, "--check")
        self.assertEqual(check.returncode, 0, check.stderr)
        self.assertIn("coincide", check.stdout)
        self.assertEqual(banco_path.read_bytes(), before)

    def test_generacion_determinista(self) -> None:
        first = run_cli(self.data_dir)
        self.assertEqual(first.returncode, 0, first.stderr)
        banco_path = self.data_dir / "banco.json"
        raw1 = banco_path.read_bytes()
        second = run_cli(self.data_dir)
        self.assertEqual(second.returncode, 0, second.stderr)
        raw2 = banco_path.read_bytes()
        self.assertEqual(raw1, raw2)

    def test_check_detecta_desincronizacion_sin_reescribir(self) -> None:
        self.assertEqual(run_cli(self.data_dir).returncode, 0)
        banco_path = self.data_dir / "banco.json"
        data = json.loads(banco_path.read_text(encoding="utf-8"))
        data[5]["enunciado"] = "Enunciado cambiado a mano"
        changed_text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        banco_path.write_text(changed_text, encoding="utf-8")
        result = run_cli(self.data_dir, "--check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no coincide", result.stderr)
        self.assertEqual(banco_path.read_text(encoding="utf-8"), changed_text)

    def test_check_falla_si_no_existe_banco(self) -> None:
        result = run_cli(self.data_dir, "--check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no existe", result.stderr)
        self.assertFalse((self.data_dir / "banco.json").exists())

    def test_falta_parcial(self) -> None:
        (self.data_dir / "03.json").unlink()
        result = run_cli(self.data_dir)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("03.json", result.stderr)
        self.assertFalse((self.data_dir / "banco.json").exists())

    def test_json_invalido_y_bom(self) -> None:
        path = self.data_dir / "02.json"
        original = path.read_text(encoding="utf-8")
        path.write_text("{ esto no es json", encoding="utf-8")
        result = run_cli(self.data_dir)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("JSON inválido", result.stderr)

        path.write_bytes(codecs.BOM_UTF8 + original.encode("utf-8"))
        result = run_cli(self.data_dir)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("BOM", result.stderr)

    def test_parcial_con_longitud_incorrecta(self) -> None:
        path = self.data_dir / "04.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        path.write_text(json.dumps(data[:-1], ensure_ascii=False), encoding="utf-8")
        result = run_cli(self.data_dir)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("exactamente 21", result.stderr)

    def test_ids_duplicados_o_desordenados(self) -> None:
        path = self.data_dir / "02.json"
        original = json.loads(path.read_text(encoding="utf-8"))
        for bad in (
            lambda items: items[0].__setitem__("id", 21),
            lambda items: items.__setitem__(0, make_question(23)),
            lambda items: items.reverse(),
        ):
            data = copy.deepcopy(original)
            bad(data)
            path.write_text(
                json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            with self.subTest(transform=bad):
                with self.assertRaises(banco.BancoError) as ctx:
                    banco.load_and_validate_partials(self.data_dir)
                self.assertIn("id", str(ctx.exception))
        path.write_text(
            json.dumps(original, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    def test_cli_rechaza_pregunta_con_url_http(self) -> None:
        path = self.data_dir / "01.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data[0]["url"] = "http://www.sanidad.gob.es/no-https"
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        result = run_cli(self.data_dir)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("https://", result.stderr)
        self.assertFalse((self.data_dir / "banco.json").exists())

    def test_esquema_exacto_y_validaciones_unitarias(self) -> None:
        question = make_question(1)

        with_extra = copy.deepcopy(question)
        with_extra["extra"] = "no permitido"
        errors = banco.validate_question(with_extra, 1, "test")
        self.assertTrue(any("extra" in error for error in errors))

        missing = copy.deepcopy(question)
        del missing["explicacion"]
        errors = banco.validate_question(missing, 1, "test")
        self.assertTrue(any("faltan claves" in error for error in errors))

        for bad_id in (True, "1", 0, 22, 210):
            modified = copy.deepcopy(question)
            modified["id"] = bad_id
            errors = banco.validate_question(modified, 1, "test")
            self.assertTrue(errors, f"id inválido aceptado: {bad_id!r}")

        for field in ("area", "tema", "enunciado", "explicacion", "fuente"):
            for bad_value in ("", "   ", 123):
                modified = copy.deepcopy(question)
                modified[field] = bad_value
                errors = banco.validate_question(modified, 1, "test")
                self.assertTrue(errors, f"{field} inválido aceptado: {bad_value!r}")

        bad_options_cases = [
            ["A", "B", "C"],
            ["A", "B", "C", "D", "E"],
            ["A", "A", "C", "D"],
            ["A", "", "C", "D"],
            ["A", "B", "C", 4],
            "no-es-lista",
        ]
        for bad_options in bad_options_cases:
            modified = copy.deepcopy(question)
            modified["opciones"] = bad_options
            errors = banco.validate_question(modified, 1, "test")
            self.assertTrue(errors, f"opciones inválidas aceptadas: {bad_options!r}")

        for bad_correcta in (-1, 4, True, "1", None):
            modified = copy.deepcopy(question)
            modified["correcta"] = bad_correcta
            errors = banco.validate_question(modified, 1, "test")
            self.assertTrue(errors, f"correcta inválida aceptada: {bad_correcta!r}")

    def test_fuente_generica_rechazada_y_concreta_aceptada(self) -> None:
        generic = [
            "Ministerio de Sanidad",
            "Ministerio de Sanidad (MSCBS)",
            "BOE",
            "Boletín Oficial del Estado",
            "AEMPS",
            "CIMA",
            "Instituto Nacional de Estadística",
            "ISCIII",
            "Guiasalud",
            "sanidad.gob.es",
            "https://www.sanidad.gob.es/",
            "Sergas",
        ]
        concrete = [
            "Ley 14/1986, de 25 de abril, General de Sanidad",
            "Real Decreto 1345/2007, de 11 de octubre",
            "Ministerio de Sanidad. Estrategia de Seguridad del Paciente 2021-2025",
            "Informe Anual del Sistema Nacional de Salud 2022",
        ]
        for source in generic:
            self.assertTrue(banco.is_generic_source(source), source)
        for source in concrete:
            self.assertFalse(banco.is_generic_source(source), source)

        question = make_question(1)
        question["fuente"] = "Ministerio de Sanidad"
        errors = banco.validate_question(question, 1, "test")
        self.assertTrue(any("título concreto" in error for error in errors))

        question["fuente"] = concrete[0]
        self.assertEqual(banco.validate_question(question, 1, "test"), [])

    def test_urls_oficiales_aceptadas_y_rechazadas(self) -> None:
        self.assertEqual(len(OFFICIAL_URLS), 18)
        for url in OFFICIAL_URLS:
            self.assertEqual(banco.validate_url(url), [], url)

        rejected = [
            "http://www.sanidad.gob.es/ejemplo",
            "ftp://www.boe.es/ejemplo",
            "/data/banco.json",
            "data/banco.json",
            "www.sanidad.gob.es/ejemplo",
            "",
            "   ",
            "https://www.elmundo.es/salud/articulo.html",
            "https://example.com/ejemplo",
            "https://notgob.es/ejemplo",
            "https://gob.es.evil.com/ejemplo",
            "https://www.boe.es.evil.com/ejemplo",
            "https://boe.es@evil.com/ejemplo",
            "https://usuario:clave@boe.es/ejemplo",
            "https://127.0.0.1/ejemplo",
            "https://www.sanidad.gob.es/ejemplo con espacio",
            "https://www.sanidad.gob.es\\@evil.com/ejemplo",
        ]
        for url in rejected:
            self.assertTrue(banco.validate_url(url), f"URL no oficial aceptada: {url!r}")

    def test_extraccion_titulo_y_get_real_simulado(self) -> None:
        self.assertEqual(
            banco.extract_html_title(
                "<html><head><title>\n  Guía &amp; Salud  </title></head></html>"
            ),
            "Guía & Salud",
        )
        self.assertIsNone(banco.extract_html_title("<html><body>sin title</body></html>"))

        captured = {}

        def fake_urlopen(request, timeout=0):
            captured["method"] = request.get_method()
            captured["url"] = request.full_url
            captured["timeout"] = timeout
            return FakeResponse(
                b"<html><head><title>T\xc3\xadtulo oficial</title></head></html>",
                "text/html; charset=utf-8",
                url=request.full_url,
            )

        with mock.patch.object(banco, "urlopen", side_effect=fake_urlopen):
            info = banco.fetch_url_info("https://www.sanidad.gob.es/ejemplo", timeout=7)
        self.assertEqual(captured["method"], "GET")
        self.assertEqual(captured["url"], "https://www.sanidad.gob.es/ejemplo")
        self.assertEqual(captured["timeout"], 7)
        self.assertEqual(info["status"], 200)
        self.assertEqual(info["kind"], "html")
        self.assertEqual(info["title"], "Título oficial")

        with mock.patch.object(
            banco,
            "urlopen",
            return_value=FakeResponse(b"%PDF-1.7\n...", "application/pdf"),
        ):
            pdf_info = banco.fetch_url_info("https://www.boe.es/ejemplo")
        self.assertEqual(pdf_info["kind"], "pdf")
        self.assertIsNone(pdf_info["title"])

        with mock.patch.object(
            banco,
            "urlopen",
            return_value=FakeResponse(b"%PDF-1.4\n...", "application/octet-stream"),
        ):
            magic_pdf_info = banco.fetch_url_info("https://www.boe.es/ejemplo")
        self.assertEqual(magic_pdf_info["kind"], "pdf")

    def test_check_urls_en_paralelo_y_tolerante_a_fallos(self) -> None:
        calls = []
        lock = threading.Lock()

        def fetcher(url: str, timeout: float) -> dict:
            with lock:
                calls.append((url, timeout))
            if url.endswith("/html"):
                return {
                    "status": 200,
                    "kind": "html",
                    "title": "Título OK",
                    "content_type": "text/html",
                }
            if url.endswith("/pdf"):
                return {
                    "status": 200,
                    "kind": "pdf",
                    "title": None,
                    "content_type": "application/pdf",
                }
            if url.endswith("/404"):
                raise HTTPError(url, 404, "Not Found", {}, None)
            if url.endswith("/timeout"):
                raise TimeoutError("agotado")
            raise URLError("sin conexión")

        urls = [
            "https://www.boe.es/html",
            "https://www.boe.es/pdf",
            "https://www.boe.es/404",
            "https://www.boe.es/timeout",
            "https://www.boe.es/red",
            "https://www.boe.es/html",  # duplicada: debe comprobarse una vez
        ]
        results = banco.check_urls(urls, timeout=2.5, workers=4, fetcher=fetcher)
        self.assertEqual(len(results), 5)
        self.assertEqual([r["url"] for r in results], list(dict.fromkeys(urls)))
        self.assertEqual([r["ok"] for r in results], [True, True, False, False, False])
        self.assertEqual(results[0]["title"], "Título OK")
        self.assertEqual(results[1]["kind"], "pdf")
        self.assertIn("404", results[2]["error"])
        self.assertIn("timeout", results[3]["error"].lower())
        self.assertIn("URLError", results[4]["error"])
        self.assertEqual(len(calls), 5)
        self.assertTrue(all(timeout == 2.5 for _, timeout in calls))

        report = banco.format_url_report(
            results, {"https://www.boe.es/html": [1, 22]}
        )
        self.assertIn("[OK]", report)
        self.assertIn("Título: Título OK", report)
        self.assertIn("PDF", report)
        self.assertIn("[FALLO]", report)
        self.assertIn("Resumen URLs: 5 comprobadas | 2 OK | 3 fallos", report)

    def test_cli_urls_integracion_tolerante(self) -> None:
        self.assertEqual(run_cli(self.data_dir).returncode, 0)

        def fake_fetch(url: str, timeout: float) -> dict:
            if "sanidad.gob.es" in url:
                raise URLError("fallo de red simulado")
            if "cima.aemps.es" in url:
                return {
                    "status": 200,
                    "kind": "pdf",
                    "title": None,
                    "content_type": "application/pdf",
                }
            return {
                "status": 200,
                "kind": "html",
                "title": f"Título oficial de {url.split('/')[2]}",
                "content_type": "text/html",
            }

        stdout = io.StringIO()
        stderr = io.StringIO()
        expected_unique = len({q["url"] for q in self.questions})
        with mock.patch.object(banco, "fetch_url_info", side_effect=fake_fetch):
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                code = banco.main(
                    [
                        "--data-dir",
                        str(self.data_dir),
                        "--check",
                        "--urls",
                        "--workers",
                        "4",
                        "--timeout",
                        "1.5",
                    ]
                )
        output = stdout.getvalue()
        self.assertEqual(code, 1)
        self.assertIn("coincide", output)
        self.assertIn("[OK]", output)
        self.assertIn("[FALLO]", output)
        self.assertIn("Título: Título oficial", output)
        self.assertIn("PDF", output)
        self.assertIn(
            f"Resumen URLs: {expected_unique} comprobadas | "
            f"{expected_unique - 1} OK | 1 fallos",
            output,
        )

    def test_cli_urls_todo_ok_devuelve_cero(self) -> None:
        self.assertEqual(run_cli(self.data_dir).returncode, 0)

        def fake_fetch(url: str, timeout: float) -> dict:
            return {
                "status": 200,
                "kind": "html",
                "title": "Documento oficial",
                "content_type": "text/html",
            }

        stdout = io.StringIO()
        with mock.patch.object(banco, "fetch_url_info", side_effect=fake_fetch):
            with contextlib.redirect_stdout(stdout):
                code = banco.main(
                    ["--data-dir", str(self.data_dir), "--check", "--urls"]
                )
        self.assertEqual(code, 0)
        self.assertNotIn("[FALLO]", stdout.getvalue())
        self.assertIn("0 fallos", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
