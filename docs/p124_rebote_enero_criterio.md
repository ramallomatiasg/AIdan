# P124 — Rebote de enero de los perdedores por venta fiscal, criterio declarado ANTES de medir (14-dic-2026)

**Hipótesis:** en diciembre los inversores de EE.UU. venden lo que perdió en el año para bajar impuestos (venta que no
es información); en enero la presión desaparece y esas acciones rebotan (Grinblatt & Moskowitz 2004, Roll 1983).
Tipo **B** (flujo forzado). Prior bajo-medio: el efecto vive sobre todo en acciones chicas, y el S&P 500 no las tiene.

## Datos (verificado antes de declarar: solo cobertura, **ningún retorno mirado**)
- **Acciones:** composición ACTUAL del S&P 500 (503 tickers bajados en P113 a `.cache_p113/`, Yahoo cierre ajustado
  desde el inicio de cada una). **Sesgo declarado:** son las que sobrevivieron hasta hoy; una perdedora de 2002 que hoy
  está en el índice se recuperó ⇒ el sesgo empuja A FAVOR de la hipótesis. Por eso el control (abajo) usa las MISMAS
  acciones, que cargan el mismo sesgo, y el criterio 5 decide.
- **Referencia:** SPY (`.cache_p113/SPY.json`). Calendario de días hábiles = días con precio de SPY.

## Reglas (fijas)
- Año Y. **Formación:** retorno desde el cierre del último hábil de Y−1 hasta el cierre del último hábil ≤ 15-dic de Y.
  Entra al ranking toda acción con precio en esas dos fechas. **Perdedoras** = decil más bajo (⌊n/10⌋ acciones).
- **Entrada:** cierre del 3er viernes de diciembre de Y (si no hay rueda, el último hábil anterior).
  **Salida:** cierre del 10mo hábil de enero de Y+1.
- **Exceso del año** = promedio simple de los retornos de las perdedoras − retorno de SPY en la misma ventana. Sin precio
  en la entrada o la salida ⇒ se excluye y se cuenta.
- **Costo:** 0,10% por lado (0,20% ida y vuelta); pesimista 0,40% ida y vuelta.
- **Unidad de muestra = el año** (todas las perdedoras de un año comparten la ventana).

## Control (fijo)
- Las MISMAS perdedoras del año Y, en 200 ventanas de igual largo (en hábiles) que arrancan en un hábil al azar del año
  Y+1 entre el 1-feb y el día en que la ventana termina antes del 30-nov (semilla 20261214). Control del año = promedio
  de los excesos de esas 200 ventanas. Diferencia del año = exceso real bruto − control.

## Muestra
- **Descubrimiento:** Y = 2000-2012 (13 años). **Reserva:** Y = 2013-2025, solo si pasa.

## Criterios (descubrimiento, todos)
1. Exceso medio neto (0,20%) > 0.
2. CI95 bootstrap sobre los años (5.000 réplicas): inferior > 0.
3. > 0 en las dos mitades (2000-2006 y 2007-2012).
4. Exceso medio neto con costo pesimista (0,40%) > 0.
5. Diferencia contra el control: media > 0 y CI95 bootstrap sobre los años con inferior > 0.
**Reserva:** 1, 2 y 5.

Descriptivo (no decide): el decil ganador en la misma ventana; la presión de venta antes de la entrada (15-dic → 3er
viernes) de las perdedoras; acciones excluidas por falta de precio.

## Si PASA
No se activa nada: propuesta al user. La ventana de este año sería del viernes 18-dic-2026 al 10mo hábil de enero-2027;
con $500 en ~10 acciones (broker sin comisión) el peor caso es la caída de un mes de acciones golpeadas (~−15%, $75).
## Si NO PASA
Cerrado: no se prueban otras ventanas (desde noviembre, hasta fin de enero), otros cortes (quintil, 5%), ni el Russell 2000.
