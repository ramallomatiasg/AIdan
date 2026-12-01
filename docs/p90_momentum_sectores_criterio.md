# P90 — Momentum de industrias con los 9 SPDR sectoriales (Moskowitz & Grinblatt 1999): criterio declarado ANTES de medir (30-nov-2026)

**Hipótesis:** la información se difunde lento entre industrias ⇒ los sectores que más subieron en los últimos 12 meses
(salteando el último) siguen rindiendo más el mes siguiente. Tipo **A-B** (premio por riesgo / flujos lentos). Prior
medio-bajo: el efecto se publicó en 1999 y se derrumba en los rebotes (2003, 2009).

## Datos (verificado antes de declarar: solo filas y fechas, **ningún retorno mirado con esta regla**)
- XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY: cierre ajustado diario de Yahoo, 22-dic-1998 → 25-nov-2026, cache
  `.cache_p86/` (el mismo de P86).
- Letra a 3 meses: FRED `DTB3` (cache de P50), último dato disponible hacia atrás, /252 por día.

## Regla (fija)
- Al cierre del último día hábil de cada mes m: momentum de cada sector = retorno del cierre de fin de m−12 al cierre de
  fin de m−1 (12-1). Se compran a peso igual (1/3) los 3 de mayor momentum para el mes siguiente; rebalanceo a 1/3 cada mes.
- **Comparación:** los 9 sectores a peso igual, rebalanceados cada mes (con el mismo costo por rotación).
- **Costo:** 0,05% × Σ|peso nuevo − peso viejo (derivado)| (pesimista 0,10%).
- Sharpe = media / desvío del exceso mensual sobre la letra × √12.

## Muestra
- **Descubrimiento:** meses ene-2000 → dic-2012 (el primer momentum usa dic-1998 → nov-1999). **Reserva:** ene-2013 →
  oct-2026, solo si pasa.

## Criterios (descubrimiento; PASA = los 5)
1. Sharpe top-3 − Sharpe 9 a peso igual > 0.
2. CI95 de esa diferencia por bootstrap en bloques de 6 meses (5000, mismos meses para las dos): inferior > 0.
3. Diferencia > 0 en las dos mitades cronológicas.
4. Diferencia > 0 con el costo pesimista.
5. Placebo: el Sharpe del top-3 supera el p95 de 1000 carteras de 3 sectores al azar cada mes (mismo costo).

**Reserva:** criterios 1 y 2.

## Descriptivo (no decide)
Anual, vol, caída máx; alfa y beta contra los 9 a peso igual; rotación media; qué sectores entran más; por año.

## Si PASA
No se activa. Reserva y propuesta al user (regla mensual con 3 ETFs, entra con $500).
## Si NO PASA
Cerrado el momentum de sectores: no se prueban otras ventanas (6-1, 3-1), otra cantidad de sectores, ni filtro de
tendencia.
