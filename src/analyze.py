"""Run SQL analytics queries against SQLite and export JSON + Markdown executive report."""

import json
import sqlite3
from dataclasses import asdict
from pathlib import Path

from src.etl_clean import DataQualityReport


def load_named_queries(sql_file_path: Path) -> dict[str, str]:
    """Parse `-- query: <name>` blocks from a SQL file."""
    queries: dict[str, str] = {}
    current_name: str | None = None
    buffer: list[str] = []

    for line in sql_file_path.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("-- query:"):
            if current_name is not None:
                queries[current_name] = "\n".join(buffer).strip()
                buffer.clear()
            current_name = line.split(":", maxsplit=1)[1].strip()
        elif current_name is not None:
            buffer.append(line)

    if current_name is not None:
        queries[current_name] = "\n".join(buffer).strip()

    return queries


def _query_dicts(conn: sqlite3.Connection, sql: str) -> list[dict]:
    conn.row_factory = sqlite3.Row
    cursor = conn.execute(sql)
    return [dict(row) for row in cursor.fetchall()]


def generate_analytics_outputs(
    db_path: Path,
    queries_sql_path: Path,
    quality_report: DataQualityReport,
    json_output_path: Path,
    markdown_output_path: Path,
) -> dict:
    """Execute SQL queries and produce structured JSON KPIs and Markdown report."""
    queries = load_named_queries(queries_sql_path)

    with sqlite3.connect(db_path) as conn:
        global_kpis = _query_dicts(conn, queries["global_kpis"])[0]
        monthly = _query_dicts(conn, queries["monthly_performance"])
        by_objective = _query_dicts(conn, queries["by_objective"])
        by_placement = _query_dicts(conn, queries["by_placement"])
        campaign_ranking = _query_dicts(conn, queries["campaign_ranking"])

    summary = {
        "data_quality": asdict(quality_report),
        "global_kpis": global_kpis,
        "monthly_performance": monthly,
        "by_objective": by_objective,
        "by_placement": by_placement,
        "campaign_ranking": campaign_ranking,
    }

    json_output_path.parent.mkdir(parents=True, exist_ok=True)
    json_output_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    best_objective = by_objective[0]
    worst_objective = by_objective[-1]
    best_placement = by_placement[0]
    top_campaign = campaign_ranking[0]
    best_month = max(monthly, key=lambda m: m["revenue"])

    lines: list[str] = [
        "# Reporte Ejecutivo de Rendimiento Digital (Dataset Sintético 2025)",
        "",
        "> **Nota metodológica:** Los datos analizados provienen de un dataset sintético reproducible (`seed=42`) que simula 12 meses de campañas digitales con anomalías reales (duplicados, formatos mixtos de fecha, símbolos de moneda y registros inválidos).",
        "",
        "## 1. Control de calidad de datos (ETL)",
        "",
        f"- Registros crudos leídos: **{quality_report.total_raw_rows}**",
        f"- Registros válidos cargados en SQLite: **{quality_report.valid_rows}**",
        f"- Duplicados exactos eliminados: **{quality_report.duplicates_removed}**",
        f"- Registros inválidos descartados: **{quality_report.invalid_rows_rejected}**",
        f"- Fechas normalizadas a formato ISO (`YYYY-MM-DD`): **{quality_report.date_formats_normalized}**",
        f"- Campos monetarios estandarizados (`$` / comas): **{quality_report.currency_fields_cleaned}**",
        "",
        "## 2. KPIs globales del año",
        "",
        "| Inversión total (USD) | Ingresos atribuidos (USD) | Impresiones | Clics | Conversiones | CTR (%) | CPC (USD) | CPA (USD) | ROAS |",
        "| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        (
            f"| ${global_kpis['total_spend']:,.2f} | ${global_kpis['total_revenue']:,.2f} | "
            f"{global_kpis['total_impressions']:,} | {global_kpis['total_clicks']:,} | "
            f"{global_kpis['total_conversions']:,} | {global_kpis['ctr_pct']:.2f}% | "
            f"${global_kpis['cpc']:.2f} | ${global_kpis['cpa']:.2f} | {global_kpis['roas']:.2f}x |"
        ),
        "",
        "## 3. Rendimiento por objetivo de campaña",
        "",
        "| Objetivo | Inversión (USD) | Ingresos (USD) | Clics | Conversiones | CTR (%) | CPA (USD) | ROAS |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]

    for row in by_objective:
        lines.append(
            f"| {row['objective']} | ${row['spend']:,.2f} | ${row['revenue']:,.2f} | "
            f"{row['clicks']:,} | {row['conversions']:,} | {row['ctr_pct']:.2f}% | "
            f"${row['cpa']:.2f} | {row['roas']:.2f}x |"
        )

    lines.extend(
        [
            "",
            "## 4. Rendimiento por ubicación",
            "",
            "| Ubicación | Inversión (USD) | Ingresos (USD) | CTR (%) | CPC (USD) | CPA (USD) | ROAS |",
            "| :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )

    for row in by_placement:
        lines.append(
            f"| {row['placement']} | ${row['spend']:,.2f} | ${row['revenue']:,.2f} | "
            f"{row['ctr_pct']:.2f}% | ${row['cpc']:.2f} | ${row['cpa']:.2f} | {row['roas']:.2f}x |"
        )

    lines.extend(
        [
            "",
            "## 5. Evolución mensual",
            "",
            "| Mes | Inversión (USD) | Ingresos (USD) | Clics | Conversiones | CTR (%) | CPA (USD) | ROAS |",
            "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )

    for row in monthly:
        lines.append(
            f"| {row['report_month']} | ${row['spend']:,.2f} | ${row['revenue']:,.2f} | "
            f"{row['clicks']:,} | {row['conversions']:,} | {row['ctr_pct']:.2f}% | "
            f"${row['cpa']:.2f} | {row['roas']:.2f}x |"
        )

    lines.extend(
        [
            "",
            "## 6. Ranking de campañas por retorno (ROAS)",
            "",
            "| Campaña | Objetivo | Ubicación | Inversión (USD) | Ingresos (USD) | Conversiones | CPA (USD) | ROAS |",
            "| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |",
        ]
    )

    for row in campaign_ranking:
        lines.append(
            f"| {row['campaign_name']} | {row['objective']} | {row['placement']} | "
            f"${row['spend']:,.2f} | ${row['revenue']:,.2f} | {row['conversions']:,} | "
            f"${row['cpa']:.2f} | {row['roas']:.2f}x |"
        )

    lines.extend(
        [
            "",
            "## 7. Conclusiones y recomendaciones para toma de decisiones",
            "",
            f"1. **Concentrar presupuesto en `{best_objective['objective']}`:** obtiene un ROAS de **{best_objective['roas']:.2f}x** con un CPA de **${best_objective['cpa']:.2f}**, frente a **{worst_objective['roas']:.2f}x** y CPA de **${worst_objective['cpa']:.2f}** en `{worst_objective['objective']}`.",
            f"2. **Priorizar ubicaciones de mayor retorno:** `{best_placement['placement']}` lidera con ROAS de **{best_placement['roas']:.2f}x** y CTR de **{best_placement['ctr_pct']:.2f}%**.",
            f"3. **Escalar la campaña ganadora:** `{top_campaign['campaign_name']}` alcanza el mayor retorno individual (**{top_campaign['roas']:.2f}x**, {top_campaign['conversions']:,} conversiones), siendo la candidata principal para ampliar pauta en temporadas altas como `{best_month['report_month']}` (mes pico de ingresos con **${best_month['revenue']:,.2f}**).",
            "4. **Redefinir métricas de campañas de alcance:** evaluar `Reconocimiento` por costo por mil impresiones y asistencia en embudo superior, evitando compararlas directamente por ROAS inmediato con campañas de retargeting.",
        ]
    )

    markdown_output_path.parent.mkdir(parents=True, exist_ok=True)
    markdown_output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return summary
