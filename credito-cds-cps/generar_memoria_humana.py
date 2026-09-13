# -*- coding: utf-8 -*-
import openpyxl
from openpyxl.styles import Font, Alignment
from openpyxl.utils import get_column_letter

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
    import math
    lines = 0
    for para_ in text.split('\n'):
        lines += max(1, math.ceil(len(para_) / width_chars))
    return lines * line_h + pad

r = 2
title(r, 'Memoria de la práctica: calibración de la CPS de BBVA y recovery implícito del bono BBVASM 0 ½ 01/14/27')
ws.row_dimensions[r].height = 36
r += 2

intro = ('Fecha de valoración: 31/12/2024. Emisor: BBVA, tramo senior non-preferred. '
         'Curva de descuento: EUR STR a cierre de 2024. Recovery de cotización de los CDS: 40%.')
para(r, intro); ws.row_dimensions[r].height = height_for(intro); r += 2

sub(r, '1. Punto de partida y decisiones tomadas'); ws.row_dimensions[r].height = 18; r += 2

p1 = ('Dejamos tal cual los 34 factores de descuento de la curva EUR STR (B11:C44) y los ocho '
      'spreads de CDS (H6:H13) que trae la plantilla. Lo único que tocamos fueron tres cosas: '
      'los vencimientos de los CDS, la rejilla de fechas, y las ocho lambdas que hay que calibrar.')
para(r, p1); ws.row_dimensions[r].height = height_for(p1); r += 2

p2 = ('Vencimientos de los CDS: en la plantilla venían fijados a fechas de valoración antiguas '
      '(2022, 2024, 2026...), así que los volvimos a anclar a la fecha de valoración real con la '
      'fórmula =FECHA(AÑO($C$4)+plazo;MES($C$4);DIA($C$4)). Así, el CDS a 1 año pasa a vencer el '
      '31/12/2025 y el de 30 años el 31/12/2054. Sin este ajuste la calibración no tendría '
      'sentido: estaríamos valorando CDS que ya habrían vencido antes de la propia fecha en la '
      'que estamos valorando.')
para(r, p2); ws.row_dimensions[r].height = height_for(p2); r += 2

p3 = ('Rejilla de fechas: usamos 121 nodos trimestrales entre el 31/12/2024 y el 31/12/2054. '
      'Cada nodo se calcula directamente desde la fecha de valoración con FECHA.MES($C$4;3n), en '
      'vez de ir sumando trimestre a trimestre. Hacerlo así evita un problema de calendario: si '
      'vas encadenando +3 meses cada vez, en algún punto un mes de 30 días te desplaza la fecha '
      '(30/09/2025 + 3 meses da 30/12/2025 en vez de 31/12/2025), y ese pequeño desliz se te '
      'arrastra durante los 30 años siguientes. Con este método, todos los vencimientos de los '
      'CDS caen justo sobre un nodo de la rejilla.')
para(r, p3); ws.row_dimensions[r].height = height_for(p3); r += 2

p4 = ('Convenio de días: usamos ACT/360, que es el convenio real del CDS y el que aparece en la '
      'pantalla de Bloomberg (Day Count ACT/360, cupón trimestral). Usamos el mismo cómputo de '
      'días tanto en la pata de primas como en el exponente de la probabilidad de supervivencia, '
      'tal y como se explicó en clase. Es una decisión razonable, no la única posible: si '
      'usáramos ACT/365 en el exponente, las lambdas saldrían algo más altas (en la proporción '
      '365/360), pero el resultado final apenas cambiaría.')
para(r, p4); ws.row_dimensions[r].height = height_for(p4); r += 2

p5 = ('Interpolación de los factores de descuento: la hacemos log-lineal, es decir, lineal sobre '
      'el tipo de interés continuo. Es la forma natural de interpolar cuando lo que interpolas '
      'son factores de descuento y no tipos directamente.')
para(r, p5); ws.row_dimensions[r].height = height_for(p5); r += 2

p6 = ('Momento del impago: situamos el cobro de la protección al FINAL de cada periodo, tal y '
      'como se explicó en clase. La alternativa —situarlo en el punto medio— adelantaría el '
      'cobro y subiría un poco el valor de la protección.')
para(r, p6); ws.row_dimensions[r].height = height_for(p6); r += 2

sub(r, '2. Cómo se calibra la CPS (bootstrapping)'); ws.row_dimensions[r].height = 18; r += 2

