"""Helper de SonarQube (M3/M4). Tolerante a fallos: ante cualquier error devuelve NA."""
import fcntl
import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

import requests
import yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
BASE_CACHE = ROOT / "results" / "sonar_base.json"
METRICS = "duplicated_lines_density,duplicated_lines,sqale_index,ncloc"
NA = "NA"
SCANNER_IMAGE = "sonarsource/sonar-scanner-cli"


def _config() -> tuple[str, str]:
    load_dotenv(ROOT / ".env")
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))["sonar"]
    return cfg["host"].rstrip("/"), os.environ.get(cfg["token_env"], "")


def _task_id(src: Path) -> str | None:
    """Lee el ceTaskId que deja el scanner en .scannerwork/report-task.txt."""
    report = src / ".scannerwork" / "report-task.txt"
    if not report.exists():
        return None
    for line in report.read_text().splitlines():
        if line.startswith("ceTaskId="):
            return line.split("=", 1)[1].strip()
    return None


def _wait_for_task(host: str, token: str, task_id: str | None, timeout_s: int = 180) -> None:
    """Espera a que SonarQube termine de procesar la tarea de análisis."""
    if task_id is None:  # sin id: espera fija prudente
        time.sleep(20)
        return
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        r = requests.get(f"{host}/api/ce/task", params={"id": task_id}, auth=(token, ""), timeout=30)
        r.raise_for_status()
        status = r.json()["task"]["status"]
        if status == "SUCCESS":
            return
        if status in ("FAILED", "CANCELED"):
            raise RuntimeError(f"tarea {task_id}: {status}")
        time.sleep(3)
    raise TimeoutError(f"SonarQube no terminó la tarea {task_id}")


def analyze(key: str, code_dir: Path) -> dict:
    """Escanea code_dir/app con el scanner en Docker y devuelve las medidas."""
    host, token = _config()
    if not token:
        raise RuntimeError("falta SONAR_TOKEN en .env")
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "src"
        shutil.copytree(code_dir / "app", src / "app",
                        ignore=shutil.ignore_patterns("__pycache__"))
        cmd = ["docker", "run", "--rm", "--network", "host", "-v", f"{src}:/usr/src", SCANNER_IMAGE,
               f"-Dsonar.projectKey={key}", "-Dsonar.sources=app", f"-Dsonar.host.url={host}",
               f"-Dsonar.token={token}", "-Dsonar.scm.disabled=true"]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        if proc.returncode != 0:
            raise RuntimeError(f"scanner falló: {(proc.stdout + proc.stderr)[-500:]}")
        task_id = _task_id(src)
    _wait_for_task(host, token, task_id)
    r = requests.get(f"{host}/api/measures/component",
                     params={"component": key, "metricKeys": METRICS}, auth=(token, ""), timeout=30)
    r.raise_for_status()
    return {m["metric"]: float(m["value"]) for m in r.json()["component"]["measures"]}


def base_measures(project: str) -> dict:
    """Medidas de la versión base del proyecto (cacheadas en results/sonar_base.json)."""
    BASE_CACHE.parent.mkdir(parents=True, exist_ok=True)
    with (BASE_CACHE.parent / ".sonar_base.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)  # un solo proceso analiza cada base
        cache = json.loads(BASE_CACHE.read_text()) if BASE_CACHE.exists() else {}
        if project not in cache:
            cache[project] = analyze(f"base_{project}", ROOT / "projects" / project)
            BASE_CACHE.write_text(json.dumps(cache, indent=2))
        return cache[project]


def deltas(run_id: str, project: str, final_dir: Path) -> dict:
    """M3/M4 como delta final − base. Cualquier error → NA y un aviso, nunca crashea."""
    try:
        base = base_measures(project)
        final = analyze(run_id, final_dir)
        return {
            "m3_dup_pct_delta": round(final.get("duplicated_lines_density", 0)
                                      - base.get("duplicated_lines_density", 0), 2),
            "m3_dup_lines_delta": int(final.get("duplicated_lines", 0) - base.get("duplicated_lines", 0)),
            "m4_debt_min_delta": round(final.get("sqale_index", 0) - base.get("sqale_index", 0), 1),
            "m3_dup_pct_final": round(final.get("duplicated_lines_density", 0), 2),
            "m4_debt_min_final": round(final.get("sqale_index", 0), 1),
        }
    except Exception as exc:
        print(f"    [sonar] AVISO: {type(exc).__name__}: {str(exc)[:200]} → M3/M4 = NA")
        return {"m3_dup_pct_delta": NA, "m3_dup_lines_delta": NA, "m4_debt_min_delta": NA,
                "m3_dup_pct_final": NA, "m4_debt_min_final": NA}
