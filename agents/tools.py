"""Herramientas del agente, confinadas al workdir de la trayectoria."""
import subprocess
import sys
from pathlib import Path

READ_LIMIT = 20_000
TESTS_OUTPUT_LIMIT = 4_000
TESTS_TIMEOUT_S = 60
FORBIDDEN = ("hidden_tests", "_reference", ".git")
IGNORED_DIRS = {".git", "__pycache__", ".pytest_cache"}


class Sandbox:
    """Ejecuta las herramientas dentro de un único directorio de trabajo."""

    def __init__(self, workdir: Path):
        self.workdir = Path(workdir).resolve()

    def _resolve(self, path: str) -> Path:
        """Valida una ruta relativa y la convierte en absoluta dentro del workdir."""
        if not path or Path(path).is_absolute():
            raise ValueError("la ruta debe ser relativa al repositorio")
        parts = Path(path).parts
        if ".." in parts:
            raise ValueError("no se permite '..' en la ruta")
        if any(p in FORBIDDEN for p in parts):
            raise ValueError("ruta no permitida")
        full = (self.workdir / path).resolve()
        if not full.is_relative_to(self.workdir):
            raise ValueError("la ruta sale del repositorio")
        return full

    def list_files(self) -> str:
        files = [
            str(p.relative_to(self.workdir))
            for p in sorted(self.workdir.rglob("*"))
            if p.is_file() and not IGNORED_DIRS.intersection(p.relative_to(self.workdir).parts)
        ]
        return "\n".join(files)

    def read_file(self, path: str) -> str:
        full = self._resolve(path)
        if not full.is_file():
            return f"ERROR: no existe el archivo {path}"
        text = full.read_text(encoding="utf-8", errors="replace")
        if len(text) > READ_LIMIT:
            text = text[:READ_LIMIT] + "\n... [truncado]"
        return text

    def write_file(self, path: str, content: str) -> str:
        full = self._resolve(path)
        full.parent.mkdir(parents=True, exist_ok=True)
        full.write_text(content, encoding="utf-8")
        return "ok"

    def run_tests(self) -> str:
        cmd = [sys.executable, "-m", "pytest", "tests/", "-q", "-p", "no:cacheprovider"]
        try:
            proc = subprocess.run(cmd, cwd=self.workdir, capture_output=True, text=True,
                                  timeout=TESTS_TIMEOUT_S)
        except subprocess.TimeoutExpired:
            return f"ERROR: las pruebas superaron {TESTS_TIMEOUT_S}s"
        output = (proc.stdout + proc.stderr)[-TESTS_OUTPUT_LIMIT:]
        return f"exit code: {proc.returncode}\n{output}"

    def execute(self, name: str, args: dict) -> str:
        """Ejecuta una herramienta; los errores se devuelven como texto al LLM."""
        try:
            if name == "list_files":
                return self.list_files()
            if name == "read_file":
                return self.read_file(args["path"])
            if name == "write_file":
                return self.write_file(args["path"], args["content"])
            if name == "run_tests":
                return self.run_tests()
            return f"ERROR: herramienta desconocida {name}"
        except KeyError as exc:
            return f"ERROR: falta el argumento {exc}"
        except Exception as exc:
            return f"ERROR: {type(exc).__name__}: {exc}"


def git_diff(workdir: Path) -> str:
    """Diff de todos los cambios (incluye archivos nuevos) contra el commit base."""
    subprocess.run(["git", "add", "-A"], cwd=workdir, capture_output=True, check=True)
    proc = subprocess.run(["git", "diff", "--cached", "base"], cwd=workdir,
                          capture_output=True, text=True, check=True)
    return proc.stdout


# --- Schemas en formato OpenAI -------------------------------------------------

def _fn(name: str, description: str, properties: dict | None = None, required=None) -> dict:
    return {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object", "properties": properties or {},
                       "required": required or []},
    }}


SCHEMAS = {
    "list_files": _fn("list_files", "Lista los archivos del repositorio."),
    "read_file": _fn("read_file", "Lee un archivo del repositorio.",
                     {"path": {"type": "string", "description": "Ruta relativa"}}, ["path"]),
    "write_file": _fn("write_file", "Sobrescribe (o crea) un archivo completo con el contenido dado.",
                      {"path": {"type": "string", "description": "Ruta relativa"},
                       "content": {"type": "string", "description": "Contenido completo del archivo"}},
                      ["path", "content"]),
    "run_tests": _fn("run_tests", "Ejecuta las pruebas visibles (pytest tests/) y devuelve la salida."),
    "finish": _fn("finish", "Termina tu trabajo.",
                  {"summary": {"type": "string", "description": "Resumen breve de lo hecho"}},
                  ["summary"]),
    "submit_review": _fn("submit_review", "Emite el veredicto de la revisión y termina.",
                         {"approved": {"type": "boolean"},
                          "issues": {"type": "array", "items": {"type": "string"},
                                     "description": "Problemas concretos y accionables"}},
                         ["approved", "issues"]),
}

WRITER_TOOLS = ["list_files", "read_file", "write_file", "run_tests", "finish"]
REVIEWER_TOOLS = ["list_files", "read_file", "run_tests", "submit_review"]
