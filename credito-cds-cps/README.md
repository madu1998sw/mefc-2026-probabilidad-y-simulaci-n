# Crédito — Calculadora CPS y recovery implícito del bono BBVA

Resolución del ejercicio de la plantilla `Afi_Calculadora_CPS_5.xlsm` (MEFC 2026, módulo de Crédito).

## Enunciado

**Primera parte (5 pts):** calibrar la CPS completa de BBVA hasta el CDS a 30 años (bootstrapping
de hazard rates a partir de los 8 CDS: 1, 3, 5, 7, 10, 15, 20 y 30 años).

**Segunda parte (5 pts):** el bono BBVA XS2101349723 (senior non-preferred, cupón 0,50% anual
ACT/ACT, bullet 14/01/2027) cotiza a un **precio sucio de 96,056** a 31/12/2024 (contributor BGN
de Bloomberg). Valorarlo con dos ramas —solvencia (cupones y nominal descontados y ponderados
por la CPS) y default (probabilidad de impago entre fechas × recovery)— y calibrar el recovery
implícito que hace que el precio del modelo coincida exactamente con 96,056. Interpretar el
resultado.

## Entregable

`Afi_Calculadora_CPS_5_RESUELTO.xlsm` — la plantilla original completada, con macros, comentarios
y capturas de Bloomberg intactos.

### Hoja `CPS` — calibración de la curva de probabilidad de supervivencia

Bootstrapping secuencial de un hazard rate λ constante a tramos (ACT/365F) a partir de los 8 CDS
de BBVA, sobre malla trimestral 20/03·20/06·20/09·20/12 sin ajuste de festivos, ACT/360 y
recovery del CDS al 40%.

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

Error máximo del spread de modelo frente al spread par: < 1e-6 pb. La macro `Calibra_CPS`
(Alt+F8) recalibra las λ con GoalSeek si cambian los datos de mercado; las interpolaciones de
factores de descuento son fórmulas nativas log-lineales, así que el libro funciona sin macros.

### Hoja `Ejercicio` — recovery implícito del bono

MtM(R) = A + R·B, donde:
- **A** = VA de cupones y nominal ponderados por la probabilidad de solvencia PS(t) de la CPS
- **B** = VA de la recuperación del nominal al 100%, cobrada en el punto medio de cada intervalo
  de impago (rama de default, ΔPD = PS(inicio) − PS(fin) por intervalo)

| Concepto | Valor (por 100 de nominal) |
|---|---|
| A — VA rama de solvencia | 96,044645 |
| B — VA rama de default (por unidad de recovery) | 1,457477 |
| MtM con recovery estándar (R = 40%) | 96,62764 sucio |
| **Precio de mercado dado (sucio, 31/12/2024)** | **96,056** |
| **Recovery implícito R\*** | **0,7791%** |

## Interpretación (resumen)

Con el recovery estándar de senior non-preferred (40%) el modelo sobrevalora el bono frente al
precio de mercado dado. Para cuadrar exactamente los 96,056, el recovery implícito que hace falta
es **0,78%** — muy por debajo del 40% habitual y económicamente poco creíble como recuperación
real. No es una estimación de recovery: es la variable que absorbe la falta de arbitraje perfecto
entre el mercado de CDS single-name y el mercado de bonos para este emisor y plazo concretos
(prima de liquidez del bono frente al CDS, riesgo de bail-in/MREL de la deuda senior
non-preferred no capturado por el contrato estándar de CDS, o simple oferta y demanda del ISIN).
El resultado es además muy sensible: ±0,10 en el precio mueve R* en ±6,86 puntos porcentuales,
porque B es pequeño (bono corto, PD acumulada de solo ~1,5%).

## Reproducibilidad

- `modelo_calibracion.py` — modelo independiente en Python (bootstrapping + valoración del bono)
- `construir_excel.py` — genera el libro resuelto a partir de la plantilla
- `Afi_Calculadora_CPS_5_plantilla.xlsm` — plantilla original sin resolver

Todas las fórmulas del libro se han evaluado de forma independiente (motor de cálculo externo) y
coinciden con el modelo Python hasta el último decimal; el recovery implícito calculado
(0,7791%) coincide con la referencia disponible del ejercicio.
