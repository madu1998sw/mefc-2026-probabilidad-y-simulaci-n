# -*- coding: utf-8 -*-
"""Completa la plantilla Afi_Calculadora_CPS_5.xlsm:
   - Hoja CPS  : bootstrapping de la curva de probabilidad de supervivencia con los CDS de BBVA
   - Hoja Ejercicio : Mark to Model del bono BBVA XS2101349723 aplicando esa CPS
"""
import datetime as dt
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as CL
from openpyxl.drawing.image import Image as XLImage
from openpyxl.drawing.spreadsheet_drawing import OneCellAnchor, AnchorMarker
from openpyxl.drawing.xdr import XDRPositiveSize2D
from openpyxl.comments import Comment

SRC = 'orig.xlsm'
OUT = 'Afi_Calculadora_CPS_5_RESUELTO.xlsm'

AFI   = 'FF0085CA'      # azul corporativo de la plantilla
AFID  = 'FF1F4E79'      # azul oscuro para títulos
SOFT  = 'FFEAF4FB'      # fondo suave de bloques
INPUT = 'FFFFF2CC'      # celdas de input
FONT  = 'Amasis MT Pro'

thin  = Side(style='thin',   color='FFBFBFBF')
med   = Side(style='medium', color='FF000000')

def F(b=False, sz=11, color=None, italic=False):
    return Font(name=FONT, bold=b, size=sz, color=color, italic=italic)

def head(ws, ref, text, fill=AFI):
    c = ws[ref]; c.value = text
    c.font = F(True, color='FFFFFFFF'); c.fill = PatternFill('solid', fgColor=fill)
    c.alignment = Alignment('center', 'center', wrap_text=True)
    c.border = Border(left=thin, right=thin, top=thin, bottom=thin)
    return c

def lbl(ws, ref, text, b=False, it=False, color=None, sz=11, al='left'):
    c = ws[ref]; c.value = text; c.font = F(b, sz, color, it)
    c.alignment = Alignment(al, 'center'); return c

def num(ws, ref, val, fmt='0.000000', b=False, color=None, fill=None):
    c = ws[ref]; c.value = val; c.number_format = fmt; c.font = F(b, color=color)
    c.alignment = Alignment('center', 'center')
    if fill: c.fill = PatternFill('solid', fgColor=fill)
    return c

# ---------------------------------------------------------------- lambdas calibradas
LAMBDAS = [0.00461179550, 0.00990257213, 0.01864938139, 0.02739613846,
           0.02881224726, 0.02749462828, 0.02708409394, 0.02630591817]
TENORS  = [1, 3, 5, 7, 10, 15, 20, 30]

wb = openpyxl.load_workbook(SRC, keep_vba=True)
ws = wb['CPS']

DFMT  = 'mm-dd-yy'          # formato fecha corta heredado de la plantilla (localizado)
DTFMT = 'dd/mm/yyyy hh:mm'

def interp(date_ref, node_ref):
    """Interpolación log-lineal del factor de descuento (idéntica a la UDF InterPol, modo 0)."""
    return ("=EXP(LN(INDEX($C$11:$C$44,{n}))+(LN(INDEX($C$11:$C$44,{n}+1))-LN(INDEX($C$11:$C$44,{n})))"
            "*({d}-INDEX($B$11:$B$44,{n}))/(INDEX($B$11:$B$44,{n}+1)-INDEX($B$11:$B$44,{n})))"
            ).format(n=node_ref, d=date_ref)

R0, R1 = 23, 143            # fila del FV y última fila de la malla trimestral

# ======================================================= 1) vencimientos y lambdas
for i, t in enumerate(TENORS):
    r = 6 + i
    ws.cell(r, 9).value = f'=DATE(YEAR(FV)+{t},12,20)'      # I: vencimiento del tramo
    ws.cell(r, 9).number_format = DFMT
    ws.cell(r, 10).value = LAMBDAS[i]                        # J: lambda calibrada
    ws.cell(r, 10).number_format = '0.0000%'
lbl(ws, 'I5', 'Vencimiento', b=True)

