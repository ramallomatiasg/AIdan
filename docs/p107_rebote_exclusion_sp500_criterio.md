# P107 — Rebote de las acciones excluidas del S&P 500 por tamaño: criterio declarado ANTES de medir (7-dic-2026)

**Hipótesis:** los fondos índice TIENEN que vender la acción en la fecha efectiva de la exclusión; el precio cae por esa
venta forzada y se recupera después. Tipo **B** (flujo forzado, no un patrón de precio). Riesgos declarados: (a) **sesgo
de supervivencia a favor**: las excluidas que después quebraron o se compraron no tienen precio en Yahoo ⇒ se reporta
cuántas faltan; (b) un ticker reutilizado por otra empresa trae precios de otra empresa ⇒ solo se aceptan series que
empiezan ≥ 260 ruedas antes de la fecha efectiva y siguen ≥ 25 ruedas después; (c) el efecto se puede haber arbitrado.

## Datos (verificado antes de declarar: solo la tabla y los motivos, **ningún retorno mirado**)
- Wikipedia "Historical components of the S&P 500" (API `parse`), 415 cambios 1976-2026 → `.cache_p107/changes.csv`.
- Evento = fila cuyo motivo contiene "market capitalization" (147; excluye compras, fusiones, quiebras, cambios de
  ticker/clase y mudanzas). Ticker = columna "Removed".
- Yahoo: cierre ajustado diario del ticker y de SPY → `.cache_p107/`.

## Regla (fija)
- Compra al cierre de la fecha efectiva (si no es rueda, la siguiente) y venta 20 ruedas después. Retorno del evento =
  r(acción) − r(SPY) en la misma ventana. Un trade por evento, peso igual.
- **Costo:** 0,10% por lado (0,20% ida y vuelta); pesimista 0,30% por lado.

## Muestra
- **Descubrimiento:** eventos con fecha efectiva 2000-01-01 → 2012-12-31. **Reserva:** 2013-01-01 → 2026-10-31
  (a 20 ruedas), solo si pasa.

## Criterios (descubrimiento)
1. Retorno medio neto por evento > 0. 2. CI95 bootstrap por evento (5000): inferior > 0. 3. > 0 en las dos mitades por
fecha. 4. > 0 con costo pesimista. 5. Media bruta > p95 de 1000 corridas de control: los mismos tickers con la ventana
de 20 ruedas empezando en un día al azar entre 260 y 20 ruedas antes de la fecha efectiva (mismo SPY). Se exige n ≥ 25
eventos con datos; si hay menos, "sin veredicto" (no es PASA). **Reserva:** 1, 2 y 5.

## Si PASA
No se activa: reserva y propuesta al user (broker sin comisión, ~10 eventos al año ⇒ poca frecuencia).
## Si NO PASA
Cerrado: no se prueban otras ventanas, las otras razones de salida ni las inclusiones.
