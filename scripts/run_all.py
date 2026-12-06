"""Orquesta todas las trayectorias (arch × project × rep) en orden aleatorio con semilla.

Uso: python scripts/run_all.py [--reps N] [--projects P1_catalogo ...] [--archs A1 ...]
                               [--no-sonar] [--skip-existing] [--workers N]

Con --workers > 1 las trayectorias corren en paralelo (procesos independientes); la salida de
cada una se guarda en results/logs/<run_id>.log.
"""
import argparse
import contextlib
import itertools
import random
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agents.run import load_config, run_trajectory  # noqa: E402
from eval.evaluate import evaluate  # noqa: E402

LOGS = ROOT / "results" / "logs"


def run_one(arch: str, project: str, rep: int, use_sonar: bool, quiet: bool) -> tuple[str, str]:
    """Ejecuta y evalúa una trayectoria. Devuelve (run_id, resumen o error)."""
    run_id = f"{arch}_{project}_r{rep}"
    LOGS.mkdir(parents=True, exist_ok=True)
    log = (LOGS / f"{run_id}.log").open("w", encoding="utf-8") if quiet else None
    redirect = contextlib.redirect_stdout(log) if log else contextlib.nullcontext()
    try:
        with redirect:
            summary = run_trajectory(arch, project, rep)
            row = evaluate(ROOT / "results" / "runs" / run_id, use_sonar=use_sonar)
        return run_id, (f"{summary['status']} | M1={row['m1_pass_pct']} M2={row['m2_cc_mean']} "
                        f"M3Δ={row['m3_dup_pct_delta']} | {summary['llm_calls']} llamadas")
    except Exception as exc:  # se registra y se sigue con la siguiente
        if log:
            traceback.print_exc(file=log)
        else:
            traceback.print_exc()
        return run_id, f"FALLO: {type(exc).__name__}: {exc}"
    finally:
        if log:
            log.close()


def main() -> int:
    cfg = load_config()
    exp = cfg["experiment"]
    parser = argparse.ArgumentParser(description="Corre el experimento completo.")
    parser.add_argument("--reps", type=int, default=exp["reps"])
    parser.add_argument("--projects", nargs="+", default=exp["projects"])
    parser.add_argument("--archs", nargs="+", default=exp["archs"])
    parser.add_argument("--no-sonar", action="store_true")
    parser.add_argument("--skip-existing", action="store_true",
                        help="no repetir run_ids que ya tienen run.json (para reanudar)")
    parser.add_argument("--workers", type=int, default=1, help="trayectorias en paralelo")
    args = parser.parse_args()
    use_sonar = cfg["sonar"].get("enabled", True) and not args.no_sonar

    combos = list(itertools.product(args.archs, args.projects, range(1, args.reps + 1)))
    random.Random(exp["seed"]).shuffle(combos)  # aleatorización del orden de ejecución
    if args.skip_existing:
        combos = [c for c in combos
                  if not (ROOT / "results" / "runs" / f"{c[0]}_{c[1]}_r{c[2]}" / "run.json").exists()]

    total, failures = len(combos), []
    t0 = time.monotonic()
    print(f"{total} trayectorias | sonar={'sí' if use_sonar else 'no'} | seed={exp['seed']} "
          f"| workers={args.workers}\n", flush=True)

    if args.workers <= 1:
        results = (run_one(a, p, r, use_sonar, quiet=False) for a, p, r in combos)
    else:
        pool = ProcessPoolExecutor(max_workers=args.workers)
        futures = [pool.submit(run_one, a, p, r, use_sonar, True) for a, p, r in combos]
        results = (f.result() for f in as_completed(futures))

    for i, (run_id, info) in enumerate(results, 1):
        print(f"[{i}/{total}] {run_id}: {info}  ({(time.monotonic() - t0) / 60:.1f} min)", flush=True)
        if info.startswith("FALLO"):
            failures.append(f"{run_id}: {info}")

    print(f"\nTerminado en {(time.monotonic() - t0) / 60:.1f} min. Fallos de orquestación: {len(failures)}")
    for f in failures:
        print(f"  - {f}")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