# aviso de recalibración
lbl(ws, 'G17', 'Para recalibrar: macro  Calibra_CPS  (Alt+F8) → hace GoalSeek de J21:Q21 a cero cambiando λ (J6:J13).',
    it=True, color='FF808080')

# ======================================================= 2) resumen de la calibración (K5:U13)
lbl(ws, 'K4', 'RESUMEN DE LA CALIBRACIÓN — bootstrapping secuencial de λ (piecewise constant, ACT/365F)',
    b=True, color=AFID)
res = ['CDS (años)', 'Spread par (t.p.1)', 'Vencimiento', 'λ anual ACT/365F', 'Inicio tramo',
       'PS inicio tramo', 'PS vencimiento', 'Anualidad total (por 1 de spread)',
       'VA protección (por 1 nominal)', 'Spread modelo (t.p.1)', 'Error (pb)']
for j, h in enumerate(res):
    head(ws, f'{CL(11+j)}5', h)
    ws.column_dimensions[CL(11+j)].width = 15.5
for i, t in enumerate(TENORS):
    r = 6 + i
    num(ws, f'K{r}', t, '0')
    num(ws, f'L{r}', f'=H{r}', '0.0000%')
    num(ws, f'M{r}', f'=I{r}', DFMT)
    num(ws, f'N{r}', f'=J{r}', '0.0000%')
    num(ws, f'O{r}', '=FV' if i == 0 else f'=M{r-1}', DFMT)
    num(ws, f'P{r}', 1 if i == 0 else f'=Q{r-1}', '0.0000%')
    num(ws, f'Q{r}', f'=INDEX($I${R0}:$I${R1},MATCH(M{r},$G${R0}:$G${R1},0))', '0.0000%')
    num(ws, f'R{r}', f'=SUMIF($G${R0+1}:$G${R1},"<="&M{r},$AH${R0+1}:$AH${R1})', '0.000000')
    num(ws, f'S{r}', f'=SUMIF($G${R0+1}:$G${R1},"<="&M{r},$R${R0+1}:$R${R1})', '0.000000')
    num(ws, f'T{r}', f'=S{r}/R{r}', '0.0000%', b=True)
    num(ws, f'U{r}', f'=(T{r}-L{r})*10000', '0.0000', b=True, color='FF006100')

# ======================================================= 3) cabeceras fila 18/19 y valor del CDS
lbl(ws, 'I18', 'Spread par →', b=True, al='right')
lbl(ws, 'I19', 'Vencimiento →', b=True, al='right')
lbl(ws, 'I21', 'Valor CDS →', b=True, al='right')
for j in range(8):
    col = CL(10 + j)
    num(ws, f'{col}18', f'=INDEX($H$6:$H$13,{j+1})', '0.0000%')
    num(ws, f'{col}19', f'=INDEX($I$6:$I$13,{j+1})', DFMT)
    c = ws[f'{col}21']
    c.value = (f'=SUM({col}${R0+1}:{col}${R1})'
               f'-SUMIF($G${R0+1}:$G${R1},"<="&{col}$19,$R${R0+1}:$R${R1})')
    c.number_format = '0.00E+00'
    c.font = F(True, color='FF006100'); c.alignment = Alignment('center', 'center')

# ======================================================= 4) columnas auxiliares (W:AH)
aux = ['Nodo FD fin', 'Días (fin−inicio)', 'Δ ACT/360', 'Punto medio', 'Nodo FD medio',
       'FD punto medio', 'Tramo λ', 'λ del tramo', 'ΔPD (impago en el período)',
       'Anualidad prima viva', 'Anualidad devengo', 'Anualidad total']
for j, h in enumerate(aux):
    head(ws, f'{CL(23+j)}22', h, fill=AFID)
    ws.column_dimensions[CL(23+j)].width = 14.5
lbl(ws, 'W21', 'CÁLCULOS AUXILIARES DE LA MALLA TRIMESTRAL (20/03, 20/06, 20/09, 20/12 · sin ajuste de festivos)',
    b=True, color=AFID)

