# -*- coding: utf-8 -*-
import openpyxl, math
from openpyxl.styles import Font, Alignment

AFI = 'FF0085CA'
FONT = 'Amasis MT Pro'

wb = openpyxl.Workbook()
ws = wb.active
ws.title = 'Memoria'
ws.sheet_view.showGridLines = False
ws.column_dimensions['B'].width = 130

def title(r, text):
    c = ws.cell(r, 2, text)
    c.font = Font(name=FONT, size=14, bold=True, color=AFI)
    c.alignment = Alignment(wrap_text=True, vertical='top')

def sub(r, text):
    c = ws.cell(r, 2, text)
    c.font = Font(name=FONT, size=11, bold=True, color=AFI)
    c.alignment = Alignment(wrap_text=True, vertical='top')

def para(r, text, size=10):
    c = ws.cell(r, 2, text)
    c.font = Font(name=FONT, size=size, bold=False)
    c.alignment = Alignment(wrap_text=True, vertical='top')

def height_for(text, width_chars=140, line_h=14.5, pad=8):
    lines = max(1, math.ceil(len(text) / width_chars))
    return lines * line_h + pad

def add_para(r, text):
    para(r, text)
    ws.row_dimensions[r].height = height_for(text)
    return r + 2

def add_sub(r, text):
    sub(r, text)
    ws.row_dimensions[r].height = 18
    return r + 2

r = 2
title(r, 'Memoria de la práctica: calibración de la CPS de BBVA y recovery implícito del bono BBVASM 0 ½ 01/14/27')
ws.row_dimensions[r].height = 36
r += 2

r = add_para(r, 'Fecha de valoración: 31/12/2024. Emisor: BBVA, tramo senior non-preferred. '
                'Curva de descuento: EUR STR a cierre de 2024. Recovery de cotización de los CDS: 40%.')

r = add_sub(r, '1. Planteamiento')
r = add_para(r, 'Partimos de la curva de descuento y de los spreads de los ocho CDS de BBVA tal '
                'como venían dados, y solo ajustamos los vencimientos de esos CDS, que estaban '
                'anclados a una fecha de valoración antigua: los recalculamos a partir de la '
                'fecha de valoración real (31/12/2024), porque de lo contrario se estarían '
                'valorando CDS ya vencidos.')
r = add_para(r, 'Usamos una rejilla trimestral de fechas construida directamente desde la fecha '
                'de valoración, evitando encadenar los trimestres uno tras otro para que no se '
                'acumule una pequeña deriva de calendario a lo largo de los treinta años.')
r = add_para(r, 'Trabajamos con el convenio ACT/360, que es el que usa el CDS y el que aparece '
                'en la pantalla de Bloomberg, aplicado tanto a la pata de primas como a la '
                'probabilidad de supervivencia; interpolamos los factores de descuento en '
                'log-lineal, y situamos el cobro de la protección al final de cada periodo, tal '
                'y como se explicó en clase.')

r = add_sub(r, '2. Calibración de la CPS')
r = add_para(r, 'Para cada CDS, el valor de mercado es la diferencia entre lo que se paga en '
                'concepto de spread y lo que se cobraría en caso de impago; esa diferencia debe '
                'ser cero porque el CDS cotiza a precio de mercado. Calibramos la intensidad de '
                'impago tramo a tramo, de menor a mayor plazo, dejando fijos los tramos ya '
                'ajustados: primero el CDS a un año, después el de tres sin tocar el anterior, y '
                'así hasta los treinta años.')
r = add_para(r, 'Las intensidades resultantes van del 0,46% al año hasta el 2,86% en el tramo de '
                'diez años, y luego se estabilizan alrededor del 2,6-2,7% en los plazos largos. '
                'Las dos primeras coinciden con las obtenidas en clase, lo que confirma que las '
                'convenciones elegidas son las correctas. La forma de la curva —subiendo con '
                'fuerza a corto y medio plazo y aplanándose después— es la típica de un emisor '
                'con buena calificación crediticia. Con esta calibración, la probabilidad de que '
                'BBVA siga solvente dentro de treinta años es del 47,7%.')