p7 = ('Para cada uno de los 8 CDS, calculamos el valor de la pata de primas (spread del CDS × '
      'días × factor de descuento × probabilidad de supervivencia, sumado en cada periodo) y el '
      'valor de la pata de protección (factor de descuento × (1 − recovery) × la caída de '
      'probabilidad de supervivencia entre un periodo y el siguiente). El valor del CDS es la '
      'diferencia entre las dos patas, y tiene que salir cero porque el CDS cotiza exactamente '
      'al precio de mercado.')
para(r, p7); ws.row_dimensions[r].height = height_for(p7); r += 2

p8 = ('Calibramos uno a uno, en orden: primero ajustamos la lambda del tramo a 1 año hasta que '
      'el CDS a 1 año vale cero; después, sin tocar esa primera lambda, ajustamos la del tramo a '
      '3 años hasta que el CDS a 3 años vale cero; y así sucesivamente hasta llegar al CDS a 30 '
      'años. De esta forma, cuando terminamos, los 8 CDS valen cero a la vez con la misma curva. '
      'Para ganar precisión, multiplicamos el valor de cada CDS por 10.000 antes de usar Buscar '
      'objetivo.')
para(r, p8); ws.row_dimensions[r].height = height_for(p8); r += 2

p9 = ('Las lambdas que salen (intensidades de impago continuas, en base ACT/360) son: 1 año '
      '0,4557% | 3 años 0,9835% | 5 años 1,8478% | 7 años 2,7104% | 10 años 2,8467% | 15 años '
      '2,7144% | 20 años 2,6714% | 30 años 2,5925%. Las dos primeras coinciden con las que '
      'salieron en clase (0,456% y 0,983%), lo que confirma que las convenciones elegidas son '
      'las correctas.')
para(r, p9); ws.row_dimensions[r].height = height_for(p9); r += 2

p10 = ('La curva de intensidad sube con fuerza hasta el tramo de 7 a 10 años, y luego se aplana '
       'e incluso baja un poco. Esta forma es típica de la curva de crédito de un emisor con '
       'buena calificación: a corto plazo el riesgo es bajo y bien conocido, y la incertidumbre '
       'se concentra en el medio plazo. Conviene tener claro que las lambdas de los tramos '
       'largos son intensidades hacia delante (forward), no acumuladas: que bajen no quiere '
       'decir que el riesgo acumulado también baje. Con estas lambdas, la probabilidad de que '
       'BBVA siga solvente dentro de 30 años es del 47,7%.')
para(r, p10); ws.row_dimensions[r].height = height_for(p10); r += 2

sub(r, '3. Valoración del bono'); ws.row_dimensions[r].height = 18; r += 2

p11 = ('El bono es el BBVASM 0 ½ 01/14/27 (ISIN XS2101349723), deuda senior non-preferred de '
       'BBVA, con un cupón del 0,50% anual que se paga cada 14 de enero, y vence de golpe '
       '(bullet) en esa fecha. A 31/12/2024, los pagos que le quedan son: 0,50 el 14/01/2025, '
       '0,50 el 14/01/2026 y 100,50 el 14/01/2027 (el último incluye la devolución del nominal).')
para(r, p11); ws.row_dimensions[r].height = height_for(p11); r += 2

p12 = ('Rama de solvencia (A): cada uno de esos pagos se descuenta con la curva EUR STR y se '
       'multiplica por la probabilidad de que BBVA siga solvente en esa fecha, según la CPS que '
       'acabamos de calibrar. El resultado es A = 96,0523.')
para(r, p12); ws.row_dimensions[r].height = height_for(p12); r += 2

p13 = ('Rama de impago (B): usamos los propios periodos del bono, sin necesidad de una rejilla '
       'más fina. La probabilidad de que el impago ocurra dentro de cada periodo es la '
       'diferencia entre la probabilidad de supervivencia al principio y al final de ese '
       'periodo, y el cobro de la recuperación se descuenta al final del periodo. B —el valor '
       'actual de recuperar el 100% del nominal si hay impago— sale 1,4365.')
para(r, p13); ws.row_dimensions[r].height = height_for(p13); r += 2

p14 = ('El precio del bono es una recta en función del recovery: P(R) = A + R × B. Esto es una '
       'ventaja, porque permite despejar directamente qué recovery haría falta para que el '
       'precio del modelo coincida con el precio de mercado, sin tener que usar Solver ni '
       'Buscar objetivo: R* = (precio de mercado − A) / B. Comprobamos que, con ese R*, A + R*×B '
       'reproduce exactamente el 96,056 de mercado.')