# ======================================================= 5) malla trimestral G:R + W:AH
for r in range(R0, R1 + 1):
    p = r - 1
    # G: fecha
    g = ws.cell(r, 7)
    if r == R0:   g.value = '=FV'
    elif r == R0 + 1: g.value = '=DATE(YEAR(FV)+1,3,20)'
    else:         g.value = f'=EDATE(G{p},3)'
    g.number_format = DFMT; g.font = F(); g.alignment = Alignment('center')
    # W: nodo de la curva €STR
    num(ws, f'W{r}', f'=MATCH(G{r},$B$11:$B$44,1)', '0')
    # H: factor de descuento
    num(ws, f'H{r}', interp(f'G{r}', f'W{r}'), '0.000000')
    if r == R0:
        num(ws, f'I{r}', 1, '0.0000%')
        continue
    num(ws, f'X{r}', f'=G{r}-G{p}', '0')
    num(ws, f'Y{r}', f'=X{r}/360', '0.000000')
    num(ws, f'Z{r}', f'=(G{p}+G{r})/2', DTFMT)
    num(ws, f'AA{r}', f'=MATCH(Z{r},$B$11:$B$44,1)', '0')
    num(ws, f'AB{r}', interp(f'Z{r}', f'AA{r}'), '0.000000')
    num(ws, f'AC{r}', f'=COUNTIF($I$6:$I$13,"<"&G{r})+1', '0')
    num(ws, f'AD{r}', f'=INDEX($J$6:$J$13,AC{r})', '0.0000%')
    # I: probabilidad de supervivencia  S(t)=S(t-1)*exp(-λ·Δ/365)
    num(ws, f'I{r}', f'=I{p}*EXP(-AD{r}*X{r}/365)', '0.0000%')
    num(ws, f'AE{r}', f'=I{p}-I{r}', '0.000000%')
    num(ws, f'AF{r}', f'=Y{r}*H{r}*I{r}', '0.000000')          # prima viva
    num(ws, f'AG{r}', f'=Y{r}/2*AB{r}*AE{r}', '0.00000000')    # devengo hasta el impago
    num(ws, f'AH{r}', f'=AF{r}+AG{r}', '0.000000')
    # J:Q  pagos de spread de cada CDS
    for j in range(8):
        col = CL(10 + j)
        num(ws, f'{col}{r}', f'=IF($G{r}<={col}$19,{col}$18*$AH{r},0)', '0.00000000')
    # R: pata de protección
    num(ws, f'R{r}', f'=(1-$H$15)*AB{r}*AE{r}', '0.00000000')

# bordes exteriores del bloque G22:R143
for r in range(22, R1 + 1):
    ws.cell(r, 7).border  = Border(left=med, right=thin, bottom=(med if r == R1 else None))
    ws.cell(r, 18).border = Border(right=med, bottom=(med if r == R1 else None))

ws.column_dimensions['V'].width = 11
ws.sheet_view.showGridLines = False

# ======================================================================================
#                         HOJA "Ejercicio" — MtM DEL BONO BBVA
# ======================================================================================
we = wb['Ejercicio']
we.sheet_view.showGridLines = False
for col, w in {'A': 3, 'B': 31, 'C': 14.5, 'D': 15, 'E': 13.5, 'F': 13.5, 'G': 13.5,
               'H': 14.5, 'I': 14.5, 'J': 12, 'K': 12, 'L': 15, 'M': 15}.items():
    we.column_dimensions[col].width = w

def interpE(date_ref, node_ref):
    return ("=EXP(LN(INDEX(CPS!$C$11:$C$44,{n}))+(LN(INDEX(CPS!$C$11:$C$44,{n}+1))"
            "-LN(INDEX(CPS!$C$11:$C$44,{n})))*({d}-INDEX(CPS!$B$11:$B$44,{n}))"
            "/(INDEX(CPS!$B$11:$B$44,{n}+1)-INDEX(CPS!$B$11:$B$44,{n})))").format(n=node_ref, d=date_ref)

def PS_formula(date_ref, tramo_ref):
    """H(t) acumulada: H(inicio del tramo) + λ_tramo · (t − inicio del tramo)/365"""
    return (f'=-LN(INDEX(CPS!$P$6:$P$13,{tramo_ref}))'
            f'+INDEX(CPS!$N$6:$N$13,{tramo_ref})*({date_ref}-INDEX(CPS!$O$6:$O$13,{tramo_ref}))/365')

