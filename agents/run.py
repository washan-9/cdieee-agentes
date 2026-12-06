"""CLI de una trayectoria (contrato docs/01_CONTRATOS.md §3).

Uso: python -m agents.run --arch A1 --project P1_catalogo --rep 1 [--seed 42]
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

import yaml

from agents import prompts
from agents.architectures import ARCHITECTURES, Context
from agents.core import Budget, RunLogger, RunTimeout
from agents.llm import LLM, LLMError
from agents.tools import Sandbox, git_diff

ROOT = Path(__file__).resolve().parent.parent
HIDDEN = ("hidden_tests", "_reference")
JUNK = ("__pycache__", ".pytest_cache", "report.xml")


def load_config() -> dict:
    return yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))


def _git(workdir: Path, *args: str) -> None:
    subprocess.run(["git", "-c", "user.name=agente", "-c", "user.email=agente@local", *args],
                   cwd=workdir, check=True, capture_output=True)


def prepare_workdir(project: str, workdir: Path) -> None:
    """Copia el proyecto SIN hidden_tests/ ni _reference/ y crea el commit 'base'."""
    if workdir.exists():
        shutil.rmtree(workdir)
    shutil.copytree(ROOT / "projects" / project, workdir,
                    ignore=shutil.ignore_patterns(*HIDDEN, *JUNK))
    (workdir / ".gitignore").write_text("\n".join(JUNK) + "\n", encoding="utf-8")
    _git(workdir, "init", "-q")
    _git(workdir, "add", "-A")
    _git(workdir, "commit", "-q", "-m", "base")
    _git(workdir, "tag", "base")


def prepare_results_dir(run_dir: Path) -> None:
    """Nunca se borran corridas previas: si ya existe, se mueve a results/runs_old/."""
    if run_dir.exists():
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        old = run_dir.parent.parent / "runs_old" / f"{run_dir.name}__{stamp}"
        old.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(run_dir), str(old))
        print(f"  (corrida previa movida a {old.relative_to(ROOT)})")
    run_dir.mkdir(parents=True)


def prompts_hash() -> str:
    return hashlib.sha256(Path(prompts.__file__).read_bytes()).hexdigest()[:12]


def run_trajectory(arch: str, project: str, rep: int, seed: int | None = None,
                   model: str | None = None) -> dict:
    cfg = load_config()
    if model:
        cfg["llm"]["model"] = model
    run_id = f"{arch}_{project}_r{rep}"
    workdir = ROOT / "workdirs" / run_id
    run_dir = ROOT / "results" / "runs" / run_id
    total_budget = cfg["budget"]["max_llm_calls_total"]
    seed = seed if seed is not None else cfg["experiment"].get("seed")

    print(f"=== {run_id} ===")
    prepare_workdir(project, workdir)
    prepare_results_dir(run_dir)
    logger = RunLogger(run_dir / "log.jsonl")

    started = datetime.now(timezone.utc)
    t0 = time.monotonic()
    status, error, review, stop_reason = "ok", None, None, ""
    try:
        llm = LLM(cfg["llm"], seed=seed)
        ctx = Context(llm=llm, sandbox=Sandbox(workdir), budget=Budget(total_budget), logger=logger,
                      task=(workdir / "TASK.md").read_text(encoding="utf-8"),
                      total_budget=total_budget, deadline=t0 + cfg["budget"]["run_timeout_s"])
        outcome = ARCHITECTURES[arch](ctx)
        review = outcome.review
        stop_reason = outcome.stop_reason
        if not outcome.finished:
            status = "budget_exhausted"
    except RunTimeout:
        status, error = "timeout", f"se superaron {cfg['budget']['run_timeout_s']}s"
    except LLMError as exc:
        status, error = "error", f"LLMError: {exc}"
    except Exception as exc:  # no perder la trayectoria por un bug: se registra y se sigue
        status, error = "error", f"{type(exc).__name__}: {exc}"
        traceback.print_exc()
    duration = time.monotonic() - t0

    (run_dir / "patch.diff").write_text(git_diff(workdir), encoding="utf-8")
    shutil.copytree(workdir, run_dir / "final", ignore=shutil.ignore_patterns(".git", *JUNK))

    s = logger.stats
    summary = {
        "run_id": run_id, "arch": arch, "project": project, "rep": rep,
        "model": cfg["llm"]["model"], "base_url": cfg["llm"]["base_url"],
        "temperature": cfg["llm"].get("temperature", 0), "seed": seed,
        "prompts_hash": prompts_hash(),
        "status": status, "error": error, "stop_reason": stop_reason,
        "duration_s": round(duration, 2),
        "llm_calls": s.llm_calls, "input_tokens": s.input_tokens, "output_tokens": s.output_tokens,
        "calls_by_role": s.calls_by_role,
        "review": review,
        "budget_total": total_budget,
        "started_at": started.isoformat(),
        "finished_at": datetime.now(timezone.utc).isoformat(),
    }
    (run_dir / "run.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"=== {run_id}: {status} | {s.llm_calls} llamadas | {s.input_tokens}+{s.output_tokens} tokens "
          f"| {duration:.1f}s ===")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Ejecuta una trayectoria de agente.")
    parser.add_argument("--arch", required=True, choices=sorted(ARCHITECTURES))
    parser.add_argument("--project", required=True)
    parser.add_argument("--rep", type=int, required=True)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--model", default=None, help="sobrescribe llm.model de config.yaml")
    args = parser.parse_args()
    if not (ROOT / "projects" / args.project).is_dir():
        parser.error(f"no existe el proyecto {args.project}")
    summary = run_trajectory(args.arch, args.project, args.rep, args.seed, args.model)
    return 0 if summary["status"] != "error" else 1


if __name__ == "__main__":
    sys.exit(main())
