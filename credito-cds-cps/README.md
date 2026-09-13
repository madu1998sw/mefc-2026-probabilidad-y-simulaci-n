# Crédito — Calculadora CPS y MtM del bono BBVA

Resolución del ejercicio de la plantilla `Afi_Calculadora_CPS_5.xlsm` (MEFC 2026, módulo de Crédito).

## Entregable

`Afi_Calculadora_CPS_5_RESUELTO.xlsm` — la plantilla original completada, con macros y capturas
de Bloomberg intactas.

### Hoja `CPS` — calibración de la curva de probabilidad de supervivencia

Bootstrapping secuencial de un *hazard rate* λ constante a tramos (ACT/365F) a partir de los
8 CDS de BBVA (1, 3, 5, 7, 10, 15, 20 y 30 años), sobre malla trimestral 20/03 · 20/06 · 20/09 ·
20/12 sin ajuste de festivos, ACT/360 y recovery del 40%.

- Pata de primas = Σ Δ·FD(t)·PS(t) + Σ (Δ/2)·FD(punto medio)·ΔPD (devengo hasta el impago)
- Pata de protección = (1−R)·Σ FD(punto medio)·ΔPD
- λ de cada tramo se resuelve haciendo cero el valor del CDS correspondiente (fila 21)

| CDS | Vencimiento | λ anual (ACT/365F) | PS al vencimiento |
|---|---|---|---|
| 1Y | 20/12/2025 | 0,4612% | 99,5537% |
| 3Y | 20/12/2027 | 0,9903% | 97,6014% |
| 5Y | 20/12/2029 | 1,8649% | 94,0233% |
| 7Y | 20/12/2031 | 2,7396% | 89,0101% |
| 10Y | 20/12/2034 | 2,8812% | 81,6331% |
| 15Y | 20/12/2039 | 2,7495% | 71,1426% |
| 20Y | 20/12/2044 | 2,7084% | 62,1230% |
| 30Y | 20/12/2054 | 2,6306% | 47,7469% |

Error máximo del spread de modelo frente al spread par: < 1e-6 pb.

La macro `Calibra_CPS` (Alt+F8) recalibra las λ con GoalSeek si se cambian los datos de mercado.
Las interpolaciones de factores de descuento son fórmulas nativas (log-lineales, equivalentes a
la UDF `InterPol`), por lo que el libro funciona aunque se abra sin habilitar macros.

### Hoja `Ejercicio` — Mark to Model del bono

Bono BBVA XS2101349723, 0,50% anual ACT/ACT, bullet 14/01/2027, FV 31/12/2024.

MtM = A + R·B, donde A = VA de los flujos ponderados por supervivencia y B = VA de la
recuperación del nominal al 100% (cobro en el punto medio del intervalo de impago).

| Concepto | Valor (por 100 de nominal) |
|---|---|
| A — VA de los flujos si se pagan | 96,044645 |
| B — VA de la recuperación al 100% | 1,457477 |
| **MtM sucio (R = 40%)** | **96,62764** |
| MtM limpio | 96,14676 |
| Precio sin riesgo de crédito | 97,48905 |
| Coste del crédito | 0,86142 |
| Recovery implícito al precio de mercado | 22,11% |

## Reproducibilidad

- `modelo_calibracion.py` — modelo independiente en Python (bootstrapping + valoración del bono)
- `construir_excel.py` — genera el libro resuelto a partir de la plantilla
- `Afi_Calculadora_CPS_5_plantilla.xlsm` — plantilla original sin resolver

Todas las fórmulas del libro se han evaluado de forma independiente y coinciden con el modelo
Python hasta el último decimal.
