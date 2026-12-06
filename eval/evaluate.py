"""Evalúa una trayectoria y agrega/reemplaza su fila en results/results.csv.

Uso: python -m eval.evaluate results/runs/A1_P1_catalogo_r1 [--no-sonar]
"""
import argparse
import csv
import fcntl
import json
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from radon.complexity import cc_visit

ROOT = Path(__file__).resolve().parent.parent
RESULTS_CSV = ROOT / "results" / "results.csv"
NA = "NA"
COLUMNS = [
    "run_id", "arch", "project", "rep", "status",
    "m1_pass_pct", "hidden_passed", "hidden_total",
    "m2_cc_mean", "m2_n_funcs", "m2_cc_delta_total",
    "m3_dup_pct_delta", "m3_dup_lines_delta", "m4_debt_min_delta",
    "m3_dup_pct_final", "m4_debt_min_final",
    "lines_added", "lines_removed",
    "duration_s", "llm_calls", "input_tokens", "output_tokens",
]


# --- M1: pruebas ocultas -------------------------------------------------------

def run_hidden_tests(code_dir: Path, project: str) -> tuple[int, int]:
    """Corre hidden_tests/ del proyecto sobre una copia de code_dir. Devuelve (aprobadas, total)."""
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "w"
        shutil.copytree(code_dir, work, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
        shutil.copytree(ROOT / "projects" / project / "hidden_tests", work / "hidden_tests",
                        dirs_exist_ok=True)
        report = work / "report.xml"
        cmd = [sys.executable, "-m", "pytest", "hidden_tests/", "-q", "-p", "no:cacheprovider",
               f"--junitxml={report}"]
        try:
            proc = subprocess.run(cmd, cwd=work, capture_output=True, text=True, timeout=120)
            print(proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else "(pytest sin salida)")
        except subprocess.TimeoutExpired:
            return 0, 0
        if not report.exists():
            return 0, 0
        root = ET.parse(report).getroot()
        suite = root if root.tag == "testsuite" else root[0]
        total = int(suite.get("tests", 0))
        bad = sum(int(suite.get(k, 0)) for k in ("failures", "errors", "skipped"))
        return total - bad, total


_reference_totals: dict[str, int] = {}


def reference_total(project: str) -> int:
    """Nº de pruebas ocultas según la solución de referencia (cacheado por proyecto)."""
    if project not in _reference_totals:
        with tempfile.TemporaryDirectory() as tmp:
            ref = Path(tmp) / "ref"
            shutil.copytree(ROOT / "projects" / project, ref,
                            ignore=shutil.ignore_patterns("hidden_tests", "__pycache__"))
            shutil.copy(ref / "_reference" / "main.py", ref / "app" / "main.py")
            _reference_totals[project] = run_hidden_tests(ref, project)[1]
    return _reference_totals[project]


def metric_m1(final_dir: Path, project: str) -> tuple[float, int, int]:
    passed, total = run_hidden_tests(final_dir, project)
    expected = reference_total(project)
    if total < expected:  # error de recolección (import/sintaxis): cuenta como 0 %, no se excluye
        passed, total = 0 if total == 0 else passed, expected
    pct = round(100 * passed / total, 2) if total else 0.0
    return pct, passed, total


# --- M2: complejidad ciclomática de funciones tocadas -------------------------

HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")


def changed_lines(patch: str) -> dict[str, set[int]]:
    """Líneas añadidas/modificadas (numeración del archivo final) por archivo .py, sin tests/."""
    result: dict[str, set[int]] = {}
    current, line_no = None, 0
    for line in patch.splitlines():
        if line.startswith("+++ "):
            path = line[4:].strip()
            path = path[2:] if path.startswith("b/") else path
            is_src = path.endswith(".py") and path != "/dev/null" and not path.startswith("tests/")
            current = path if is_src else None
            if current:
                result.setdefault(current, set())
        elif line.startswith("--- "):
            continue
        elif (m := HUNK_RE.match(line)):
            line_no = int(m.group(1))
        elif current is None:
            continue
        elif line.startswith("+"):
            result[current].add(line_no)
            line_no += 1
        elif line.startswith(" "):
            line_no += 1
        # las líneas '-' no avanzan la numeración del archivo final
    return {f: lines for f, lines in result.items() if lines}


def metric_m2(final_dir: Path, patch: str) -> tuple[float | str, int]:
    complexities = []
    for path, lines in changed_lines(patch).items():
        source_file = final_dir / path
        if not source_file.exists():
            continue
        try:
            blocks = cc_visit(source_file.read_text(encoding="utf-8"))
        except SyntaxError:
            continue
        for block in blocks:
            # cc_visit ya lista los métodos como funciones sueltas; las clases se omiten
            # para no contar dos veces.
            if hasattr(block, "methods"):
                continue
            if any(block.lineno <= ln <= block.endline for ln in lines):
                complexities.append(block.complexity)
    if not complexities:
        return NA, 0
    return round(sum(complexities) / len(complexities), 3), len(complexities)


def _total_cc(path: Path) -> int | None:
    """Suma de la complejidad ciclomática de todas las funciones/métodos de un archivo."""
    if not path.exists():
        return 0
    try:
        blocks = cc_visit(path.read_text(encoding="utf-8"))
    except SyntaxError:
        return None
    return sum(b.complexity for b in blocks if not hasattr(b, "methods"))


def metric_m2_delta(final_dir: Path, project: str, patch: str) -> int | str:
    """Variación frente a la base: CC total (final − base) de los archivos fuente modificados."""
    files = changed_lines(patch)
    if not files:
        return 0
    delta = 0
    for path in files:
        final_cc = _total_cc(final_dir / path)
        base_cc = _total_cc(ROOT / "projects" / project / path)
        if final_cc is None or base_cc is None:
            return NA
        delta += final_cc - base_cc
    return delta


# --- Diff stats ----------------------------------------------------------------

def diff_stats(patch: str) -> tuple[int, int]:
    added = sum(1 for l in patch.splitlines() if l.startswith("+") and not l.startswith("+++"))
    removed = sum(1 for l in patch.splitlines() if l.startswith("-") and not l.startswith("---"))
    return added, removed


# --- CSV -----------------------------------------------------------------------

def upsert_row(row: dict) -> None:
    """Agrega la fila o reemplaza la existente con el mismo run_id (seguro entre procesos)."""
    RESULTS_CSV.parent.mkdir(parents=True, exist_ok=True)
    with (RESULTS_CSV.parent / ".results.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        _upsert_unlocked(row)


def _upsert_unlocked(row: dict) -> None:
    rows = []
    if RESULTS_CSV.exists():
        with RESULTS_CSV.open(newline="", encoding="utf-8") as f:
            rows = [r for r in csv.DictReader(f) if r["run_id"] != row["run_id"]]
    rows.append({k: row.get(k, NA) for k in COLUMNS})
    rows.sort(key=lambda r: r["run_id"])
    RESULTS_CSV.parent.mkdir(parents=True, exist_ok=True)
    with RESULTS_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def evaluate(run_dir: Path, use_sonar: bool = True) -> dict:
    run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    project = run["project"]
    patch = (run_dir / "patch.diff").read_text(encoding="utf-8")
    final_dir = run_dir / "final"

    print(f"--- evaluando {run['run_id']} ---")
    m1, passed, total = metric_m1(final_dir, project)
    m2, n_funcs = metric_m2(final_dir, patch)
    m2_delta = metric_m2_delta(final_dir, project, patch)
    added, removed = diff_stats(patch)

    sonar = {"m3_dup_pct_delta": NA, "m3_dup_lines_delta": NA, "m4_debt_min_delta": NA,
             "m3_dup_pct_final": NA, "m4_debt_min_final": NA}
    if use_sonar:
        from eval import sonar as sonar_mod
        sonar = sonar_mod.deltas(run["run_id"], project, final_dir)

    row = {
        "run_id": run["run_id"], "arch": run["arch"], "project": project, "rep": run["rep"],
        "status": run["status"],
        "m1_pass_pct": m1, "hidden_passed": passed, "hidden_total": total,
        "m2_cc_mean": m2, "m2_n_funcs": n_funcs, "m2_cc_delta_total": m2_delta,
        **sonar,
        "lines_added": added, "lines_removed": removed,
        "duration_s": run["duration_s"], "llm_calls": run["llm_calls"],
        "input_tokens": run["input_tokens"], "output_tokens": run["output_tokens"],
    }
    upsert_row(row)
    print(f"    M1={m1}% ({passed}/{total}) | M2={m2} (n={n_funcs}, Δtotal={m2_delta}) | "
          f"M3={row['m3_dup_pct_delta']} | M4={row['m4_debt_min_delta']} | +{added}/-{removed}")
    return row


def main() -> int:
    parser = argparse.ArgumentParser(description="Evalúa una trayectoria.")
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--no-sonar", action="store_true")
    args = parser.parse_args()
    if not (args.run_dir / "run.json").exists():
        parser.error(f"{args.run_dir} no contiene run.json")
    evaluate(args.run_dir, use_sonar=not args.no_sonar)
    return 0


if __name__ == "__main__":
    sys.exit(main())
