"""Cliente LLM compatible con OpenAI (OpenRouter, Gemini, Groq, OpenAI...) con reintentos."""
import os
import time
from dataclasses import dataclass

from dotenv import load_dotenv
from openai import OpenAI


class LLMError(Exception):
    """La API falló incluso después de los reintentos."""


@dataclass
class Usage:
    input_tokens: int
    output_tokens: int
    estimated: bool = False


class LLM:
    def __init__(self, llm_cfg: dict, seed: int | None = None):
        load_dotenv()
        api_key = os.environ.get(llm_cfg["api_key_env"], "")
        if not api_key:
            raise LLMError(f"Falta {llm_cfg['api_key_env']} en .env")
        self.model = llm_cfg["model"]
        self.base_url = llm_cfg["base_url"]
        self.temperature = llm_cfg.get("temperature", 0)
        self.max_tokens = llm_cfg.get("max_output_tokens", 4096)
        self.max_retries = llm_cfg.get("retry", {}).get("max_retries", 5)
        self.backoff_s = llm_cfg.get("retry", {}).get("backoff_s", 10)
        self.seed = seed
        self.client = OpenAI(
            base_url=self.base_url,
            api_key=api_key,
            timeout=llm_cfg.get("request_timeout_s", 120),
            max_retries=0,  # los reintentos los manejamos aquí, con backoff propio
        )

    def chat(self, messages: list[dict], tools: list[dict]) -> tuple[dict, Usage, str]:
        """Una llamada al modelo. Devuelve (mensaje del asistente como dict, uso, finish_reason)."""
        last_error = None
        for attempt in range(self.max_retries + 1):
            try:
                kwargs = dict(model=self.model, messages=messages, tools=tools,
                              temperature=self.temperature, max_tokens=self.max_tokens)
                if self.seed is not None:
                    kwargs["seed"] = self.seed
                response = self.client.chat.completions.create(**kwargs)
                if not response.choices:
                    raise LLMError(f"respuesta sin choices: {response}")
                return self._parse(response, messages)
            except Exception as exc:  # rate limit, timeout, 5xx, respuesta vacía...
                last_error = exc
                if attempt < self.max_retries:
                    wait = self.backoff_s * (attempt + 1)
                    print(f"    [llm] error ({type(exc).__name__}: {str(exc)[:120]}); reintento en {wait}s")
                    time.sleep(wait)
        raise LLMError(f"{type(last_error).__name__}: {last_error}")

    @staticmethod
    def _parse(response, messages: list[dict]) -> tuple[dict, Usage, str]:
        choice = response.choices[0]
        msg = choice.message
        out = {"role": "assistant", "content": msg.content or ""}
        if msg.tool_calls:
            out["tool_calls"] = [
                {"id": tc.id, "type": "function",
                 "function": {"name": tc.function.name, "arguments": tc.function.arguments or "{}"}}
                for tc in msg.tool_calls
            ]
        u = response.usage
        if u and u.prompt_tokens is not None:
            usage = Usage(u.prompt_tokens, u.completion_tokens or 0)
        else:  # el proveedor no devolvió usage: estimación len/4
            text_in = sum(len(str(m.get("content", ""))) for m in messages)
            text_out = len(out["content"]) + len(str(out.get("tool_calls", "")))
            usage = Usage(text_in // 4, text_out // 4, estimated=True)
        return out, usage, choice.finish_reason or ""
