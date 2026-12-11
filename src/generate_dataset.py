"""Generate a reproducible 12-month synthetic digital ads CSV with realistic data anomalies."""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

RAW_COLUMNS = [
    "date",
    "campaign_name",
    "objective",
    "placement",
    "impressions",
    "clicks",
    "spend",
    "conversions",
    "revenue",
]

CAMPAIGNS = [
    {
        "name": "CONV_Catalogo_Retargeting",
        "objective": "Conversiones",
        "placement": "Instagram Feed/Reels",
        "base_impr": 18000,
        "ctr": 0.029,
        "cpc": 0.24,
        "cvr": 0.075,
        "aov": 46.0,
    },
    {
        "name": "CONV_Prospecting_Lookalike",
        "objective": "Conversiones",
        "placement": "Facebook Feed",
        "base_impr": 24000,
        "ctr": 0.019,
        "cpc": 0.28,
        "cvr": 0.048,
        "aov": 44.0,
    },
    {
        "name": "TRAF_Blog_Educativo",
        "objective": "Tráfico",
        "placement": "Instagram Feed/Reels",
        "base_impr": 22000,
        "ctr": 0.025,
        "cpc": 0.16,
        "cvr": 0.015,
        "aov": 35.0,
    },
    {
        "name": "TRAF_Ofertas_Temporada",
        "objective": "Tráfico",
        "placement": "Facebook Feed",
        "base_impr": 26000,
        "ctr": 0.020,
        "cpc": 0.19,
        "cvr": 0.018,
        "aov": 38.0,
    },
    {
        "name": "ALC_Branding_Lanzamiento",
        "objective": "Reconocimiento",
        "placement": "Instagram Feed/Reels",
        "base_impr": 42000,
        "ctr": 0.011,
        "cpc": 0.14,
        "cvr": 0.006,
        "aov": 34.0,
    },
    {
        "name": "ALC_Cobertura_Regional",
        "objective": "Reconocimiento",
        "placement": "Facebook Feed",
        "base_impr": 48000,
        "ctr": 0.009,
        "cpc": 0.13,
        "cvr": 0.005,
        "aov": 32.0,
    },
]

SEASONALITY = {
    1: 0.85,
    2: 0.90,
    3: 0.95,
    4: 0.98,
    5: 1.05,
    6: 1.02,
    7: 1.00,
    8: 1.04,
    9: 1.08,
    10: 1.12,
    11: 1.32,
    12: 1.28,
}


def generate_raw_csv(output_path: Path, seed: int = 42) -> int:
    """Create synthetic raw CSV containing clean rows plus controlled dirty/duplicate rows."""
    rng = random.Random(seed)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    rows: list[list[str]] = []
    start = date(2025, 1, 6)
    for week in range(52):
        current_date = start + timedelta(days=week * 7)
        season = SEASONALITY[current_date.month]

        for camp in CAMPAIGNS:
            impressions = int(camp["base_impr"] * season * rng.uniform(0.90, 1.12))
            clicks = max(1, int(impressions * camp["ctr"] * rng.uniform(0.88, 1.14)))
            spend = round(clicks * camp["cpc"] * rng.uniform(0.92, 1.10), 2)
            conversions = max(0, int(clicks * camp["cvr"] * rng.uniform(0.82, 1.20)))
            revenue = round(conversions * camp["aov"] * rng.uniform(0.90, 1.15), 2)

            # Mix ISO and DD/MM/YYYY date formats as seen in manual exports
            date_str = (
                current_date.strftime("%d/%m/%Y")
                if rng.random() < 0.25
                else current_date.isoformat()
            )
            # Mix currency formatting on some spend/revenue fields
            spend_str = f"${spend:,.2f}" if rng.random() < 0.20 else f"{spend:.2f}"
            rev_str = f"${revenue:,.2f}" if rng.random() < 0.15 else f"{revenue:.2f}"

            row = [
                date_str,
                camp["name"],
                camp["objective"],
                camp["placement"],
                str(impressions),
                str(clicks),
                spend_str,
                str(conversions),
                rev_str,
            ]
            rows.append(row)

            # Inject ~3% exact duplicates
            if rng.random() < 0.03:
                rows.append(list(row))

    # Inject controlled invalid records to exercise ETL validation
    rows.append(["2025-04-14", "CONV_Catalogo_Retargeting", "Conversiones", "Instagram Feed/Reels", "15000", "-12", "45.00", "2", "90.00"])
    rows.append(["2025-07-21", "TRAF_Blog_Educativo", "Tráfico", "Instagram Feed/Reels", "18000", "320", "", "4", "140.00"])
    rows.append(["2025-10-13", "ALC_Cobertura_Regional", "Reconocimiento", "Facebook Feed", "0", "10", "15.00", "0", "-5.00"])
    rows.append(["fecha-invalida", "CONV_Prospecting_Lookalike", "Conversiones", "Facebook Feed", "20000", "210", "55.00", "8", "340.00"])

    with output_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(RAW_COLUMNS)
        writer.writerows(rows)

    return len(rows)


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent
    raw_file = project_root / "data" / "raw" / "meta_ads_2025_raw.csv"
    total_rows = generate_raw_csv(raw_file)
    print(f"Generated {total_rows} raw rows in {raw_file}")
