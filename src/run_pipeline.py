"""End-to-end runner executing ETL cleaning, SQLite loading, and SQL KPI reporting."""

from pathlib import Path

from src.analyze import generate_analytics_outputs
from src.etl_clean import run_etl
from src.generate_dataset import generate_raw_csv


def run_all(project_root: Path | None = None) -> dict:
    """Execute the full pipeline from raw CSV to SQL analytics outputs."""
    root = project_root or Path(__file__).resolve().parent.parent
    raw_csv = root / "data" / "raw" / "meta_ads_2025_raw.csv"
    clean_csv = root / "data" / "processed" / "meta_ads_2025_clean.csv"
    db_path = root / "data" / "processed" / "analytics.db"
    schema_sql = root / "sql" / "schema.sql"
    queries_sql = root / "sql" / "analysis_queries.sql"
    json_out = root / "outputs" / "resumen_kpis.json"
    md_out = root / "outputs" / "reporte_ejecutivo.md"

    if not raw_csv.exists():
        generate_raw_csv(raw_csv)

    quality = run_etl(
        raw_csv_path=raw_csv,
        clean_csv_path=clean_csv,
        db_path=db_path,
        schema_sql_path=schema_sql,
    )
    summary = generate_analytics_outputs(
        db_path=db_path,
        queries_sql_path=queries_sql,
        quality_report=quality,
        json_output_path=json_out,
        markdown_output_path=md_out,
    )
    return summary


if __name__ == "__main__":
    result = run_all()
    dq = result["data_quality"]
    gk = result["global_kpis"]
    print(
        f"ETL complete: raw={dq['total_raw_rows']}, valid={dq['valid_rows']}, "
        f"dups_removed={dq['duplicates_removed']}, invalid_rejected={dq['invalid_rows_rejected']}"
    )
    print(
        f"Global KPIs: spend=${gk['total_spend']:,.2f}, revenue=${gk['total_revenue']:,.2f}, "
        f"ROAS={gk['roas']:.2f}x, CPA=${gk['cpa']:.2f}"
    )
