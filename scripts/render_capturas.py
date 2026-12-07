"""Genera las capturas del paper (docs/06_PAPER.md §6) como PNG con la salida REAL de cada comando.

No requiere entorno gráfico: ejecuta el comando, toma su salida y la dibuja en una "ventana de terminal".
Uso: python scripts/render_capturas.py   →  docs/capturas/cap1_estructura.png ... cap8_analyze.png
La captura 7 (dashboard de SonarQube) necesita un navegador y se toma a mano.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "capturas"
PY = sys.executable
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
RUN = "A4_P2_existencias_r3"  # trayectoria con rechazo del revisor → corrección
MAX_LINES, MAX_COLS = 42, 110


def sh(cmd: str, cwd: Path = ROOT) -> str:
    res = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
    return (res.stdout + res.stderr).rstrip()


def render(name: str, prompt: str, text: str) -> None:
    lines = [f"$ {prompt}"] + text.splitlines()
    if len(lines) > MAX_LINES:
        lines = lines[:MAX_LINES - 1] + ["…"]
    lines = [ln if len(ln) <= MAX_COLS else ln[:MAX_COLS - 1] + "…" for ln in lines]
    font = ImageFont.truetype(FONT, 26)
    cw, lh, pad, bar = font.getbbox("M")[2], 34, 28, 44
    width = pad * 2 + cw * max(60, max(len(ln) for ln in lines))
    height = bar + pad * 2 + lh * len(lines)
    img = Image.new("RGB", (width, height), "#1e1e1e")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width, bar], fill="#323233")
    for i, c in enumerate(("#ff5f56", "#ffbd2e", "#27c93f")):
        d.ellipse([18 + i * 30, 13, 36 + i * 30, 31], fill=c)
    for i, ln in enumerate(lines):
        color = "#4ec9b0" if i == 0 else ("#f48771" if "FAIL" in ln or "false" in ln
                                          else "#b5cea8" if "passed" in ln or "PASSED" in ln or "✅" in ln
                                          else "#d4d4d4")
        d.text((pad, bar + pad + i * lh), ln, font=font, fill=color)
    img.save(OUT / name)
    print("ok", name)


def hidden_tests_output() -> str:
    run = ROOT / "results" / "runs" / RUN
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "w"
        shutil.copytree(run / "final", work)
        shutil.copytree(ROOT / "projects" / "P2_existencias" / "hidden_tests", work / "hidden_tests")
        return sh(f"{PY} -m pytest hidden_tests -v -p no:cacheprovider 2>&1 | grep -E 'PASSED|FAILED|passed|failed'"
                  " | sed -E 's#^hidden_tests/##; s# +\\[ *[0-9]+%\\]##'", cwd=work)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    run = f"results/runs/{RUN}"
    render("cap1_estructura.png", "tree -L 2 --dirsfirst",
           sh("tree -L 2 --dirsfirst -I '.venv|workdirs|__pycache__|runs|runs_old|logs|capturas|*Zone.Identifier'"))
    render("cap2_check_projects.png", "python scripts/check_projects.py", sh(f"{PY} scripts/check_projects.py"))
    render("cap3_trayectoria.png", f"python -m agents.run --arch A4 --project P2_existencias --rep 3",
           sh(f"head -34 results/logs/{RUN}.log"))
    render("cap4_patch.png", f"head -40 {run}/patch.diff", sh(f"sed -n '/app\\/main.py/,$p' {run}/patch.diff | head -40"))
    render("cap5_pruebas_ocultas.png", "pytest hidden_tests -v   # sobre el código final del agente",
           hidden_tests_output())
    render("cap6_radon.png", f"radon cc -s -a {run}/final/app/main.py",
           sh(f"{ROOT}/.venv/bin/radon cc -s -a {run}/final/app/main.py"))
    render("cap8_analyze.png", "python -m eval.analyze", sh(f"{PY} -m eval.analyze"))


if __name__ == "__main__":
    main()
