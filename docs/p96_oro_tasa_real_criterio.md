# P96 — Oro y tasa real (FRED DFII10) → GLD: criterio declarado ANTES de medir (2-dic-2026)

**Hipótesis (Erb & Harvey 2013):** el oro no paga interés; su costo de oportunidad es la tasa real. Cuando la tasa real
viene bajando, el oro rinde más que la letra ⇒ estar en GLD solo después de 3 meses de tasa real en baja mejora el
riesgo/retorno contra tener GLD siempre. Tipo **A-C** (dato del mercado de bonos indexados, no el precio del oro).
Riesgo declarado: la relación se rompió en 2022-24 (compras de bancos centrales) y eso cae en la reserva.

## Datos (verificado antes de declarar: solo fechas y cantidad de filas, **ningún retorno mirado**)
- GLD (cierre ajustado diario de Yahoo, 18-nov-2004 → 1-dic-2026, 5543 filas, `.cache_p96/GLD.json`).
- FRED `DFII10` (TIPS a 10 años, diaria, 2-ene-2003 → 1-dic-2026, 5982 filas, `.cache_p96/DFII10.json`).
- Letra: FRED `DTB3` (cache de P50).

## Regla (fija)
- Al cierre del mes m: R(m) = último DFII10 con fecha dentro del mes m (dato del mismo día, público al cierre).
- Si R(m) < R(m−3) ⇒ mes siguiente 100% GLD; si no (≥), 100% letra.
- **Costo:** 0,05% por cambio (pesimista 0,10%). Sharpe = media/desvío del exceso mensual sobre la letra × √12.
- **Comparación:** GLD siempre.

## Muestra
- **Descubrimiento:** dic-2004 → dic-2014. **Reserva:** ene-2015 → nov-2026, solo si pasa.

## Criterios (descubrimiento; PASA = los 6, mismos que P93-P95, `evaluate` de `backtest_p93_ebp_sp500.py`)
1. Sharpe regla − Sharpe GLD > 0.
2. CI95 de esa diferencia por bootstrap en bloques de 6 meses (5000): inferior > 0.
3. Diferencia > 0 en las dos mitades cronológicas.
4. Diferencia > 0 con el costo pesimista.
5. Exceso medio de GLD sobre la letra en los meses DENTRO > en los meses FUERA.
6. **Control al azar:** 1000 reglas dentro cada mes con la misma probabilidad (mismo costo): Sharpe de la regla > p95.

**Reserva:** criterios 1, 2 y 6.

## Si PASA
No se activa. Reserva y propuesta al user (un ETF de oro, mensual, entra con $500).
## Si NO PASA
Cerrado oro-vs-tasa real: no se prueban otras ventanas (1, 6, 12 meses), nivel en vez de cambio, otros plazos de TIPS
ni el dólar como filtro.
