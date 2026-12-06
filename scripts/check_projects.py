"""Valida los proyectos P1–P6 (contrato de docs/01_CONTRATOS.md §2).

Para cada proyecto, trabajando siempre en copias temporales:
  1. `pytest tests/` en la base → debe pasar.
  2. `pytest hidden_tests/` en la base → debe tener al menos 1 fallo.
  3. Con `_reference/main.py` en lugar de `app/main.py`, `tests/` + `hidden_tests/` → deben pasar todas.

Uso: python scripts/check_projects.py [P1_catalogo ...]
"""
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECTS_DIR = ROOT / "projects"
REQUIRED = ["app/__init__.py", "app/main.py", "tests", "hidden_tests",
            "_reference/main.py", "conftest.py", "TASK.md", "requirements.txt"]


def run_pytest(workdir: Path, targets: list[str]) -> tuple[int, int]:
    """Corre pytest en workdir y devuelve (aprobadas, total)."""
    report = workdir / "report.xml"
    cmd = [sys.executable, "-m", "pytest", *targets, "-q", "-p", "no:cacheprovider",
           f"--junitxml={report}"]
    subprocess.run(cmd, cwd=workdir, capture_output=True, text=True, timeout=120)
    if not report.exists():
        return 0, 0
    suites = ET.parse(report).getroot()
    suite = suites if suites.tag == "testsuite" else suites[0]
    total = int(suite.get("tests", 0))
    bad = sum(int(suite.get(k, 0)) for k in ("failures", "errors", "skipped"))
    return total - bad, total


def copy_project(src: Path, dst: Path, use_reference: bool) -> None:
    """Copia el proyecto a dst; opcionalmente con la solución de referencia."""
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    if use_reference:
        shutil.copy(dst / "_reference" / "main.py", dst / "app" / "main.py")


def check_project(project: Path) -> dict:
    """Ejecuta los tres chequeos sobre un proyecto."""
    missing = [r for r in REQUIRED if not (project / r).exists()]
    if missing:
        return {"ok": False, "detail": f"faltan: {', '.join(missing)}"}

    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "base"
        ref = Path(tmp) / "ref"
        copy_project(project, base, use_reference=False)
        copy_project(project, ref, use_reference=True)

        vis_ok, vis_total = run_pytest(base, ["tests"])
        hid_ok, hid_total = run_pytest(base, ["hidden_tests"])
        ref_ok, ref_total = run_pytest(ref, ["tests", "hidden_tests"])

    checks = {
        "visibles_base": vis_total > 0 and vis_ok == vis_total,
        "ocultas_base_fallan": hid_total > 0 and hid_ok < hid_total,
        "referencia_pasa": ref_total > 0 and ref_ok == ref_total,
    }
    lines = len((project / "app" / "main.py").read_text().splitlines())
    return {
        "ok": all(checks.values()),
        "checks": checks,
        "detail": (f"visibles base {vis_ok}/{vis_total} | ocultas base {hid_ok}/{hid_total} | "
                   f"referencia {ref_ok}/{ref_total} | main.py {lines} líneas"),
    }


def main() -> int:
    names = sys.argv[1:] or sorted(p.name for p in PROJECTS_DIR.glob("P*") if p.is_dir())
    results = {name: check_project(PROJECTS_DIR / name) for name in names}

    print(f"\n{'Proyecto':<16} {'Estado':<7} Detalle")
    print("-" * 90)
    for name, res in results.items():
        mark = "✅" if res["ok"] else "❌"
        print(f"{name:<16} {mark:<6} {res['detail']}")
        for check, passed in res.get("checks", {}).items():
            if not passed:
                print(f"{'':<24}↳ falla: {check}")
    n_ok = sum(r["ok"] for r in results.values())
    print("-" * 90)
    print(f"Resultado: {n_ok}/{len(results)} ✅\n")
    return 0 if n_ok == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
