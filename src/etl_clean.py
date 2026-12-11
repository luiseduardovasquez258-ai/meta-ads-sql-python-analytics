"""ETL pipeline: clean raw digital ads CSV, enforce quality rules, and load into SQLite."""

import csv
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

CLEAN_COLUMNS = [
    "report_date",
    "report_month",
    "campaign_name",
    "objective",
    "placement",
    "impressions",
    "clicks",
    "spend",
    "conversions",
    "revenue",
]


@dataclass(frozen=True)
class DataQualityReport:
    """Summary of records processed, normalized, deduplicated, and rejected."""

    total_raw_rows: int
    valid_rows: int
    duplicates_removed: int
    invalid_rows_rejected: int
    date_formats_normalized: int
    currency_fields_cleaned: int


def _parse_date(raw_value: str) -> tuple[str, bool]:
    text = raw_value.strip()
    for fmt, was_non_iso in (("%Y-%m-%d", False), ("%d/%m/%Y", True)):
        try:
            parsed = datetime.strptime(text, fmt).date()
            return parsed.isoformat(), was_non_iso
        except ValueError:
            continue
    raise ValueError(f"Unsupported date format: {raw_value!r}")


def _parse_amount(raw_value: str) -> tuple[float, bool]:
    text = raw_value.strip()
    if not text:
        raise ValueError("Empty monetary field")
    had_formatting = "$" in text or "," in text
    cleaned = text.replace("$", "").replace(",", "").strip()
    return round(float(cleaned), 2), had_formatting


def _parse_int(raw_value: str) -> int:
    text = raw_value.strip().replace(",", "")
    if not text:
        raise ValueError("Empty integer field")
    return int(text)


def run_etl(
    raw_csv_path: Path,
    clean_csv_path: Path,
    db_path: Path,
    schema_sql_path: Path,
) -> DataQualityReport:
    """Clean raw CSV rows, write standardized CSV, and populate SQLite analytics DB."""
    if not raw_csv_path.exists():
        raise FileNotFoundError(f"Raw dataset not found: {raw_csv_path}")

    seen_keys: set[tuple[str, str, str, str]] = set()
    clean_rows: list[dict[str, str | int | float]] = []

    total_raw_rows = 0
    duplicates_removed = 0
    invalid_rows_rejected = 0
    date_formats_normalized = 0
    currency_fields_cleaned = 0

    with raw_csv_path.open("r", newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            total_raw_rows += 1
            try:
                iso_date, was_non_iso = _parse_date(row["date"])
                campaign_name = (row["campaign_name"] or "").strip()
                objective = (row["objective"] or "").strip()
                placement = (row["placement"] or "").strip()
                impressions = _parse_int(row["impressions"])
                clicks = _parse_int(row["clicks"])
                spend, spend_formatted = _parse_amount(row["spend"])
                conversions = _parse_int(row["conversions"])
                revenue, rev_formatted = _parse_amount(row["revenue"])

                if not campaign_name or not objective or not placement:
                    raise ValueError("Missing categorical field")
                if impressions <= 0 or clicks < 0 or clicks > impressions:
                    raise ValueError("Invalid traffic counts")
                if spend < 0 or conversions < 0 or revenue < 0:
                    raise ValueError("Negative metric value")
            except (KeyError, TypeError, ValueError):
                invalid_rows_rejected += 1
                continue

            if was_non_iso:
                date_formats_normalized += 1
            if spend_formatted:
                currency_fields_cleaned += 1
            if rev_formatted:
                currency_fields_cleaned += 1

            dedup_key = (iso_date, campaign_name, objective, placement)
            if dedup_key in seen_keys:
                duplicates_removed += 1
                continue
            seen_keys.add(dedup_key)

            clean_rows.append(
                {
                    "report_date": iso_date,
                    "report_month": iso_date[:7],
                    "campaign_name": campaign_name,
                    "objective": objective,
                    "placement": placement,
                    "impressions": impressions,
                    "clicks": clicks,
                    "spend": spend,
                    "conversions": conversions,
                    "revenue": revenue,
                }
            )

    clean_csv_path.parent.mkdir(parents=True, exist_ok=True)
    with clean_csv_path.open("w", newline="", encoding="utf-8") as out_fh:
        writer = csv.DictWriter(out_fh, fieldnames=CLEAN_COLUMNS)
        writer.writeheader()
        writer.writerows(clean_rows)

    db_path.parent.mkdir(parents=True, exist_ok=True)
    schema_sql = schema_sql_path.read_text(encoding="utf-8")
    with sqlite3.connect(db_path) as conn:
        conn.executescript(schema_sql)
        conn.executemany(
            """
            INSERT INTO ad_performance (
                report_date, report_month, campaign_name, objective, placement,
                impressions, clicks, spend, conversions, revenue
            ) VALUES (
                :report_date, :report_month, :campaign_name, :objective, :placement,
                :impressions, :clicks, :spend, :conversions, :revenue
            )
            """,
            clean_rows,
        )
        conn.commit()

    return DataQualityReport(
        total_raw_rows=total_raw_rows,
        valid_rows=len(clean_rows),
        duplicates_removed=duplicates_removed,
        invalid_rows_rejected=invalid_rows_rejected,
        date_formats_normalized=date_formats_normalized,
        currency_fields_cleaned=currency_fields_cleaned,
    )
