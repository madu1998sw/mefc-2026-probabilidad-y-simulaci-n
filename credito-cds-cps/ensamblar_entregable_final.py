# -*- coding: utf-8 -*-
"""Ensambla el entregable final:
   - CPS: la de Entrega, sin tocar (solo se le anaden columnas auxiliares AM:AP
     con los datos de calibracion de Marc, ya verificados, para alimentar el Ejercicio)
   - Ejercicio: se reconstruye igual al de Marc (misma metodologia: periodos propios
     del bono, recovery al final de cada periodo, ACT/360), pero apuntando a esas
     columnas auxiliares en vez de a una hoja CPS distinta
   - Memoria: se sustituye integramente por la de Marc
"""
import copy
import openpyxl
from openpyxl.drawing.image import Image as XLImage
from openpyxl.drawing.spreadsheet_drawing import OneCellAnchor, TwoCellAnchor, AnchorMarker
from openpyxl.drawing.xdr import XDRPositiveSize2D
from openpyxl.utils import get_column_letter as CL

SRC_ENTREGA = 'entrega.xlsm'
SRC_MARC = 'marc.xlsm'
OUT = 'Entrega_Afi_Calculadora_CPS_FINAL.xlsm'

we = openpyxl.load_workbook(SRC_ENTREGA, keep_vba=True)
wm = openpyxl.load_workbook(SRC_MARC, keep_vba=True)

cps = we['CPS']
ej_marc = wm['Ejercicio']
mem_marc = wm['Memoria']

# ============================================================================
# 1) Columnas auxiliares en CPS (AM:AP) con los datos de calibracion de Marc
# ============================================================================
lam_marc = [0.0045573806, 0.0098345665, 0.0184782614, 0.0271043751,
            0.0284670587, 0.0271439328, 0.0267144408, 0.0259251739]

cps['AL4'] = ('Datos de apoyo para la hoja "Ejercicio" — metodologia alternativa (Marc): '
              'ACT/360 en la exponencial de supervivencia, sin devengo en la pata de prima, '
              'recovery del bono al FINAL de cada periodo. No sustituye a la calibracion '
              'de arriba (J6:J13, ACT/365F): es un segundo juego de lambdas, verificado de '
              'forma independiente, que solo usa la hoja Ejercicio.')
cps['AL4'].font = copy.copy(cps['B10'].font)
cps.merge_cells('AL4:AP4')
cps['AL4'].alignment = openpyxl.styles.Alignment(wrap_text=True, vertical='top')
we['CPS'].row_dimensions[4].height = max(we['CPS'].row_dimensions[4].height or 15, 60)

headers = ['Vencimiento (Marc)', 'Lambda (Marc, ACT/360)', 'Inicio tramo (Marc)', 'H acum. inicio (Marc)']
for j, h in enumerate(headers):
    c = cps.cell(5, 39 + j, h)  # AM=39
    c.font = copy.copy(cps['G5'].font)
    c.alignment = openpyxl.styles.Alignment(horizontal='center', wrap_text=True)
    cps.column_dimensions[CL(39 + j)].width = 16

for i in range(8):
    r = 6 + i
    cps.cell(r, 39, f'=DATE(YEAR($C$4)+{[1,3,5,7,10,15,20,30][i]},MONTH($C$4),DAY($C$4))')  # AM
    cps.cell(r, 39).number_format = 'dd/mm/yyyy'
    cps.cell(r, 40, lam_marc[i])                                                             # AN
    cps.cell(r, 40).number_format = '0.0000000%'
    if i == 0:
        cps.cell(r, 41, '=$C$4')                                                             # AO
    else:
        cps.cell(r, 41, f'=AM{r-1}')
    cps.cell(r, 41).number_format = 'dd/mm/yyyy'
    if i == 0:
        cps.cell(r, 42, 0)                                                                    # AP
    else:
        cps.cell(r, 42, f'=AP{r-1}+AN{r-1}*(AM{r-1}-AO{r-1})/360')
    cps.cell(r, 42).number_format = '0.000000'

print("Columnas auxiliares AM:AP anadidas a CPS (filas 6-13).")