def band(ref, text):
    c = we[ref]; c.value = text
    c.font = F(True, color='FFFFFFFF'); c.fill = PatternFill('solid', fgColor=AFID)
    c.alignment = Alignment('left', 'center', indent=1)

lbl(we, 'B3', 'Calcular el Mark to Model (MtM) del siguiente bono aplicando la CPS calculada en la '
              'pestaña anterior (FV = 31/12/2024).', b=True, sz=11)
lbl(we, 'B5', 'BONO BBVA — MARK TO MODEL CON LA CURVA DE PROBABILIDAD DE SUPERVIVENCIA',
    b=True, sz=14, color=AFID)
lbl(we, 'B6', 'ISIN XS2101349723 · BBVASM 0 ½ 01/14/27 · Senior Non-Preferred · EUR · cupón 0,50% anual '
              'ACT/ACT · bullet 14/01/2027 · precio por 100 de nominal.', it=True, color='FF595959')

# ------------------------------------------------- datos del bono
band('B8', 'DATOS DEL BONO'); we['C8'].fill = PatternFill('solid', fgColor=AFID)
datos = [
    ('Fecha de valoración (FV)',      '=CPS!$C$4',                     DFMT,      False),
    ('Nominal',                       100,                             '#,##0.00', True),
    ('Cupón anual (ACT/ACT)',         0.005,                           '0.000%',  True),
    ('Fecha último cupón pagado',     dt.datetime(2024, 1, 14),        DFMT,      True),
    ('Fecha próximo cupón',           dt.datetime(2025, 1, 14),        DFMT,      True),
    ('Vencimiento (bullet)',          dt.datetime(2027, 1, 14),        DFMT,      True),
    ('Recovery de referencia (senior non-preferred)', '=CPS!$H$15',    '0.00%',   False),
    ('Precio de mercado (SUCIO, dato del enunciado — contributor BGN)', 96.056, '#,##0.000', True),
    ('Cupón corrido ACT/ACT',         '=C10*C11*(C9-C12)/(C13-C12)',   '#,##0.000000', False),
    ('Precio de mercado (limpio, informativo) = sucio − corrido', '=C16-C17', '#,##0.000000', False),
]
for i, (t, v, fmt, is_in) in enumerate(datos):
    r = 9 + i
    lbl(we, f'B{r}', t)
    num(we, f'C{r}', v, fmt, fill=(INPUT if is_in else None))
lbl(we, 'B19', 'Celdas naranjas = inputs. El resto se calcula con la CPS de la hoja anterior.',
    it=True, color='FF808080')

# ------------------------------------------------- resultados
band('E8', 'RESULTADO')
for c in 'FGHI': we[f'{c}8'].fill = PatternFill('solid', fgColor=AFID)
resu = [
    ('A = VA de los flujos contractuales si se pagan', '=I27',            '#,##0.000000', False),
    ('B = VA de la recuperación del nominal al 100%',  '=L41',            '#,##0.000000', False),
    ('MtM sucio = A + Recovery × B',                   '=I9+C15*I10',     '#,##0.00000',  True),
    ('Cupón corrido',                                  '=C17',            '#,##0.000000', False),
    ('MtM limpio = MtM sucio − cupón corrido',         '=I11-I12',        '#,##0.00000',  True),
    ('Precio sin riesgo de crédito (sucio)',           '=H27',            '#,##0.000000', False),
    ('Coste del crédito (sin riesgo − MtM)',           '=I14-I11',        '#,##0.000000', False),
    ('MtM sucio − precio de mercado (dato, sucio)',    '=I11-C16',        '#,##0.000000', False),
    ('Recovery implícito R* (iguala MtM sucio al precio dado)', '=(C16-I9)/I10', '0.0000%', False),
    ('Sensibilidad: ΔR* por ±0,10 de precio',          '=0.1/I10',        '0.00%',        False),
]
for i, (t, v, fmt, big) in enumerate(resu):
    r = 9 + i
    we.merge_cells(f'E{r}:H{r}')
    lbl(we, f'E{r}', t, b=big)
    c = num(we, f'I{r}', v, fmt, b=big)
    if big:
        c.font = F(True, 12, AFID); c.fill = PatternFill('solid', fgColor=SOFT)
        c.border = Border(left=thin, right=thin, top=thin, bottom=thin)

