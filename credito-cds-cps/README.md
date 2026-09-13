# Crédito — Entregable final: CPS BBVA y recovery implícito del bono

## `Entrega_Afi_Calculadora_CPS.xlsm` — ES EL FICHERO A ENTREGAR

Tres hojas:

- **CPS**: calibración de la curva de probabilidad de supervivencia de BBVA (bootstrapping
  de los 8 CDS, malla trimestral, ACT/365F en la exponencial de supervivencia). Sin cambios
  respecto a la versión validada anteriormente.
- **Ejercicio**: valoración del bono BBVASM 0 1/2 01/14/27 y recovery implícito, con la
  metodología de Marc (periodos propios del bono, recovery al final de cada periodo,
  ACT/360) — ver detalle abajo.
- **Memoria**: memoria de la práctica (texto de Marc), con la interpretación completa.

### Por qué la hoja Ejercicio no referencia directamente la calibración de arriba

La hoja Ejercicio de Marc usa una λ por tramo calibrada con una convención ligeramente
distinta a la de la calibración principal de esta CPS (ACT/360 en vez de ACT/365F en la
exponencial de supervivencia, sin devengo en la pata de prima, vencimientos de CDS
anclados al día de la fecha de valoración en vez de al día 20). Para no romper ni mezclar
las dos convenciones, se han añadido las columnas auxiliares **AM:AP** (filas 6-13) en la
hoja CPS, con los datos de calibración de Marc ya verificados de forma independiente
(error de calibración de cada CDS menor a 1e-8), y la hoja Ejercicio se ha reconstruido
igual que la de Marc pero apuntando a esas columnas. La calibración principal (J6:J13,
K5:U13) no se ha tocado.

### Resultado (hoja Ejercicio)

| Magnitud | Valor (por 100 de nominal) |
|---|---|
| A — VA rama de solvencia | 96,0523 |
| B — VA rama de default (recovery = 100%) | 1,4365 |
| MtM con recovery estándar (R = 40%) | 96,6268 |
| Precio de mercado (sucio, dato del enunciado) | 96,056 |
| **Recovery implícito R\*** | **0,26%** |

Coincide exactamente con la memoria (verificado con un modelo Python independiente,
reproduciendo fórmula a fórmula la metodología de Marc: 0 celdas en error, valores
idénticos hasta el último decimal).

### Nota sobre la verificación

Al evaluar este libro con una librería de terceros de recálculo de fórmulas Excel se
detectó un desajuste aparente en los CDS 2º a 8º de la calibración de Marc. Se investigó
a fondo reproduciendo las fórmulas exactas del Excel en Python desde cero: los datos por
fila de la propia herramienta (fechas, factores de descuento, PS) coinciden con Excel
hasta la fila donde se cruza el primer vencimiento de CDS, y a partir de ahí la librería dej
de actualizar el índice de tramo (un fallo conocido de ese tipo de librerías con patrones
`SUMPRODUCT(--(rango<celda))` combinados con `INDEX`). Con el modelo propio, verificado
fila a fila contra los valores reales del Excel, la calibración de Marc es correcta: los
8 CDS valen cero con error menor a 1e-8. No fue necesario corregir ninguna λ.

## Otros ficheros

- `Referencia_Marc_Afi_Calculadora_CPS.xlsm` — el fichero de Marc, sin modificar (fuente
  de la hoja Ejercicio y de la Memoria).
- `ensamblar_entregable_final.py` — script que construye el entregable final a partir del
  Excel de partida (CPS propia) y el de Marc (Ejercicio + Memoria).
- `Afi_Calculadora_CPS_5_RESUELTO.xlsm` / `modelo_calibracion.py` / `construir_excel.py` —
  versión anterior de la calculadora (con la metodología propia para el Ejercicio, ACT/365F
  + recovery en punto medio); se conserva como referencia pero **no es el entregable**.
- `Memoria_1_Paso_a_Paso.pdf` / `Memoria_2_Guia_de_Defensa.pdf` — memorias de la versión
  anterior (metodología propia, recovery implícito 0,78%); útiles como guía de conceptos,
  pero los números concretos no corresponden a la versión final (que usa la metodología
  de Marc, recovery implícito 0,26%).
