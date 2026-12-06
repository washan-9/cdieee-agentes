"""results.csv → tablas (md/csv), prueba de Friedman y figuras.

Uso: python -m eval.analyze
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import friedmanchisquare  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
TABLES = RESULTS / "tables"
FIGURES = RESULTS / "figures"

PRODUCT_METRICS = {
    "m1_pass_pct": "M1 (% pruebas ocultas)",
    "m2_cc_mean": "M2 (CC media)",
    "m2_cc_delta_total": "M2 Δ (CC total vs base)",
    "m3_dup_pct_delta": "M3 (Δ % duplicación)",
    "m4_debt_min_delta": "M4 (Δ deuda, min)",
}
EFFICIENCY_METRICS = {
    "duration_s": "Tiempo (s)",
    "input_tokens": "Tokens entrada",
    "output_tokens": "Tokens salida",
    "llm_calls": "Llamadas al LLM",
}
COLOR = "#4C72B0"


def load() -> pd.DataFrame:
    df = pd.read_csv(RESULTS / "results.csv", na_values=["NA"])
    df = df[df["rep"] >= 1]  # rep 0 = corridas de prueba del desarrollo
    df["total_tokens"] = df["input_tokens"] + df["output_tokens"]
    return df


def load_runs(df: pd.DataFrame) -> pd.DataFrame:
    """Datos de run.json (revisión y motivo de término) para las trayectorias del CSV."""
    rows = []
    for run_id in df["run_id"]:
        path = RESULTS / "runs" / run_id / "run.json"
        if not path.exists():
            continue
        run = json.loads(path.read_text(encoding="utf-8"))
        review = run.get("review") or {}
        rows.append({
            "run_id": run_id, "arch": run["arch"],
            "stop_reason": run.get("stop_reason") or "NA",
            "reviewed": bool(review),
            "approved": review.get("approved") if review else None,
            "n_issues": len(review.get("issues", [])) if review else None,
            "corrector_calls": run.get("calls_by_role", {}).get("corrector", 0),
        })
    return pd.DataFrame(rows)


def review_table(df: pd.DataFrame, archs: list[str]) -> str:
    """Revisiones (A3/A4) y motivo de término por arquitectura."""
    runs = load_runs(df)
    lines = ["**Revisiones y motivo de término por arquitectura**", "",
             "| Arquitectura | Trayectorias | Revisor emitió veredicto | Aprobadas | Rechazadas (→ corrección) "
             "| Observaciones por veredicto (mediana) | Terminó con finish/aprobación | Agotó presupuesto o tope de fase "
             "| Abandonó herramientas |",
             "|---|---|---|---|---|---|---|---|---|"]
    for arch in archs:
        r = runs[runs["arch"] == arch]
        rev = r[r["reviewed"]]
        has_reviewer = arch in ("A3", "A4")
        approved = int((rev["approved"] == True).sum())  # noqa: E712
        rejected = int((rev["approved"] == False).sum())  # noqa: E712
        issues = f"{rev['n_issues'].median():.0f}" if len(rev) else "—"
        lines.append(
            f"| {arch} | {len(r)} | {f'{len(rev)}/{len(r)}' if has_reviewer else '—'} "
            f"| {approved if has_reviewer else '—'} | {rejected if has_reviewer else '—'} | {issues if has_reviewer else '—'} "
            f"| {r['stop_reason'].isin(['finish', 'approved']).sum()} "
            f"| {r['stop_reason'].isin(['budget', 'phase_cap']).sum()} "
            f"| {(r['stop_reason'] == 'no_tool_calls').sum()} |")
    lines += ["", "_Motivo de término del último rol que escribe código. Si el revisor no llama a submit_review "
                  "dentro de su tope de llamadas, la trayectoria termina sin veredicto._"]
    return "\n".join(lines) + "\n"


def per_project_m1(df: pd.DataFrame, archs: list[str]) -> str:
    """M1 mediano por proyecto y arquitectura (para ver dónde hay diferencias)."""
    table = per_block(df, "m1_pass_pct").reindex(columns=archs).round(1)
    return "**M1 por proyecto y arquitectura (mediana de las repeticiones)**\n\n" + table.to_markdown() + "\n"


def per_block(df: pd.DataFrame, metric: str) -> pd.DataFrame:
    """Mediana de las repeticiones por (arch, project): tabla proyectos × arquitecturas."""
    return df.groupby(["project", "arch"])[metric].median().unstack("arch")


def summarize(df: pd.DataFrame, metrics: dict, archs: list[str], dec: int = 2) -> pd.DataFrame:
    """Una fila por arquitectura; cada celda 'mediana [min–max]' sobre los proyectos."""
    rows = []
    for arch in archs:
        row = {"Arquitectura": arch}
        for col, label in metrics.items():
            values = per_block(df, col).get(arch, pd.Series(dtype=float)).dropna()
            row[label] = (f"{values.median():.{dec}f} [{values.min():.{dec}f}–{values.max():.{dec}f}]"
                          if len(values) else "NA")
        rows.append(row)
    return pd.DataFrame(rows)


def save_table(table: pd.DataFrame, name: str, title: str, note: str) -> None:
    table.to_csv(TABLES / f"{name}.csv", index=False)
    md = f"**{title}**\n\n{table.to_markdown(index=False)}\n\n_{note}_\n"
    (TABLES / f"{name}.md").write_text(md, encoding="utf-8")


def friedman(df: pd.DataFrame, archs: list[str]) -> str:
    lines = ["**Prueba de Friedman por métrica (bloques = proyectos)**", "",
             "| Métrica | n | k | χ² | p | W de Kendall |", "|---|---|---|---|---|---|"]
    for col, label in {**PRODUCT_METRICS, "total_tokens": "Tokens totales",
                       "duration_s": "Tiempo (s)"}.items():
        blocks = per_block(df, col).reindex(columns=archs)
        if blocks.isna().any().any() or len(blocks) < 2:
            lines.append(f"| {label} | — | — | omitida (NA o bloques insuficientes) | | |")
            continue
        n, k = blocks.shape
        if (blocks.nunique(axis=1) == 1).all():  # sin variación entre arquitecturas
            lines.append(f"| {label} | {n} | {k} | 0.000 | 1.000 | 0.000 (todas iguales) |")
            continue
        stat, p = friedmanchisquare(*[blocks[a] for a in archs])
        w = stat / (n * (k - 1))
        lines.append(f"| {label} | {n} | {k} | {stat:.3f} | {p:.3f} | {w:.3f} |")
    n_proj = df["project"].nunique()
    lines += ["", f"_Análisis exploratorio, baja potencia (n = {n_proj}). "
                  f"Se usa la mediana de las repeticiones por proyecto y arquitectura._"]
    return "\n".join(lines) + "\n"


def boxplot(df: pd.DataFrame, metric: str, ylabel: str, filename: str, archs: list[str]) -> None:
    blocks = per_block(df, metric).reindex(columns=archs)
    data = [blocks[a].dropna().values for a in archs]
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.boxplot(data, tick_labels=archs, widths=0.5, medianprops={"color": COLOR, "linewidth": 2},
               boxprops={"color": "#444"}, whiskerprops={"color": "#444"}, capprops={"color": "#444"},
               flierprops={"marker": ""})
    for i, values in enumerate(data, 1):  # puntos = proyectos
        jitter = [i + (j - (len(values) - 1) / 2) * 0.05 for j in range(len(values))]
        ax.scatter(jitter, values, color=COLOR, alpha=0.7, s=22, zorder=3)
    ax.set_xlabel("Arquitectura")
    ax.set_ylabel(ylabel)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES / filename, dpi=300, facecolor="white")
    plt.close(fig)


def bar(df: pd.DataFrame, metric: str, ylabel: str, filename: str, archs: list[str]) -> None:
    values = per_block(df, metric).reindex(columns=archs).median()
    fig, ax = plt.subplots(figsize=(6, 4))
    bars = ax.bar(archs, values.values, color=COLOR, width=0.55)
    ax.bar_label(bars, fmt="%.0f", padding=3, fontsize=9)
    ax.margins(y=0.12)
    ax.set_xlabel("Arquitectura")
    ax.set_ylabel(ylabel)
    ax.grid(axis="y", alpha=0.3)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(FIGURES / filename, dpi=300, facecolor="white")
    plt.close(fig)


def main() -> int:
    df = load()
    if df.empty:
        print("results.csv no tiene trayectorias con rep >= 1")
        return 1
    TABLES.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    archs = sorted(df["arch"].unique())
    n_proj, n_reps = df["project"].nunique(), df["rep"].nunique()
    note = (f"Mediana [mín–máx] sobre {n_proj} proyectos; cada proyecto aporta la mediana de "
            f"{n_reps} repetición(es). M3/M4: variación respecto de la versión base.")

    metricas = summarize(df, PRODUCT_METRICS, archs)
    eficiencia = summarize(df, EFFICIENCY_METRICS, archs, dec=0)
    save_table(metricas, "tabla_metricas", "Métricas de producto por arquitectura", note)
    save_table(eficiencia, "tabla_eficiencia", "Eficiencia por arquitectura", note)
    (TABLES / "friedman.md").write_text(friedman(df, archs), encoding="utf-8")
    (TABLES / "tabla_revisiones.md").write_text(review_table(df, archs), encoding="utf-8")
    (TABLES / "tabla_m1_por_proyecto.md").write_text(per_project_m1(df, archs), encoding="utf-8")
    if "m3_dup_pct_delta" in df:
        p6 = per_block(df, "m3_dup_pct_delta").reindex(columns=archs).round(2)
        (TABLES / "tabla_m3_por_proyecto.md").write_text(
            "**M3 (Δ % duplicación) por proyecto y arquitectura**\n\n" + p6.to_markdown() + "\n", encoding="utf-8")

    boxplot(df, "m1_pass_pct", "M1: % de pruebas ocultas aprobadas", "fig_m1_boxplot.png", archs)
    boxplot(df, "m2_cc_mean", "M2: complejidad ciclomática media", "fig_m2_boxplot.png", archs)
    bar(df, "total_tokens", "Tokens totales (mediana)", "fig_tokens_bar.png", archs)
    bar(df, "duration_s", "Duración (s, mediana)", "fig_tiempo_bar.png", archs)

    print(f"\n{len(df)} trayectorias | {n_proj} proyectos | {len(archs)} arquitecturas | {n_reps} rep(s)")
    print("Estados:", df["status"].value_counts().to_dict())
    print("\n" + metricas.to_string(index=False))
    print("\n" + eficiencia.to_string(index=False))
    print(f"\nTablas en {TABLES.relative_to(ROOT)}/ | Figuras en {FIGURES.relative_to(ROOT)}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