# ------------------------------------------------- tabla 1: flujos contractuales
band('B21', '1. FLUJOS CONTRACTUALES PENDIENTES')
for c in 'CDEFGHIJKL': we[f'{c}21'].fill = PatternFill('solid', fgColor=AFID)
lbl(we, 'B22', 'Cada flujo se descuenta con el €STR y se pondera por su propia probabilidad de '
               'supervivencia. El cupón del 14/01/2025 entra completo (el corrido no se resta aquí: '
               'el resultado es un precio sucio).', it=True, color='FF595959')
h1 = ['Fecha pago', 'Cupón', 'Principal', 'Flujo total', 'FD €STR', 'PS propia',
      'VA sin crédito', 'VA con PS', 'Nodo FD', 'Tramo λ', 'H acumulada']
for j, h in enumerate(h1): head(we, f'{CL(2+j)}23', h)
for i in range(3):
    r = 24 + i
    fecha = '=$C$13' if i == 0 else (f'=DATE(YEAR(B{r-1})+1,MONTH(B{r-1}),DAY(B{r-1}))' if i == 1 else '=$C$14')
    num(we, f'B{r}', fecha, DFMT)
    num(we, f'C{r}', '=$C$10*$C$11', '#,##0.000000')
    num(we, f'D{r}', '=$C$10' if i == 2 else 0, '#,##0.000000')
    num(we, f'E{r}', f'=C{r}+D{r}', '#,##0.000000')
    num(we, f'J{r}', f'=MATCH(B{r},CPS!$B$11:$B$44,1)', '0')
    num(we, f'F{r}', interpE(f'B{r}', f'J{r}'), '0.000000')
    num(we, f'K{r}', f'=COUNTIF(CPS!$M$6:$M$13,"<"&B{r})+1', '0')
    num(we, f'L{r}', PS_formula(f'B{r}', f'K{r}'), '0.000000')
    num(we, f'G{r}', f'=EXP(-L{r})', '0.0000%')
    num(we, f'H{r}', f'=E{r}*F{r}', '#,##0.000000')
    num(we, f'I{r}', f'=H{r}*G{r}', '#,##0.000000')
lbl(we, 'B27', 'A = valor actual de los flujos si el emisor no quiebra', b=True)
num(we, 'H27', '=SUM(H24:H26)', '#,##0.000000', b=True)
num(we, 'I27', '=SUM(I24:I26)', '#,##0.000000', b=True)
for c in 'HI':
    we[f'{c}27'].fill = PatternFill('solid', fgColor=SOFT)
    we[f'{c}27'].border = Border(top=med, bottom=med)

# ------------------------------------------------- tabla 2: recuperación del nominal
band('B29', '2. RECUPERACIÓN DEL NOMINAL EN CASO DE IMPAGO')
for c in 'CDEFGHIJKLM': we[f'{c}29'].fill = PatternFill('solid', fgColor=AFID)
lbl(we, 'B30', 'Se recupera una fracción del nominal (sin cupón pendiente) en el punto medio del '
               'intervalo de impago. Se reutiliza la misma malla trimestral de la CPS y se cierra el '
               'último intervalo en el vencimiento del bono: ΔPD asigna cada impago a un único intervalo.',
    it=True, color='FF595959')
h2 = ['Inicio', 'Fin / cobro', 'Punto medio', 'Nodo FD medio', 'FD punto medio', 'Tramo λ',
      'H acumulada (fin)', 'PS inicio', 'PS fin', 'ΔPD', 'VA recuperación 100%', 'VA recuperación (R)']