r = add_sub(r, '3. Valoración del bono')
r = add_para(r, 'El bono BBVASM 0 ½ 01/14/27 paga un cupón del 0,50% anual y vence de golpe en '
                'enero de 2027. Lo valoramos en dos partes: si BBVA sigue solvente, cada pago se '
                'descuenta y se pondera por su probabilidad de supervivencia (esta parte vale '
                '96,05); si hay impago, se recupera una fracción del nominal, calculada con la '
                'probabilidad de impago de cada periodo del propio bono (el valor de recuperar '
                'el 100% del nominal es 1,44).')
r = add_para(r, 'El precio total es una recta en función del recovery que se asuma, lo que '
                'permite despejar directamente qué recovery haría falta para igualar el precio '
                'del modelo al precio real de mercado, sin necesidad de herramientas de '
                'búsqueda de objetivo.')

r = add_sub(r, '4. Resultados')
r = add_para(r, 'Sin riesgo de crédito, el bono ya valdría 97,49 —está por debajo de la par '
                'simplemente porque su cupón es más bajo que la curva de descuento—. Con el '
                'recovery estándar del 40%, el modelo da un precio de 96,63, frente a los 96,056 '
                'a los que cotiza realmente: lo sobrevalora en 0,57 puntos. El recovery '
                'implícito que hace falta para cuadrar exactamente el precio de mercado es '
                'R* = 0,26%, prácticamente cero.')

r = add_sub(r, '5. Por qué sale un número tan bajo')
r = add_para(r, 'La lectura literal —que el mercado espera no recuperar nada si BBVA quiebra— no '
                'tiene sentido: la deuda senior non-preferred suele recuperar entre un 20% y un '
                '40% en la práctica. La lectura correcta es que el resultado no habla del '
                'recovery, sino del desajuste entre el bono y su propio CDS: el bono cotiza más '
                'barato de lo que la curva de CDS diría que debería, unos 28-29 puntos básicos '
                'de spread adicional. El recovery se convierte en la única palanca disponible '
                'para intentar absorber esa diferencia.')
r = add_para(r, 'Esa palanca funciona mal porque el bono es muy corto: a dos años, la '
                'probabilidad acumulada de impago es de apenas el 1,5%, así que la parte del '
                'precio que depende del recovery es pequeña, y hace falta llevar el recovery '
                'casi al límite de su rango para mover el precio lo que hace falta. Por eso el '
                'resultado es tan sensible: con convenciones ligeramente distintas, el mismo '
                'ejercicio da recoveries implícitos entre aproximadamente −1% y +1%. Lo robusto '
                'no es el número exacto, sino que es pequeño y la base es negativa.')

r = add_sub(r, '6. De dónde viene esa base negativa')
r = add_para(r, 'Entre las causas más habituales: el coste de financiar el bono en efectivo, que '
                'el CDS no soporta; la menor liquidez de una emisión concreta frente a un CDS '
                'que cotiza en plazos estándar; el hecho de que el bono vence justo en una zona '
                'de la curva interpolada entre dos CDS; y que el 40% de recovery del CDS es solo '
                'una convención de cotización, no un dato real.')

r = add_sub(r, '7. Conclusión')
r = add_para(r, 'La CPS calibrada reproduce correctamente los ocho CDS de BBVA. Aplicada al '
                'bono, el recovery implícito sale prácticamente nulo, y esto no debe leerse como '
                'una expectativa de recuperación, sino como la señal de que el mercado de bonos '
                'y el de CDS de BBVA no están perfectamente arbitrados entre sí para este '
                'emisor y este plazo.')

wb.save('Memoria_breve.xlsx')
print("Guardado. Filas usadas:", r)
