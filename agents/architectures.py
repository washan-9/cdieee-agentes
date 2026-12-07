"""Arquitecturas A1–A4: mismo bucle, distintos roles, prompts y encadenamiento."""
from dataclasses import dataclass

from agents import prompts
from agents.core import Budget, RunLogger, run_agent_loop
from agents.llm import LLM
from agents.tools import REVIEWER_TOOLS, WRITER_TOOLS, Sandbox, git_diff


@dataclass
class Context:
    """Todo lo que necesita una arquitectura para ejecutar una trayectoria."""

    llm: LLM
    sandbox: Sandbox
    budget: Budget
    logger: RunLogger
    task: str
    total_budget: int  # B = max_llm_calls_total
    deadline: float


@dataclass
class ArchOutcome:
    finished: bool               # el último rol que escribe código llamó a finish
    review: dict | None = None   # veredicto del revisor (A3/A4)
    stop_reason: str = ""        # por qué terminó el último rol que escribe código


def _cap(ctx: Context, fraction: float) -> int:
    return max(1, int(fraction * ctx.total_budget + 0.5))


def _loop(ctx: Context, role: str, system: str, messages: list, tools: list[str], cap: int):
    return run_agent_loop(ctx.llm, role, system, messages, tools, ctx.sandbox, ctx.budget,
                          ctx.logger, cap, ctx.deadline)


def _diff(ctx: Context) -> str:
    return prompts.format_diff(git_diff(ctx.sandbox.workdir))


def _implementer_start(ctx: Context) -> list:
    content = prompts.IMPLEMENTER_START.format(task=ctx.task, files=ctx.sandbox.list_files())
    return [{"role": "user", "content": content}]


def _review(ctx: Context) -> dict | None:
    """Revisor con contexto NUEVO (TASK + diff). Devuelve el veredicto o None si no lo emitió."""
    messages = [{"role": "user",
                 "content": prompts.REVIEWER_START.format(task=ctx.task, diff=_diff(ctx))}]
    result = _loop(ctx, "reviewer", prompts.REVIEWER_SYSTEM, messages, REVIEWER_TOOLS, _cap(ctx, 0.15))
    if result.review is None:
        print("  [reviewer] no emitió veredicto; se da por terminada la revisión")
    return result.review


def a1(ctx: Context) -> ArchOutcome:
    """Agente único directo."""
    result = _loop(ctx, "implementer", prompts.IMPLEMENTER_SYSTEM, _implementer_start(ctx),
                   WRITER_TOOLS, ctx.total_budget)
    return ArchOutcome(result.finished, stop_reason=result.stop_reason)


def a2(ctx: Context) -> ArchOutcome:
    """Agente único con autorrevisión en la misma conversación."""
    messages = _implementer_start(ctx)
    result = _loop(ctx, "implementer", prompts.IMPLEMENTER_SYSTEM, messages, WRITER_TOOLS,
                   _cap(ctx, 0.65))
    if ctx.budget.remaining == 0:
        return ArchOutcome(result.finished, stop_reason=result.stop_reason)
    messages.append({"role": "user", "content": prompts.SELF_REVIEW.format(diff=_diff(ctx))})
    result = _loop(ctx, "implementer", prompts.IMPLEMENTER_SYSTEM, messages, WRITER_TOOLS,
                   ctx.budget.remaining)
    return ArchOutcome(result.finished, stop_reason=result.stop_reason)


def a3(ctx: Context) -> ArchOutcome:
    """Implementador + revisor; el implementador corrige en su misma conversación."""
    messages = _implementer_start(ctx)
    result = _loop(ctx, "implementer", prompts.IMPLEMENTER_SYSTEM, messages, WRITER_TOOLS,
                   _cap(ctx, 0.6))
    if ctx.budget.remaining == 0:
        return ArchOutcome(result.finished, stop_reason=result.stop_reason)
    review = _review(ctx)
    if review is not None and review["approved"]:
        return ArchOutcome(True, review, "approved")  # aprobado por el revisor = trayectoria completa
    if review is None or ctx.budget.remaining == 0:
        return ArchOutcome(result.finished, review, result.stop_reason)
    feedback = prompts.FEEDBACK_TO_IMPLEMENTER.format(issues=prompts.format_issues(review["issues"]))
    messages.append({"role": "user", "content": feedback})
    result = _loop(ctx, "implementer", prompts.IMPLEMENTER_SYSTEM, messages, WRITER_TOOLS,
                   ctx.budget.remaining)
    return ArchOutcome(result.finished, review, result.stop_reason)


def a4(ctx: Context) -> ArchOutcome:
    """Implementador + revisor + corrector (cada uno con contexto propio)."""
    result = _loop(ctx, "implementer", prompts.IMPLEMENTER_SYSTEM, _implementer_start(ctx),
                   WRITER_TOOLS, _cap(ctx, 0.5))
    if ctx.budget.remaining == 0:
        return ArchOutcome(result.finished, stop_reason=result.stop_reason)
    review = _review(ctx)
    if review is not None and review["approved"]:
        return ArchOutcome(True, review, "approved")  # aprobado por el revisor = trayectoria completa
    if review is None or ctx.budget.remaining == 0:
        return ArchOutcome(result.finished, review, result.stop_reason)
    content = prompts.CORRECTOR_START.format(task=ctx.task, diff=_diff(ctx),
                                             issues=prompts.format_issues(review["issues"]))
    result = _loop(ctx, "corrector", prompts.CORRECTOR_SYSTEM, [{"role": "user", "content": content}],
                   WRITER_TOOLS, ctx.budget.remaining)
    return ArchOutcome(result.finished, review, result.stop_reason)


ARCHITECTURES = {"A1": a1, "A2": a2, "A3": a3, "A4": a4}