# ============================================================================
# 2) Reconstruir la hoja Ejercicio = la de Marc, remapeando las referencias CPS
# ============================================================================
if 'Ejercicio' in we.sheetnames:
    del we['Ejercicio']
ws = we.create_sheet('Ejercicio', index=we.sheetnames.index('CPS') + 1)

REMAP = [
    ('CPS!$I$6:$I$13', 'CPS!$AM$6:$AM$13'),
    ('CPS!$J$6:$J$13', 'CPS!$AN$6:$AN$13'),
    ('CPS!$K$6:$K$13', 'CPS!$AO$6:$AO$13'),
    ('CPS!$L$6:$L$13', 'CPS!$AP$6:$AP$13'),
]

def remap_formula(f):
    if not isinstance(f, str) or not f.startswith('='):
        return f
    for old, new in REMAP:
        f = f.replace(old, new)
    return f

max_row = ej_marc.max_row
max_col = ej_marc.max_column
for row in ej_marc.iter_rows(min_row=1, max_row=max_row, max_col=max_col):
    for c in row:
        if c.value is None and not (c.has_style):
            continue
        tc = ws.cell(c.row, c.column)
        tc.value = remap_formula(c.value)
        tc.font = copy.copy(c.font)
        tc.fill = copy.copy(c.fill)
        tc.border = copy.copy(c.border)
        tc.alignment = copy.copy(c.alignment)
        tc.number_format = c.number_format
        if c.comment:
            tc.comment = copy.copy(c.comment)

# columnas / filas / merges / vista
for k, v in ej_marc.column_dimensions.items():
    ws.column_dimensions[k].width = v.width
    ws.column_dimensions[k].hidden = v.hidden
for k, v in ej_marc.row_dimensions.items():
    ws.row_dimensions[k].height = v.height
for mc in ej_marc.merged_cells.ranges:
    ws.merge_cells(str(mc))
ws.sheet_view.showGridLines = ej_marc.sheet_view.showGridLines
ws.sheet_properties.tabColor = ej_marc.sheet_properties.tabColor

print(f"Hoja Ejercicio reconstruida: {ws.dimensions}, formulas remapeadas a CPS!AM:AP.")

# Reincrustar la imagen del bono (ficha Bloomberg)
img = XLImage('unz_marc/xl/media/image2.png')
img.anchor = TwoCellAnchor(editAs='oneCell')
img.anchor._from = AnchorMarker(col=1, colOff=63720, row=4, rowOff=38160)
img.anchor.to = AnchorMarker(col=15, colOff=466200, row=30, rowOff=146520)
ws.add_image(img)
print("Imagen del bono reincrustada.")

# ============================================================================
# 3) Sustituir la hoja Memoria por la de Marc (integra)
# ============================================================================
if 'Memoria' in we.sheetnames:
    del we['Memoria']
wmem = we.create_sheet('Memoria', index=we.sheetnames.index('Ejercicio') + 1)

max_row = mem_marc.max_row
max_col = mem_marc.max_column
for row in mem_marc.iter_rows(min_row=1, max_row=max_row, max_col=max_col):
    for c in row:
        if c.value is None and not c.has_style:
            continue
        tc = wmem.cell(c.row, c.column)
        tc.value = c.value
        tc.font = copy.copy(c.font)
        tc.fill = copy.copy(c.fill)
        tc.border = copy.copy(c.border)
        tc.alignment = copy.copy(c.alignment)
        tc.number_format = c.number_format

for k, v in mem_marc.column_dimensions.items():
    wmem.column_dimensions[k].width = v.width
for k, v in mem_marc.row_dimensions.items():
    wmem.row_dimensions[k].height = v.height
for mc in mem_marc.merged_cells.ranges:
    wmem.merge_cells(str(mc))
wmem.sheet_view.showGridLines = mem_marc.sheet_view.showGridLines
wmem.sheet_properties.tabColor = mem_marc.sheet_properties.tabColor

print(f"Hoja Memoria sustituida por la de Marc: {wmem.dimensions}.")

we.active = we.sheetnames.index('Ejercicio')
we.calculation.calcMode = 'auto'
we.calculation.fullCalcOnLoad = True
we.save(OUT)
print("\nGuardado:", OUT)
