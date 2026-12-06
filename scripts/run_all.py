"""Orquesta todas las trayectorias (arch × project × rep) en orden aleatorio con semilla.

Uso: python scripts/run_all.py [--reps N] [--projects P1_catalogo ...] [--archs A1 ...]
                               [--no-sonar] [--skip-existing]
"""
import argparse
import itertools
import random
import sys
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agents.run import load_config, run_trajectory  # noqa: E402
from eval.evaluate import evaluate  # noqa: E402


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
    args = parser.parse_args()
    use_sonar = cfg["sonar"].get("enabled", True) and not args.no_sonar

    combos = list(itertools.product(args.archs, args.projects, range(1, args.reps + 1)))
    random.Random(exp["seed"]).shuffle(combos)  # aleatorización del orden de ejecución

    total, failures = len(combos), []
    t0 = time.monotonic()
    print(f"{total} trayectorias | sonar={'sí' if use_sonar else 'no'} | seed={exp['seed']}\n")
    for i, (arch, project, rep) in enumerate(combos, 1):
        run_id = f"{arch}_{project}_r{rep}"
        run_dir = ROOT / "results" / "runs" / run_id
        elapsed = time.monotonic() - t0
        print(f"\n[{i}/{total}] {run_id}  (transcurrido {elapsed / 60:.1f} min)")
        if args.skip_existing and (run_dir / "run.json").exists():
            print("  ya existe, se omite")
            continue
        try:
            run_trajectory(arch, project, rep)
            evaluate(run_dir, use_sonar=use_sonar)
        except Exception as exc:  # se registra y se sigue con la siguiente
            traceback.print_exc()
            failures.append(f"{run_id}: {type(exc).__name__}: {exc}")

    print(f"\nTerminado en {(time.monotonic() - t0) / 60:.1f} min. Fallos de orquestación: {len(failures)}")
    for f in failures:
        print(f"  - {f}")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
