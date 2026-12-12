# P119 — Reconstitución anual del Nasdaq-100 (flujo forzado con fecha fija), criterio declarado ANTES de medir (12-dic-2026)

**Hipótesis:** las altas del Nasdaq-100 se anuncian el 2do viernes de diciembre después del cierre y entran al índice
con el cierre del 3er viernes. Los fondos que replican el índice (QQQ y otros) TIENEN que comprarlas a ese cierre ⇒
la acción sube entre el anuncio y la fecha efectiva. Tipo **B** (flujo forzado). Prior bajo: el efecto de inclusión en
el S&P 500 se achicó mucho (Greenwood & Sammon 2022), pero en el Nasdaq-100 la fecha es fija y conocida.

## Datos (verificado antes de declarar: solo cobertura, **ningún precio mirado**)
- **Altas:** tabla `id="changes"` de Wikipedia "Historical components of the Nasdaq-100" (wikitext crudo), filas cuyo
  motivo dice "Annual index reconstitution". Altas con ticker: 2007-2016 = 64 · 2017-2025 = 50.
- **Precios:** Yahoo cierre ajustado diario (mismo `yahoo()` de `fetch_p102_p104_cache.py`), y QQQ. → `.cache_p119/`.
- **Supervivencia:** tickers sin precio en Yahoo (deslistadas, cambio de ticker) se CUENTAN y se reportan; no se buscan
  a mano ni se reemplazan. Si quedan menos de 25 altas con precio en un período ⇒ ese período es SIN VEREDICTO.

## Fechas (fijas)
- Fecha efectiva E = la de la tabla (el lunes posterior al 3er viernes). 3er viernes F3 = último día hábil < E.
  Anuncio = 2do viernes F2 = F3 − 7 días corridos.
- **Entrada:** cierre del primer día hábil posterior a F2 (el lunes). **Salida:** cierre de F3.
- **Retorno en exceso** = retorno de la acción − retorno de QQQ en la misma ventana. **Costo:** 0,10% por lado (0,20%
  ida y vuelta); pesimista 0,30% ida y vuelta.

## Control (fijo)
- La MISMA acción, en la misma ventana del año siguiente (mismas reglas de fecha, calendario de ese año), contra QQQ.
  Si no hay precio el año siguiente, la alta no tiene control (se cuenta).

## Muestra
- **Descubrimiento:** reconstituciones de dic-2007 a dic-2016. **Reserva:** dic-2017 a dic-2025, solo si pasa.

## Criterios (descubrimiento, todos)
1. Exceso medio neto (costo 0,20%) > 0.
2. CI95 bootstrap agrupado por AÑO (las altas del mismo año comparten la ventana): inferior > 0.
3. > 0 en las dos mitades (2007-2011 y 2012-2016).
4. Exceso medio neto con costo pesimista (0,30%) > 0.
5. Exceso medio bruto > exceso medio bruto del control, y la diferencia pareada con CI95 bootstrap por año > 0.
**Reserva:** 1, 2 y 5.

Descriptivo (no decide): el salto del anuncio (cierre de F2 → cierre del lunes, NO operable: el anuncio sale con el
mercado cerrado y el lunes abre con el gap) y la semana posterior a la inclusión (F3 → F3+5 hábiles, la reversión).

## Si PASA
No se activa nada: propuesta al user (comprar ~6 acciones 4 días al año entra con $500; se armaría el seguimiento
en papel en diciembre-2026, cuyo anuncio es el viernes 11-dic-2026 ⇒ la ventana de este año sería 14→18-dic).
## Si NO PASA
Cerrado: no se prueban otras ventanas (desde el anuncio, desde E−10), las bajas (corto), ni el S&P 500 ni otros índices.
