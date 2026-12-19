#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pandas", "pyarrow", "pymupdf", "numpy", "scipy"]
# ///
"""Historical MIR exam coverage and subject distribution (2000-2026).

Reproducible pipeline:
  1. Scrapes only METADATA (exam year, subject tag, annulled flag) from the
     public year-filtered pages of https://oposicionesgratis.com/mir/preguntas.
     Raw HTML is cached OUTSIDE the repository (default /tmp/mir_historico).
  2. Independently checks counts against:
       - HEAD-QA v2 (HuggingFace alesi12/head_qa_v2, medicine rows, exam years
         2014-2023; 10 exams).
       - Official Ministerio de Sanidad FSE portal booklets + answer sheets
         (convocatorias 2021-2025 = exam years 2022-2026; 5 exams).
  3. Computes totals, recent windows (last 5 exams 2022-2026 and last 3
     2024-2026), share changes and OLS linear trends on annual share.

The script never writes question stems, options or answers to the output. It
does not publish exam statements; only aggregate counts are printed.

Usage:
  python scripts/historico.py [--cache /tmp/mir_historico] [--skip-fse] [--skip-headqa]

The cache holds raw pages/PDFs temporarily; delete it if desired.
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import re
import sys
import time
import urllib.request
import uuid
from pathlib import Path

SITE = "https://oposicionesgratis.com"
FSE = "https://fse.sanidad.gob.es"
HEADQA_URL = "https://huggingface.co/datasets/alesi12/head_qa_v2/resolve/main/es/train-00000-of-00001.parquet"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
YEAR_MIN, YEAR_MAX = 2000, 2026

# Card header in the aggregator's HTML. Older exams use "sin numerar" or
# "N.ª del examen"; newer ones use "nº N". Matches metadata only.
CARD_RE = re.compile(
    r'MIR <!-- -->(\d{4})<!-- --> <!-- -->· '
    r'((?:nº )?(?:\d+)(?:\.ª del examen)?|sin numerar)'
    r'</span><span class="text-toto/55">([^<]+)</span>(.{0,200}?)</div>',
    re.S,
)
NEXT_RE = re.compile(r'href="/mir/preguntas\?anio=(\d{4})&amp;p=(\d+)"')


def get_bytes(url: str, *, data: bytes | None = None, headers: dict | None = None,
              timeout: int = 60) -> bytes:
    req = urllib.request.Request(url, data=data, headers={"User-Agent": UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def get_cached(url: str, path: Path, *, data: bytes | None = None,
               headers: dict | None = None, pause: float = 0.0) -> bytes:
    if path.exists() and path.stat().st_size > 0:
        return path.read_bytes()
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = get_bytes(url, data=data, headers=headers)
    path.write_bytes(raw)
    if pause:
        time.sleep(pause)
    return raw


def fetch_site_metadata(cache: Path, year_min: int, year_max: int) -> list[dict]:
    """Return [{'year','subject','annulled'}] using only card metadata."""
    rows: list[dict] = []
    pages_dir = cache / "site_pages"
    pages_dir.mkdir(parents=True, exist_ok=True)

    for year in range(year_min, year_max + 1):
        p = 1
        seen = 0
        while True:
            fn = pages_dir / f"{year}_{p}.html"
            url = f"{SITE}/mir/preguntas?anio={year}" + (f"&p={p}" if p > 1 else "")
            raw = get_cached(url, fn, pause=0.1).decode("utf-8", "ignore")
            for m in CARD_RE.finditer(raw):
                if int(m.group(1)) != year:
                    continue
                subject = html.unescape(m.group(3)).strip()
                rest = m.group(4)
                rows.append({"year": year, "subject": subject,
                             "annulled": "anulada" in rest})
                seen += 1
            links = [int(p) for y, p in NEXT_RE.findall(raw) if int(y) == year]
            later = sorted(x for x in links if x > p)
            if not later:
                break
            p = later[0]
            if p > 20:
                raise RuntimeError(f"too many pages for {year}")
        if seen == 0:
            raise RuntimeError(f"no cards parsed for {year}")
    return rows


def validate_headqa(cache: Path, site_by_year: dict[int, dict]) -> list[tuple]:
    """Compare HEAD-QA medicine counts with site non-annulled counts."""
    try:
        import pandas as pd
    except ImportError:
        print("\n[HEAD-QA] omitido: falta pandas", file=sys.stderr)
        return []
    fn = cache / "headqa_es.parquet"
    get_cached(HEADQA_URL, fn)
    hq = pd.read_parquet(fn)
    med = hq[hq.category == "medicine"]
    out = []
    for conv in range(2013, 2023):
        exam_year = conv + 1
        hq_n = int((med.year == conv).sum())
        site = site_by_year.get(exam_year)
        if site is None:
            continue
        site_active = site["total"] - site["annulled"]
        out.append((exam_year, hq_n, site_active, hq_n == site_active))
    return out


def _fse_token(cache: Path) -> str:
    tokfile = cache / "fse_token.json"
    if tokfile.exists() and tokfile.stat().st_size > 0:
        try:
            return json.loads(tokfile.read_text())["token"]
        except Exception:
            pass
    x = str(uuid.uuid4())
    body = json.dumps({"client_id": "herapublico", "code": None, "state": x,
                       "grant_type": "client_no_identification"}).encode()
    raw = get_bytes(
        f"{FSE}/hera/oauth/api/v1/oidc/token",
        data=body,
        headers={"Content-Type": "application/json", "X-XSRF-TOKEN": x},
    )
    tokfile.parent.mkdir(parents=True, exist_ok=True)
    tokfile.write_bytes(raw)
    return json.loads(raw)["token"]


def _fse_call(token: str, path: str, out: Path, pause: float = 0.0) -> bytes:
    if out.exists() and out.stat().st_size > 0:
        return out.read_bytes()
    out.parent.mkdir(parents=True, exist_ok=True)
    x = str(uuid.uuid4())
    raw = get_bytes(
        f"{FSE}{path}",
        headers={
            "Authorization": f"Bearer {token}",
            "X-XSRF-TOKEN": x,
            "Content-Type": "application/json",
            "Process-Type": "MENU",
            "Process-Check": "",
            "Proceso-Id": "",
        },
        timeout=120,
    )
    out.write_bytes(raw)
    if pause:
        time.sleep(pause)
    return raw


def _parse_fse_pdf(pdf_path: Path) -> int:
    """Count questions in an official booklet. Text is parsed in memory only."""
    import pymupdf as fitz

    doc = fitz.open(pdf_path)
    lines_out = []
    for page in doc:
        mid = page.rect.width / 2
        lines = []
        for b in page.get_text("dict")["blocks"]:
            for line in b.get("lines", []):
                text = "".join(s["text"] for s in line["spans"]).strip()
                if not text:
                    continue
                x0, y0 = line["bbox"][0], line["bbox"][1]
                lines.append((0 if x0 < mid - 5 else 1, round(y0, 1), x0, text))
        lines.sort()
        merged = []
        for col, y, x, t in lines:
            if merged and merged[-1][0] == col and abs(merged[-1][1] - y) < 3:
                merged[-1][3] += " " + t
            else:
                merged.append([col, y, x, t])
        lines_out.extend(m[3] for m in merged)

    mark = re.compile(r"^\s*(\d{1,3})\.\s*(.*)$")
    qs, cur, expect_q, opt, started = [], None, 1, 0, False
    for line in lines_out:
        if "PROHIBIDA LA REPRODUCCI" in line:
            started = True
            continue
        if not started:
            continue
        m = mark.match(line)
        if m:
            n = int(m.group(1))
            if n == expect_q and (cur is None or opt == 4):
                qs.append(n)
                expect_q, opt = n + 1, 0
                continue
            if cur is not None and n == opt + 1 and opt < 4:
                opt = n
                continue
        if cur is not None:
            _ = line
    return len(qs)


def validate_fse(cache: Path) -> list[tuple]:
    """Download official FSE booklets/answer sheets 2022-2026 and compare."""
    try:
        import pymupdf  # noqa: F401
    except ImportError:
        print("\n[FSE] omitido: falta pymupdf", file=sys.stderr)
        return []
    fdir = cache / "fse"
    fdir.mkdir(parents=True, exist_ok=True)
    try:
        token = _fse_token(cache)
    except Exception as e:
        print(f"\n[FSE] no se pudo obtener token: {e}", file=sys.stderr)
        return []
    out = []
    for conv in range(2021, 2026):
        try:
            raw_resp = _fse_call(
                token,
                f"/hera/api/datos/convocatoria/getHojaRespuestas?titulacion=M&anyo={conv}&version=0",
                fdir / f"respuestas_{conv}.json",
            )
            key = {
                int(k[f"V_{c}"]): k[f"RC_{c}"].strip()
                for k in json.loads(raw_resp)
                for c in range(5)
            }
            raw_cuad = _fse_call(
                token,
                f"/hera/api/datos/convocatoria/getDatosCuadernosExamen?titulacion=M&anyo={conv}&version=0&opcionSelect=C",
                fdir / f"cuaderno_{conv}.json",
            )
            d = json.loads(raw_cuad)
            name = Path(d["name"]).name
            pdf_path = fdir / name
            if not pdf_path.exists():
                pdf_path.write_bytes(base64.b64decode(d["content"]))
            n_q = _parse_fse_pdf(pdf_path)
            annulled = sum(1 for i in range(1, n_q + 1) if not key.get(i, ""))
            out.append({"exam_year": conv + 1, "total": n_q, "annulled": annulled,
                        "active": n_q - annulled})
        except Exception as e:
            print(f"\n[FSE] fallo convocatoria {conv}: {e}", file=sys.stderr)
    return out


def print_validation(rows: list[dict], hq: list[tuple], fse: list[tuple]) -> None:
    by_year: dict[int, dict] = {}
    for row in rows:
        b = by_year.setdefault(row["year"], {"total": 0, "annulled": 0})
        b["total"] += 1
        b["annulled"] += int(row["annulled"])
    print("\n## Validación independiente de recuentos\n")
    print("| Examen | Web total | Web anuladas | Web activas | HEAD-QA | Coincide | FSE oficial | Coincide |")
    print("|---:|---:|---:|---:|---:|:---:|---:|:---:|")
    hq_map = {y: (n, ok) for y, n, _, ok in hq}
    fse_map = {r["exam_year"]: r for r in fse}
    verified_years = sorted(set(hq_map) | set(fse_map))
    for y in verified_years:
        r = by_year[y]
        web_act = r["total"] - r["annulled"]
        hq_s = str(hq_map[y][0]) if y in hq_map else "—"
        hq_ok = "sí" if y in hq_map and hq_map[y][1] else ("no" if y in hq_map else "—")
        fse_r = fse_map.get(y)
        fse_s = f"{fse_r['total']} (act. {fse_r['active']})" if fse_r else "—"
        fse_ok = "sí" if (fse_r and fse_r["total"] == r["total"]
                           and fse_r["annulled"] == r["annulled"]) else ("no" if fse_r else "—")
        print(f"| {y} | {r['total']} | {r['annulled']} | {web_act} | {hq_s} | {hq_ok} | {fse_s} | {fse_ok} |")
    n_ok_hq = sum(1 for _, _, _, ok in hq if ok)
    n_ok_fse = sum(1 for r in fse if r["exam_year"] in by_year
                   and r["total"] == by_year[r["exam_year"]]["total"]
                   and r["annulled"] == by_year[r["exam_year"]]["annulled"])
    print(f"\nHEAD-QA: {n_ok_hq}/{len(hq)} exámenes coinciden en número de preguntas activas. "
          f"FSE: {n_ok_fse}/{len(fse)} exámenes coinciden en total y anuladas.")


def analyse(rows: list[dict], year_min: int, year_max: int) -> None:
    import pandas as pd
    from scipy import stats

    df = pd.DataFrame(rows)
    years = list(range(year_min, year_max + 1))
    print("\n## Cobertura por examen\n")
    print("| Examen | Total | No anuladas | Anuladas marcadas |")
    print("|---:|---:|---:|---:|")
    for y in years:
        sub = df[df.year == y]
        an = int(sub.annulled.sum())
        print(f"| {y} | {len(sub)} | {len(sub) - an} | {an if y >= 2015 else 'n/e'} |")
    total = len(df)
    an_total = int(df.annulled.sum())
    print(f"| **Total** | **{total}** | **{total - an_total}** | **{an_total}** |")

    r5 = df[df.year >= 2022]
    r3 = df[df.year >= 2024]
    p5 = df[(df.year >= 2017) & (df.year <= 2021)]
    print(f"\nVentanas: 2022–2026 n={len(r5)}; 2024–2026 n={len(r3)}; comparador 2017–2021 n={len(p5)}.")

    shares = pd.crosstab(df.subject, df.year, normalize="columns") * 100
    totals = df.subject.value_counts()
    print("\n## Distribución por materia/tema\n")
    print("| Materia | Total | % total | 2022–26 | % rec.5 | 2024–26 | 2026 | Δ pp vs 2017–21 | Tend. pp/año (p) |")
    print("|:---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for s in totals.index:
        y = shares.loc[s].values
        lr = stats.linregress(years, y)
        n5 = int((r5.subject == s).sum())
        n3 = int((r3.subject == s).sum())
        n26 = int((df[(df.year == 2026)].subject == s).sum())
        pct = 100 * totals[s] / total
        pct5 = 100 * n5 / len(r5)
        pct_prev = 100 * (p5.subject == s).sum() / len(p5)
        pstr = "<0.001" if lr.pvalue < 0.001 else f"{lr.pvalue:.3f}"
        print(f"| {s} | {int(totals[s])} | {pct:.1f}% | {n5} | {pct5:.1f}% | "
              f"{n3} | {n26} | {pct5 - pct_prev:+.1f} | {lr.slope:+.2f} ({pstr}) |")

    print("\n## Tendencias destacadas\n")
    print("Tendencia = pendiente OLS de la cuota anual (% del examen) en % puntos/año; "
          "p de dos colas; n=27 exámenes; exploratorio.")
    print("\n### Mayores caídas y subidas (2022–2026 vs 2017–2021)\n")
    print("| Materia | 2017–21 % | 2022–26 % | Δ pp | Tend. pp/año | p |")
    print("|:---|---:|---:|---:|---:|---:|")
    recs = []
    for s in totals.index:
        n5 = int((r5.subject == s).sum())
        prev = 100 * (p5.subject == s).sum() / len(p5)
        pct5 = 100 * n5 / len(r5)
        lr = stats.linregress(years, shares.loc[s].values)
        recs.append((s, prev, pct5, pct5 - prev, lr.slope, lr.pvalue))
    recs.sort(key=lambda x: abs(x[3]), reverse=True)
    for s, prev, pct5, d, sl, pv in recs[:10]:
        pstr = "<0.001" if pv < 0.001 else f"{pv:.3f}"
        print(f"| {s} | {prev:.1f}% | {pct5:.1f}% | {d:+.1f} | {sl:+.2f} | {pstr} |")

    print("\n### Matriz reciente (top 15 por preguntas 2022–2026)\n")
    ct = pd.crosstab(r5.subject, r5.year)
    ct = ct.loc[ct.sum(axis=1).sort_values(ascending=False).index]
    print("| Materia | 2022 | 2023 | 2024 | 2025 | 2026 | Total |")
    print("|:---|---:|---:|---:|---:|---:|---:|")
    for s, row in ct.head(15).iterrows():
        vals = " | ".join(str(int(row.get(y, 0))) for y in range(2022, 2027))
        print(f"| {s} | {vals} | {int(row.sum())} |")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cache", default="/tmp/mir_historico",
                    help="carpeta temporal fuera del repo para HTML/PDF/parquet")
    ap.add_argument("--year-min", type=int, default=YEAR_MIN)
    ap.add_argument("--year-max", type=int, default=YEAR_MAX)
    ap.add_argument("--skip-headqa", action="store_true")
    ap.add_argument("--skip-fse", action="store_true")
    args = ap.parse_args()
    cache = Path(args.cache)

    rows = fetch_site_metadata(cache, args.year_min, args.year_max)
    by_year: dict[int, dict] = {}
    for r in rows:
        b = by_year.setdefault(r["year"], {"total": 0, "annulled": 0})
        b["total"] += 1
        b["annulled"] += int(r["annulled"])
    print(f"Catálogo: {len(rows)} registros en {args.year_max - args.year_min + 1} exámenes "
          f"({args.year_min}–{args.year_max}); "
          f"{len(rows) - sum(1 for r in rows if r['annulled'])} no anulados, "
          f"{sum(1 for r in rows if r['annulled'])} anulados marcados.")

    hq = [] if args.skip_headqa else validate_headqa(cache, by_year)
    fse = [] if args.skip_fse else validate_fse(cache)
    if hq or fse:
        print_validation(rows, hq, fse)
    analyse(rows, args.year_min, args.year_max)


if __name__ == "__main__":
    main()
