# Análisis de Campañas Digitales (ETL en Python + SQLite + Reporte de KPIs)

Pipeline reproducible de **limpieza de datos, carga relacional en SQLite, consultas analíticas en SQL y generación automática de reportes ejecutivos** sobre un año completo (52 semanas) de campañas digitales estilo Meta Ads.

> **Transparencia de datos:** Este repositorio utiliza un dataset **100% sintético** generado de forma determinista (`seed=42`) para demostrar buenas prácticas de calidad de datos, SQL analítico y formulación de conclusiones comerciales sin exponer información confidencial de empresas reales.

## Arquitectura del flujo

```text
data/raw/meta_ads_2025_raw.csv
        │
        ▼  src/etl_clean.py (validación de tipos, fechas mixtas, símbolos $, deduplicación)
data/processed/meta_ads_2025_clean.csv  +  data/processed/analytics.db (SQLite + sql/schema.sql)
        │
        ▼  src/analyze.py (ejecuta CTEs y KPIs desde sql/analysis_queries.sql)
outputs/resumen_kpis.json  +  outputs/reporte_ejecutivo.md
```

## Reglas de calidad de datos implementadas

1. **Normalización de fechas:** unifica formatos mixtos (`YYYY-MM-DD` y `DD/MM/YYYY`) a ISO `YYYY-MM-DD` y deriva `report_month` (`YYYY-MM`).
2. **Estandarización numérica:** limpia símbolos de moneda (`$`) y separadores de miles (`,`) antes de convertir a tipo numérico.
3. **Validación de integridad:** descarta registros con campos vacíos, fechas inválidas, impresiones `<= 0`, clics negativos o mayores que las impresiones, o montos negativos.
4. **Deduplicación:** elimina duplicados exactos por `(report_date, campaign_name, objective, placement)` y registra el conteo en el reporte de calidad.

## KPIs calculados en SQL (`sql/analysis_queries.sql`)

- **CTR (%)**: `(clicks / impressions) * 100`
- **CPC (USD)**: `spend / clicks`
- **CPA (USD)**: `spend / conversions`
- **ROAS (x)**: `revenue / spend`

Todas las consultas utilizan CTEs (`WITH`) y divisiones protegidas con `CASE WHEN ... > 0` para evitar errores por división entre cero.

## Resultados principales

Consulta el reporte generado directamente aquí: [`outputs/reporte_ejecutivo.md`](outputs/reporte_ejecutivo.md) y las métricas estructuradas en [`outputs/resumen_kpis.json`](outputs/resumen_kpis.json).

## Estructura del proyecto

```text
.
├── .github/workflows/ci.yml      # Ejecuta pipeline completo + pytest en CI
├── data/
│   ├── raw/meta_ads_2025_raw.csv # Dataset sintético crudo con anomalías controladas
│   └── processed/                # Salidas limpias y base SQLite generadas por ETL
├── outputs/
│   ├── reporte_ejecutivo.md      # Reporte Markdown con tablas y conclusiones
│   └── resumen_kpis.json         # Resumen estructurado de calidad y KPIs
├── sql/
│   ├── schema.sql                # Esquema relacional con restricciones CHECK e índices
│   └── analysis_queries.sql      # Consultas SQL ejecutadas por el analizador
├── src/
│   ├── generate_dataset.py       # Generador determinista del CSV sintético
│   ├── etl_clean.py              # Limpieza, validación, deduplicación y carga SQLite
│   ├── analyze.py                # Ejecución SQL y exportación JSON/Markdown
│   └── run_pipeline.py           # Orquestador de extremo a extremo
└── tests/
    └── test_pipeline.py          # Pruebas automatizadas con pytest
```

## Ejecución local

```bash
# 1. Regenerar dataset crudo sintético (opcional, ya incluido)
python -m src.generate_dataset

# 2. Ejecutar ETL completo, carga SQLite y generación de reportes
python -m src.run_pipeline

# 3. Ejecutar pruebas automatizadas
pip install pytest
pytest -v
```