para(r, p14); ws.row_dimensions[r].height = height_for(p14); r += 2

sub(r, '4. Resultados'); ws.row_dimensions[r].height = 18; r += 2

p15 = ('Sin riesgo de crédito (descontando solo con la curva EUR STR), el bono valdría 97,4891. '
       'Ya cotiza por debajo de la par antes incluso de meter el riesgo de crédito, simplemente '
       'porque el cupón del 0,50% es más bajo que la curva de descuento.')
para(r, p15); ws.row_dimensions[r].height = height_for(p15); r += 2

p16 = ('Con el recovery estándar del 40%, el modelo da un precio de 96,6268, frente a los 96,056 '
       'a los que cotiza realmente el bono en el mercado. El modelo lo está sobrevalorando en '
       '0,571 puntos.')
para(r, p16); ws.row_dimensions[r].height = height_for(p16); r += 2

p17 = ('El recovery implícito —el que hace falta para que el modelo cuadre exactamente con el '
       'precio de mercado— es R* = 0,26%. Es decir, prácticamente cero.')
para(r, p17); ws.row_dimensions[r].height = height_for(p17); r += 2

sub(r, '5. Por qué sale un número tan raro'); ws.row_dimensions[r].height = 18; r += 2

p18 = ('La primera lectura, la literal, sería pensar que el mercado está diciendo que si BBVA '
       'hiciera default en su deuda senior non-preferred no se recuperaría nada. Esa lectura hay '
       'que descartarla directamente: la deuda senior non-preferred no es capital regulatorio, '
       'está por encima de la deuda subordinada y de los AT1 en el orden de cobro, y las '
       'referencias históricas y de mercado para este tipo de deuda están entre el 20% y el 40% '
       'de recuperación. Un recovery del 0% no tiene sentido económico.')
para(r, p18); ws.row_dimensions[r].height = height_for(p18); r += 2

p19 = ('La lectura correcta es otra: este resultado no habla realmente del recovery, habla de la '
       'relación entre el bono y el CDS. Hemos calibrado la CPS usando solo datos de CDS. Cuando '
       'aplicamos esa misma curva a un bono del mismo emisor y del mismo tramo, y el precio no '
       'encaja, lo que estamos detectando es la diferencia entre el mercado de bonos y el '
       'mercado de CDS —lo que se conoce como la base bono-CDS. En este caso, el bono cotiza más '
       'barato de lo que su propio CDS diría que debería, así que la base es negativa. En '
       'magnitud, el bono necesitaría unos 28-29 puntos básicos más de spread sobre lo que marca '
       'la curva de CDS para justificar su precio de 96,056.')
para(r, p19); ws.row_dimensions[r].height = height_for(p19); r += 2

p20 = ('¿Por qué el recovery absorbe tan mal esa diferencia de 28 puntos básicos? Porque a solo '
       'dos años de vida, la probabilidad acumulada de impago de BBVA según la propia CPS es de '
       'apenas el 1,49%. Por eso B —la parte del precio que depende del recovery— vale solo 1,44 '
       'sobre 100 de nominal. Al multiplicar un recovery por un número tan pequeño, hace falta '
       'llevar R casi al límite de su rango admisible para conseguir mover el precio esos 0,571 '
       'puntos. Y la sensibilidad lo confirma: cada 0,01 de diferencia en el precio mueve el '
       'recovery implícito 0,70 puntos porcentuales. Con un bono que vence tan pronto, el '
       'recovery es, sencillamente, un parámetro muy difícil de estimar con este método.')
para(r, p20); ws.row_dimensions[r].height = height_for(p20); r += 2

p21 = ('Esa misma sensibilidad explica por qué compañeros que usaron convenciones ligeramente '
       'distintas (ACT/365 en el exponente, vencimientos de CDS en las fechas estándar del 20 de '
       'diciembre, recovery cobrado en el punto medio del periodo en vez de al final) obtuvieron '
       'recoveries implícitos entre aproximadamente −1,2% y +0,8%. En realidad todos esos '
       'resultados dicen lo mismo: el recovery implícito es, a efectos prácticos, indistinguible '
       'de cero, con una base negativa de unos 29 puntos básicos. Que el signo salga positivo o '
       'negativo depende de detalles de calendario, no de que haya más o menos riesgo real. Lo '
       'robusto de la conclusión es el signo y el tamaño de la base, no el decimal exacto de R*.')
