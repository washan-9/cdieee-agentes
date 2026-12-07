"""Bucle genérico de agente con tool calling (reutilizado por A1–A4)."""
import json
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from agents import prompts
from agents.llm import LLM
from agents.tools import SCHEMAS, Sandbox


class RunTimeout(Exception):
    """Se superó el tiempo máximo de la trayectoria."""


@dataclass
class Budget:
    """Presupuesto de llamadas compartido por todos los roles de una trayectoria."""

    remaining: int


@dataclass
class Stats:
    llm_calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    calls_by_role: dict = field(default_factory=lambda: {"implementer": 0, "reviewer": 0, "corrector": 0})


class RunLogger:
    """Escribe una línea en log.jsonl por cada llamada al LLM y acumula estadísticas."""

    def __init__(self, path: Path):
        self.path = path
        self.stats = Stats()

    def log(self, role: str, usage, tool_calls: list[dict], finish_reason: str) -> None:
        s = self.stats
        s.llm_calls += 1
        s.input_tokens += usage.input_tokens
        s.output_tokens += usage.output_tokens
        s.calls_by_role[role] = s.calls_by_role.get(role, 0) + 1
        entry = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "role": role,
            "call_idx": s.llm_calls,
            "input_tokens": usage.input_tokens,
            "output_tokens": usage.output_tokens,
            "tool_calls": [{"name": t["name"], "args_summary": t["args_summary"]} for t in tool_calls],
            "finish_reason": finish_reason,
        }
        if usage.estimated:
            entry["estimated"] = True
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")


@dataclass
class AgentResult:
    messages: list
    finished: bool
    review: dict | None
    calls: int
    stop_reason: str = "finish"  # finish | phase_cap | budget | no_tool_calls


def _summarize_args(name: str, args: dict) -> str:
    if name == "write_file":
        return f"path={args.get('path')} content_len={len(str(args.get('content', '')))}"
    text = json.dumps(args, ensure_ascii=False)
    return text if len(text) <= 200 else text[:200] + "…"


def _parse_args(raw: str) -> dict:
    try:
        args = json.loads(raw or "{}")
        return args if isinstance(args, dict) else {}
    except json.JSONDecodeError:
        return {}


def run_agent_loop(llm: LLM, role: str, system_prompt: str, messages: list, tools: list[str],
                   sandbox: Sandbox, budget: Budget, logger: RunLogger, phase_cap: int,
                   deadline: float) -> AgentResult:
    """Llama al LLM y ejecuta sus herramientas hasta finish/submit_review o fin de presupuesto.

    `messages` se modifica en el lugar (sin el system prompt), así A2/A3 pueden continuar
    la misma conversación.
    """
    schemas = [SCHEMAS[t] for t in tools]
    reminder = prompts.USE_TOOLS_REMINDER_REVIEWER if role == "reviewer" else prompts.USE_TOOLS_REMINDER
    calls = 0
    no_tool_streak = 0

    while calls < phase_cap and budget.remaining > 0:
        if time.monotonic() > deadline:
            raise RunTimeout()
        msg, usage, finish_reason = llm.chat([{"role": "system", "content": system_prompt}, *messages],
                                             schemas)
        calls += 1
        budget.remaining -= 1
        messages.append(msg)

        tool_calls = msg.get("tool_calls", [])
        parsed = [(tc, tc["function"]["name"], _parse_args(tc["function"]["arguments"]))
                  for tc in tool_calls]
        summaries = [{"name": n, "args_summary": _summarize_args(n, a)} for _, n, a in parsed]
        logger.log(role, usage, summaries, finish_reason)
        print(f"  [{role} #{calls} | quedan {budget.remaining}] "
              + (", ".join(f"{s['name']}({s['args_summary'][:60]})" for s in summaries) or "(sin tools)"))

        if not tool_calls:
            no_tool_streak += 1
            if no_tool_streak >= 2:
                return AgentResult(messages, False, None, calls, "no_tool_calls")
            messages.append({"role": "user", "content": reminder})
            continue
        no_tool_streak = 0

        done, review = False, None
        for tc, name, args in parsed:
            if name not in tools:
                result = f"ERROR: la herramienta {name} no está disponible para este rol"
            elif name == "finish":
                result, done = "ok", True
            elif name == "submit_review":
                issues = args.get("issues") or []
                review = {"approved": bool(args.get("approved")),
                          "issues": [str(i) for i in issues] if isinstance(issues, list) else [str(issues)]}
                result, done = "ok", True
            else:
                result = sandbox.execute(name, args)
            # Toda tool_call necesita su respuesta, aunque ya se haya llamado a finish.
            messages.append({"role": "tool", "tool_call_id": tc["id"], "content": result})
        if done:
            return AgentResult(messages, True, review, calls, "finish")

    return AgentResult(messages, False, None, calls, "budget" if budget.remaining <= 0 else "phase_cap")
