# P92 — Momentum de países con ETFs de iShares (Asness, Moskowitz & Pedersen 2013): criterio declarado ANTES de medir (30-nov-2026)

**Hipótesis:** los índices de países que más subieron en los últimos 12 meses (salteando el último) siguen rindiendo más
el mes siguiente. Tipo **A-B** (premio por riesgo / flujos lentos). Prior bajo: P90 (sectores) acaba de fallar y el
momentum se derrumba en los rebotes; los ETFs de países además cobran ~0,5%/año (ya dentro del precio ajustado).

## Datos (verificado antes de declarar: solo filas y fechas, **ningún retorno mirado**)
- EWA, EWC, EWG, EWH, EWI, EWJ, EWL, EWN, EWP, EWQ, EWS, EWU, EWD, EWM (18-mar-1996 → 30-nov-2026) y SPY: cierre
  ajustado diario de Yahoo, `.cache_p92/` (`tools/fetch_p90_p92_cache.py`). Se usan los días comunes a los 15.
- Letra: FRED `DTB3` (cache de P50), último dato hacia atrás, /252 por día.

## Regla (fija)
- Al cierre del último día hábil de cada mes m: momentum = retorno de fin de m−12 a fin de m−1 (12-1). Se compran a peso
  igual (1/4) los 4 de mayor momentum entre los 15 para el mes siguiente; rebalanceo a 1/4 cada mes.
- **Comparación:** los 15 a peso igual, rebalanceados cada mes (mismo costo por rotación).
- **Costo:** 0,10% × Σ|peso nuevo − peso viejo (derivado)| (pesimista 0,20%).
- Sharpe = media / desvío del exceso mensual sobre la letra × √12.

## Muestra
- **Descubrimiento:** meses may-1997 → dic-2010 (el primer momentum usa fin de mar-1996 → fin de mar-1997).
  **Reserva:** ene-2011 → oct-2026, solo si pasa.

## Criterios (descubrimiento; PASA = los 5)
1. Sharpe top-4 − Sharpe 15 a peso igual > 0.
2. CI95 de esa diferencia por bootstrap en bloques de 6 meses (5000): inferior > 0.
3. Diferencia > 0 en las dos mitades cronológicas.
4. Diferencia > 0 con el costo pesimista.
5. Placebo: el Sharpe del top-4 supera el p95 de 1000 carteras de 4 países al azar cada mes (mismo costo).

**Reserva:** criterios 1 y 2.

## Descriptivo (no decide)
Anual, vol, caída máx; alfa y beta contra los 15; SPY; qué países entran más; por década.

## Si PASA
No se activa. Reserva y propuesta al user (4 ETFs, regla mensual, entra con $500).
## Si NO PASA
Cerrado el momentum de países: no se prueban otras ventanas, cantidad de países, ni ETFs emergentes.
