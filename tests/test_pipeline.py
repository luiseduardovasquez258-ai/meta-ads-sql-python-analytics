"""Automated tests for synthetic dataset generation, ETL data quality, and SQL KPIs."""

import csv
import json
import sqlite3
from pathlib import Path

from src.analyze import generate_analytics_outputs, load_named_queries
from src.etl_clean import run_etl
from src.generate_dataset import generate_raw_csv
from src.run_pipeline import run_all

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_dataset_generation_is_deterministic(tmp_path: Path) -> None:
    file_a = tmp_path / "a.csv"
    file_b = tmp_path / "b.csv"
    count_a = generate_raw_csv(file_a, seed=42)
    count_b = generate_raw_csv(file_b, seed=42)

    assert count_a == count_b
    assert file_a.read_text(encoding="utf-8") == file_b.read_text(encoding="utf-8")


def test_etl_cleans_duplicates_invalid_rows_and_formats(tmp_path: Path) -> None:
    raw_csv = tmp_path / "raw.csv"
    raw_csv.write_text(
        "\n".join(
            [
                "date,campaign_name,objective,placement,impressions,clicks,spend,conversions,revenue",
                "15/03/2025,Camp_A,Conversiones,Instagram Feed/Reels,10000,250,\"$1,000.00\",25,\"$2,500.00\"",
                "2025-03-15,Camp_A,Conversiones,Instagram Feed/Reels,10000,250,1000.00,25,2500.00",
                "2025-03-22,Camp_B,Tráfico,Facebook Feed,5000,-5,50.00,0,0.00",
                "bad-date,Camp_C,Reconocimiento,Facebook Feed,5000,50,25.00,0,0.00",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    clean_csv = tmp_path / "clean.csv"
    db_path = tmp_path / "analytics.db"
    report = run_etl(
        raw_csv_path=raw_csv,
        clean_csv_path=clean_csv,
        db_path=db_path,
        schema_sql_path=REPO_ROOT / "sql" / "schema.sql",
    )

    assert report.total_raw_rows == 4
    assert report.valid_rows == 1
    assert report.duplicates_removed == 1
    assert report.invalid_rows_rejected == 2
    assert report.date_formats_normalized == 1
    assert report.currency_fields_cleaned == 2

    with clean_csv.open("r", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 1
    assert rows[0]["report_date"] == "2025-03-15"
    assert float(rows[0]["spend"]) == 1000.0

    summary = generate_analytics_outputs(
        db_path=db_path,
        queries_sql_path=REPO_ROOT / "sql" / "analysis_queries.sql",
        quality_report=report,
        json_output_path=tmp_path / "resumen.json",
        markdown_output_path=tmp_path / "reporte.md",
    )
    kpis = summary["global_kpis"]
    assert kpis["ctr_pct"] == 2.5
    assert kpis["cpc"] == 4.0
    assert kpis["cpa"] == 40.0
    assert kpis["roas"] == 2.5


def test_full_pipeline_executes_all_sql_queries_and_outputs(tmp_path: Path) -> None:
    (tmp_path / "sql").mkdir()
    (tmp_path / "sql" / "schema.sql").write_text((REPO_ROOT / "sql" / "schema.sql").read_text(encoding="utf-8"), encoding="utf-8")
    (tmp_path / "sql" / "analysis_queries.sql").write_text(
        (REPO_ROOT / "sql" / "analysis_queries.sql").read_text(encoding="utf-8"), encoding="utf-8"
    )

    summary = run_all(project_root=tmp_path)
    assert summary["data_quality"]["valid_rows"] == 312
    assert summary["data_quality"]["invalid_rows_rejected"] == 4
    assert len(summary["monthly_performance"]) == 12
    assert len(summary["by_objective"]) == 3
    assert len(summary["by_placement"]) == 2
    assert len(summary["campaign_ranking"]) == 6

    with sqlite3.connect(tmp_path / "data" / "processed" / "analytics.db") as conn:
        null_count = conn.execute(
            "SELECT COUNT(*) FROM ad_performance WHERE report_date IS NULL OR spend IS NULL OR revenue IS NULL"
        ).fetchone()[0]
        assert null_count == 0

    queries = load_named_queries(tmp_path / "sql" / "analysis_queries.sql")
    assert set(queries.keys()) == {
        "global_kpis",
        "monthly_performance",
        "by_objective",
        "by_placement",
        "campaign_ranking",
    }

    assert (tmp_path / "outputs" / "reporte_ejecutivo.md").exists()
    loaded_json = json.loads((tmp_path / "outputs" / "resumen_kpis.json").read_text(encoding="utf-8"))
    assert loaded_json["global_kpis"]["total_spend"] > 0