para(r, p21); ws.row_dimensions[r].height = height_for(p21); r += 2

sub(r, '6. De dónde puede venir esa base negativa'); ws.row_dimensions[r].height = 18; r += 2

p22 = ('Coste de financiación. Comprar el bono de verdad exige desembolsar el dinero del '
       'principal y financiarlo; entrar en un CDS, en cambio, apenas consume caja. Si el coste '
       'de financiación real del inversor está por encima del tipo libre de riesgo —que casi '
       'siempre lo está—, el bono tiene que ofrecer algo de spread extra solo para compensar '
       'eso. Este ha sido, de hecho, el factor dominante en el mercado desde 2008.')
para(r, p22); ws.row_dimensions[r].height = height_for(p22); r += 2

p23 = ('Prima de liquidez. El bono es una emisión concreta, con un volumen limitado y poca '
       'profundidad de mercado. El CDS de BBVA, en cambio, cotiza en plazos estándar y con '
       'creadores de mercado activos detrás. Esa mayor facilidad para entrar y salir del CDS '
       'también se paga.')
para(r, p23); ws.row_dimensions[r].height = height_for(p23); r += 2

p24 = ('Desajuste de plazos. Los CDS cotizan a 1, 3, 5, 7, 10, 15, 20 y 30 años. El bono vence a '
       'poco más de dos años, justo en la zona interpolada entre el CDS a 1 año y el de 3 años, '
       'donde la curva depende más de la hipótesis de que la intensidad es constante dentro del '
       'tramo que de un precio de mercado real en ese punto exacto.')
para(r, p24); ws.row_dimensions[r].height = height_for(p24); r += 2

p25 = ('La convención de recovery del CDS. Hemos calibrado la CPS asumiendo un recovery del 40% '
       'en los CDS. Ese 40% es solo una convención de cotización, no algo vinculante: la '
       'recuperación real la fija la subasta ISDA el día del impago. Si cambiáramos esa '
       'convención, cambiarían las lambdas y, con ellas, el recovery implícito del bono. El R* '
       'que hemos obtenido está, por tanto, condicionado a esa hipótesis, no es una medición '
       'independiente.')
para(r, p25); ws.row_dimensions[r].height = height_for(p25); r += 2

p26 = ('Simplificaciones propias del modelo. Usar los periodos del propio bono en vez de una '
       'rejilla trimestral, cobrar el recovery al final del periodo, no ajustar por días '
       'hábiles, y tomar el precio sucio de un único contribuidor de mercado. Cada una de estas '
       'decisiones puede desplazar el resultado unas décimas de punto porcentual en el recovery '
       'implícito, que es justamente del mismo orden de magnitud que el propio resultado.')
para(r, p26); ws.row_dimensions[r].height = height_for(p26); r += 2

sub(r, '7. Conclusión'); ws.row_dimensions[r].height = 18; r += 2

p27 = ('La CPS calibrada valora correctamente los ocho CDS de BBVA senior non-preferred, con un '
       'error máximo por debajo de 0,0002 puntos básicos. Aplicada al bono BBVASM 0 ½ 01/14/27, '
       'con el recovery estándar del 40% da un precio de 96,6268 frente a un mercado de 96,056, '
       'y el recovery que iguala modelo y mercado es del 0,26% — esencialmente cero.')
para(r, p27); ws.row_dimensions[r].height = height_for(p27); r += 2

p28 = ('Ese número no hay que leerlo como una expectativa real de recuperación. Es la señal de '
       'que el mercado de bonos y el de CDS de BBVA no están perfectamente arbitrados entre sí: '
       'el bono cotiza más barato que su propio CDS, con una base negativa de unos 29 puntos '
       'básicos. El modelo intenta absorber esa diferencia a través del único parámetro que le '
       'hemos dejado libre, el recovery, y como la probabilidad de impago a dos años es mínima, '
       'ese parámetro se satura contra cero. Un recovery implícito pegado a cero —o incluso '
       'ligeramente negativo— es, en este ejercicio, una señal informativa sobre la base '
       'bono-CDS, no un fallo de la calibración.')
para(r, p28, size=10); ws.row_dimensions[r].height = height_for(p28); r += 1

wb.save('Memoria_humana.xlsx')
print("Guardado. Filas usadas:", r)