for j, h in enumerate(h2): head(we, f'{CL(2+j)}31', h)
for i in range(9):
    r = 32 + i
    num(we, f'B{r}', '=$C$9' if i == 0 else f'=C{r-1}', DFMT)
    num(we, f'C{r}', '=MIN(DATE(YEAR($C$9)+1,3,20),$C$14)' if i == 0 else f'=MIN(EDATE(C{r-1},3),$C$14)', DFMT)
    num(we, f'D{r}', f'=(B{r}+C{r})/2', DTFMT)
    num(we, f'E{r}', f'=MATCH(D{r},CPS!$B$11:$B$44,1)', '0')
    num(we, f'F{r}', interpE(f'D{r}', f'E{r}'), '0.000000')
    num(we, f'G{r}', f'=COUNTIF(CPS!$M$6:$M$13,"<"&C{r})+1', '0')
    num(we, f'H{r}', PS_formula(f'C{r}', f'G{r}'), '0.000000')
    num(we, f'I{r}', 1 if i == 0 else f'=J{r-1}', '0.0000%')
    num(we, f'J{r}', f'=EXP(-H{r})', '0.0000%')
    num(we, f'K{r}', f'=I{r}-J{r}', '0.0000%')
    num(we, f'L{r}', f'=$C$10*F{r}*K{r}', '#,##0.000000')
    num(we, f'M{r}', f'=$C$15*L{r}', '#,##0.000000')
lbl(we, 'B41', 'B = valor actual de la recuperación (por 100 de nominal)', b=True)
num(we, 'L41', '=SUM(L32:L40)', '#,##0.000000', b=True)
num(we, 'M41', '=SUM(M32:M40)', '#,##0.000000', b=True)
for c in 'LM':
    we[f'{c}41'].fill = PatternFill('solid', fgColor=SOFT)
    we[f'{c}41'].border = Border(top=med, bottom=med)

