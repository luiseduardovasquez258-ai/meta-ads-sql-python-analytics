# Reporte Ejecutivo de Rendimiento Digital (Dataset Sintético 2025)

> **Nota metodológica:** Los datos analizados provienen de un dataset sintético reproducible (`seed=42`) que simula 12 meses de campañas digitales con anomalías reales (duplicados, formatos mixtos de fecha, símbolos de moneda y registros inválidos).

## 1. Control de calidad de datos (ETL)

- Registros crudos leídos: **325**
- Registros válidos cargados en SQLite: **312**
- Duplicados exactos eliminados: **9**
- Registros inválidos descartados: **4**
- Fechas normalizadas a formato ISO (`YYYY-MM-DD`): **75**
- Campos monetarios estandarizados (`$` / comas): **95**

## 2. KPIs globales del año

| Inversión total (USD) | Ingresos atribuidos (USD) | Impresiones | Clics | Conversiones | CTR (%) | CPC (USD) | CPA (USD) | ROAS |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| $31,698.29 | $200,806.63 | 9,999,656 | 165,005 | 4,583 | 1.65% | $0.19 | $6.92 | 6.33x |

## 3. Rendimiento por objetivo de campaña

| Objetivo | Inversión (USD) | Ingresos (USD) | Clics | Conversiones | CTR (%) | CPA (USD) | ROAS |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Conversiones | $14,359.12 | $158,247.10 | 55,086 | 3,422 | 2.36% | $4.20 | 11.02x |
| Tráfico | $10,457.09 | $34,691.35 | 59,530 | 930 | 2.24% | $11.24 | 3.32x |
| Reconocimiento | $6,882.08 | $7,868.18 | 50,389 | 231 | 1.01% | $29.79 | 1.14x |

## 4. Rendimiento por ubicación

| Ubicación | Inversión (USD) | Ingresos (USD) | CTR (%) | CPC (USD) | CPA (USD) | ROAS |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Instagram Feed/Reels | $15,539.82 | $122,570.34 | 1.88% | $0.18 | $5.67 | 7.89x |
| Facebook Feed | $16,158.47 | $78,236.29 | 1.46% | $0.20 | $8.78 | 4.84x |

## 5. Evolución mensual

| Mes | Inversión (USD) | Ingresos (USD) | Clics | Conversiones | CTR (%) | CPA (USD) | ROAS |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2025-01 | $2,004.18 | $11,718.67 | 10,104 | 275 | 1.64% | $7.29 | 5.85x |
| 2025-02 | $2,068.37 | $13,825.27 | 10,597 | 309 | 1.62% | $6.69 | 6.68x |
| 2025-03 | $2,820.46 | $16,407.45 | 14,652 | 383 | 1.68% | $7.36 | 5.82x |
| 2025-04 | $2,328.71 | $14,357.06 | 11,871 | 323 | 1.65% | $7.21 | 6.17x |
| 2025-05 | $2,420.87 | $15,582.32 | 12,904 | 359 | 1.68% | $6.74 | 6.44x |
| 2025-06 | $2,945.42 | $19,478.18 | 15,523 | 450 | 1.65% | $6.55 | 6.61x |
| 2025-07 | $2,395.66 | $15,617.19 | 12,444 | 350 | 1.68% | $6.84 | 6.52x |
| 2025-08 | $2,397.99 | $15,186.37 | 12,513 | 343 | 1.64% | $6.99 | 6.33x |
| 2025-09 | $3,132.26 | $19,058.41 | 16,256 | 444 | 1.61% | $7.05 | 6.08x |
| 2025-10 | $2,596.84 | $16,440.43 | 13,559 | 375 | 1.64% | $6.92 | 6.33x |
| 2025-11 | $2,976.61 | $19,457.86 | 15,513 | 435 | 1.64% | $6.84 | 6.54x |
| 2025-12 | $3,610.92 | $23,677.42 | 19,069 | 537 | 1.66% | $6.72 | 6.56x |

## 6. Ranking de campañas por retorno (ROAS)

| Campaña | Objetivo | Ubicación | Inversión (USD) | Ingresos (USD) | Conversiones | CPA (USD) | ROAS |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| CONV_Catalogo_Retargeting | Conversiones | Instagram Feed/Reels | $7,019.56 | $102,630.82 | 2,184 | $3.21 | 14.62x |
| CONV_Prospecting_Lookalike | Conversiones | Facebook Feed | $7,339.56 | $55,616.28 | 1,238 | $5.93 | 7.58x |
| TRAF_Ofertas_Temporada | Tráfico | Facebook Feed | $5,606.53 | $19,502.32 | 508 | $11.04 | 3.48x |
| TRAF_Blog_Educativo | Tráfico | Instagram Feed/Reels | $4,850.56 | $15,189.03 | 422 | $11.49 | 3.13x |
| ALC_Branding_Lanzamiento | Reconocimiento | Instagram Feed/Reels | $3,669.70 | $4,750.49 | 136 | $26.98 | 1.29x |
| ALC_Cobertura_Regional | Reconocimiento | Facebook Feed | $3,212.38 | $3,117.69 | 95 | $33.81 | 0.97x |

## 7. Conclusiones y recomendaciones para toma de decisiones

1. **Concentrar presupuesto en `Conversiones`:** obtiene un ROAS de **11.02x** con un CPA de **$4.20**, frente a **1.14x** y CPA de **$29.79** en `Reconocimiento`.
2. **Priorizar ubicaciones de mayor retorno:** `Instagram Feed/Reels` lidera con ROAS de **7.89x** y CTR de **1.88%**.
3. **Escalar la campaña ganadora:** `CONV_Catalogo_Retargeting` alcanza el mayor retorno individual (**14.62x**, 2,184 conversiones), siendo la candidata principal para ampliar pauta en temporadas altas como `2025-12` (mes pico de ingresos con **$23,677.42**).
4. **Redefinir métricas de campañas de alcance:** evaluar `Reconocimiento` por costo por mil impresiones y asistencia en embudo superior, evitando compararlas directamente por ROAS inmediato con campañas de retargeting.