# ------------------------------------------------- interpretación
band('B43', '3. INTERPRETACIÓN DE LOS RESULTADOS')
for c in 'CDEFGHIJKLM': we[f'{c}43'].fill = PatternFill('solid', fgColor=AFID)
textos = [
    '=CONCATENATE("Planteamiento: se valora el bono por dos ramas, exactamente como pide el '
    'enunciado. Rama de solvencia (tabla 1): cupones y nominal descontados con €STR y ponderados '
    'por la probabilidad de que BBVA senior non-preferred siga solvente, PS(t), tomada de la '
    'misma CPS calibrada con los CDS. Rama de impago (tabla 2): en cada intervalo, la probabilidad '
    'de default ΔPD = PS(inicio)−PS(fin) se multiplica por un recovery R y se descuenta. '
    'MtM(R) = A + R·B, con A = ",TEXT(I9,"0.00000")," (rama solvencia) y B = ",TEXT(I10,"0.000000"),'
    '" (rama impago, por unidad de recovery).")',

    '=CONCATENATE("Con el recovery de referencia en senior non-preferred (R=",TEXT(C15,"0%"),'
    '") el modelo da MtM = ",TEXT(I11,"0.00000")," sucio (",TEXT(I13,"0.00000")," limpio), '
    'frente al precio sucio dado en el enunciado (",TEXT(C16,"0.000"),", contributor BGN a '
    '31/12/2024). El modelo sobrevalora el bono en ",TEXT(I11-C16,"0.00000")," puntos: con la '
    'CPS extraída de los CDS y un recovery estándar del 40%, el bono debería cotizar más caro '
    'de lo que realmente cotiza.")',

    '=CONCATENATE("Recovery implícito: calibrando R para que MtM(R) coincida exactamente con el '
    'precio dado (",TEXT(C16,"0.000"),") sale R* = (precio−A)/B = ",TEXT(I17,"0.00%"),". Es un '
    'resultado sorprendente: muy por debajo del 40% que se suele asumir en deuda senior '
    'non-preferred, y económicamente poco creíble como recuperación real — en la práctica un '
    'acreedor senior non-preferred de un banco solvente como BBVA no recupera prácticamente '
    'nada en caso de impago.")',

    '=CONCATENATE("Por qué sale eso: R* no es una previsión de recovery, es la variable de ajuste '
    'que absorbe toda la diferencia entre dos mercados que no están perfectamente arbitrados '
    'entre sí — el de CDS single-name y el de bonos — para este emisor y este vencimiento '
    'concretos. El mercado de CDS de BBVA (curva genérica e índices) es líquido y una buena '
    'referencia de riesgo de crédito, y el bono también cotiza con liquidez razonable; pero eso '
    'no implica que ambos precios sean exactamente consistentes entre sí en este nombre y este '
    'plazo: el bono cotiza más barato (precio sucio menor, yield mayor) de lo que su propia curva '
    'de CDS justificaría con un recovery normal. Para reconciliarlos sin tocar la CPS, el modelo '
    'necesita fingir un recovery casi nulo — el síntoma matemático de una base bono-CDS negativa '
    '(bono barato frente a su CDS) en este nombre concreto.")',

    '=CONCATENATE("Candidatos a explicar la base: (i) prima de liquidez del bono frente al CDS '
    '—el CDS es más líquido y más fácil de deshacer que un bono concreto de 1.250M de emisión—; '
    '(ii) riesgo de bail-in / MREL-TLAC de la deuda senior non-preferred, que el mercado de bonos '
    'puede estar precificando de forma más exigente que la convención estándar del contrato de '
    'CDS senior; (iii) diferencias técnicas de convenio (cupón corrido, recovery estándar del CDS '
    'al 40% fijado por contrato frente al recovery de mercado real del bono, coste de financiación '
    'del bono vs. del derivado). Ninguna de las tres es observable por separado con estos datos: '
    'juntas son lo que capta el recovery implícito de ",TEXT(I17,"0.00%"),".")',

    '=CONCATENATE("Robustez del número: una variación de solo ±0,10 en el precio de mercado mueve '
    'el recovery implícito ±",TEXT(I18*100,"0.00")," puntos porcentuales (ΔR = 0,10/B, con B = ",'
    'TEXT(I10,"0.000000"),"). Con un bono a 2 años y una probabilidad de impago acumulada de solo ",'
    'TEXT(1-J40,"0.00%"),", B es pequeño y el recovery implícito es extremadamente sensible: no debe '
    'leerse como una estimación precisa, sino como el orden de magnitud del desajuste.")',

    '=CONCATENATE("Ámbito de la CPS utilizada: el bono vence el 14/01/2027, antes del vencimiento del '
    'CDS a 3 años (20/12/2027), por lo que su MtM solo depende de los dos primeros tramos de hazard '
    '(λ1 = ",TEXT(CPS!$N$6,"0.0000%")," y λ2 = ",TEXT(CPS!$N$7,"0.0000%"),"), esto es, de los CDS a '
    '1 y 3 años. Los tramos de 5 a 30 años no influyen en este bono; el recovery implícito de este '
    'ejercicio solo dice algo sobre la base bono-CDS en el tramo corto de la curva.")',

    'Conclusión: el mercado de crédito de BBVA no está perfectamente arbitrado nombre a nombre. '
    'La curva genérica de CDS y los índices son buena referencia agregada de riesgo, pero un bono '
    'concreto puede cotizar con una base significativa frente a su propio CDS single-name por '
    'liquidez, tipo de inversor, riesgo estructural (bail-in) o simple oferta y demanda de ese ISIN. '
    'El recovery implícito calculado aquí es, sobre todo, una medida de esa base, no una estimación '
    'de recuperación real en caso de impago.',
]
r = 44
for t in textos:
    we.merge_cells(f'B{r}:M{r}')
    c = we[f'B{r}']; c.value = t
    c.font = F(sz=10.5); c.alignment = Alignment('left', 'top', wrap_text=True)
    we.row_dimensions[r].height = 42
    r += 2

# ------------------------------------------------- comprobaciones
band(f'B{r}', '4. COMPROBACIONES')
for c in 'CDEFGHIJKLM': we[f'{c}{r}'].fill = PatternFill('solid', fgColor=AFID)
r += 1
checks = [
    ('Los 8 CDS valen cero con las λ calibradas (máx. |valor|)',
     '=SUMPRODUCT(MAX(ABS(CPS!$J$21:$Q$21)))', '0.00E+00', '=IF(D{r}<0.000001,"OK","REVISAR")'),
    ('Spread de modelo = spread par (máx. error en pb)',
     '=SUMPRODUCT(MAX(ABS(CPS!$U$6:$U$13)))', '0.00000000', '=IF(D{r}<0.0001,"OK","REVISAR")'),
    ('Σ ΔPD de la malla = 1 − PS(vencimiento)',
     '=SUM(K32:K40)-(1-J40)', '0.00000000', '=IF(ABS(D{r})<0.0000000001,"OK","REVISAR")'),
    ('PS del último flujo = PS al final de la malla',
     '=G26-J40', '0.00000000', '=IF(ABS(D{r})<0.0000000001,"OK","REVISAR")'),
    ('Precio acotado: A ≤ MtM ≤ A + B',
     '=I11', '#,##0.000000', '=IF(AND(D{r}>=I9,D{r}<=I9+I10),"OK","REVISAR")'),
    ('Último intervalo parcial (días hasta el vencimiento del bono)',
     '=C40-B40', '0', '=IF(AND(D{r}>0,D{r}<=92),"OK","REVISAR")'),
    ('Malla de la CPS: nº de intervalos hasta el vencimiento del bono',
     '=COUNT(K32:K40)', '0', '=IF(D{r}=9,"OK","REVISAR")'),
]
for t, v, fmt, ok in checks:
    lbl(we, f'B{r}', t)
    we.merge_cells(f'B{r}:C{r}')
    num(we, f'D{r}', v, fmt)
    c = num(we, f'E{r}', ok.format(r=r), 'General', b=True)
    c.font = F(True, color='FF006100')
    r += 1

r += 1
lbl(we, f'B{r}', 'Fuentes y convenios: CDS BBVA SLA (captura Bloomberg de la hoja CPS): trimestral, ACT/360, '
                 'recovery 40%, vencimientos 20/12 sin ajuste de festivos. Hazard rate λ constante a tramos '
                 'con base ACT/365F, calibrada secuencialmente (bootstrapping) igualando a cero el valor de '
                 'cada CDS. Descuento €STR con interpolación log-lineal de factores de descuento. Bono: '
                 'captura Bloomberg de esta hoja (cupón 0,50% anual, ACT/ACT, bullet 14/01/2027); precio '
                 'limpio 95,886 tomado como precio de mercado a FV. Cambiar el precio de mercado no exige '
                 'recalibrar la CPS; cambiar los datos de mercado del CDS sí (macro Calibra_CPS).',
    it=True, color='FF595959')
we.merge_cells(f'B{r}:M{r+2}')
for _rr in range(r, r+3): we.row_dimensions[_rr].height = 21
we[f'B{r}'].alignment = Alignment('left', 'top', wrap_text=True)

# ======================================================================================
#   Las capturas de Bloomberg se conservan: solo se reubican para no tapar los cálculos
# ======================================================================================
lbl(ws, 'AK2', 'Ficha del CDS de referencia (Bloomberg): trimestral, ACT/360, recovery 40%.',
    it=True, color='FF808080')
lbl(we, 'O4', 'Ficha del bono (Bloomberg).', it=True, color='FF808080')

# ======================================================================================
wb.calculation.calcMode = 'auto'
wb.calculation.fullCalcOnLoad = True
wb.calculation.calcCompleted = False
ws.sheet_properties.tabColor = AFI
we.sheet_properties.tabColor = AFID
wb.save(OUT)

# --- reubicación de las imágenes dentro del paquete (openpyxl conserva el drawing original)
import zipfile, shutil, re as _re
MOV = {'xl/drawings/drawing1.xml': [('<col>24</col>', '<col>36</col>'), ('<col>38</col>', '<col>50</col>')],
       'xl/drawings/drawing2.xml': [('<col>1</col>',  '<col>14</col>'), ('<col>15</col>', '<col>28</col>')]}
tmp = OUT + '.tmp'
with zipfile.ZipFile(OUT) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
    for it in zin.infolist():
        data = zin.read(it.filename)
        if it.filename in MOV:
            t = data.decode('utf-8')
            for a, b in MOV[it.filename]:
                t = t.replace(a, b, 1)
            data = t.encode('utf-8')
        zout.writestr(it, data)
shutil.move(tmp, OUT)
print('guardado:', OUT)
