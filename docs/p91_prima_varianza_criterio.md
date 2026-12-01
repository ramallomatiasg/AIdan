# P91 — Prima de varianza → S&P 500 (Bollerslev, Tauchen & Zhou 2009): criterio declarado ANTES de medir (30-nov-2026)

**Hipótesis:** la diferencia entre la varianza que se paga en opciones (VIX²) y la que realmente hubo mide la aversión al
riesgo del mercado; cuando es alta, el índice rinde más después ⇒ estar en SPY solo con prima alta (y en la letra el
resto) mejora el riesgo/retorno contra tener SPY siempre. Tipo **C** (información de opciones que el precio del índice no
tiene). Prior bajo-medio: el paper mide a 1 trimestre y con varianza intradía; acá es mensual y con cierres diarios.

## Datos (verificado antes de declarar: solo filas y fechas, **ningún retorno mirado**)
- `^VIX` de Yahoo, cierre diario 2-ene-1990 → 30-nov-2026 (`.cache_p91/^VIX.json`).
- SPY cierre ajustado diario de Yahoo, 29-ene-1993 → 30-nov-2026 (`.cache_p91/SPY.json`).
- Letra: FRED `DTB3` (cache de P50), último dato hacia atrás, /252 por día.
- Bajado con `tools/fetch_p90_p92_cache.py`.

## Regla (fija)
- Al cierre del último día hábil de cada mes m: VRP = (VIX/100)²/12 − Σ (log-retornos diarios de SPY de los últimos 21
  días)². Las dos son varianzas mensuales.
- Umbral = mediana de las VRP de fin de mes del **descubrimiento** (fija; la misma se usa en la reserva). Si VRP > umbral
  ⇒ mes siguiente 100% SPY; si no, 100% letra.
- **Costo:** 0,05% por cambio (pesimista 0,10%). Sharpe = media/desvío del exceso mensual sobre la letra × √12.
- **Comparación:** SPY siempre.

## Muestra
- **Descubrimiento:** meses ene-1994 → dic-2009 (la primera VRP usa dic-1993). **Reserva:** ene-2010 → oct-2026, solo si
  pasa.

## Criterios (descubrimiento; PASA = los 6)
1. Sharpe regla − Sharpe SPY > 0.
2. CI95 de esa diferencia por bootstrap en bloques de 6 meses (5000): inferior > 0.
3. Diferencia > 0 en las dos mitades cronológicas.
4. Diferencia > 0 con el costo pesimista.
5. Exceso medio de SPY sobre la letra en los meses DENTRO > en los meses FUERA (la señal separa).
6. **Control al azar:** 1000 reglas dentro cada mes con la misma probabilidad que la regla (mismo costo): Sharpe de la
   regla > percentil 95 del azar.

**Reserva:** criterios 1, 2 y 6.

## Descriptivo (no decide)
Fracción dentro, cambios por año, anual/vol/caída máx, por década, exceso dentro/fuera, y correlación de la VRP con el
retorno del mes siguiente.

## Si PASA
No se activa. Reserva y propuesta al user (un ETF, regla mensual, entra con $500).
## Si NO PASA
Cerrada la prima de varianza como señal del índice: no se prueban otros umbrales, horizontes (trimestral), VIX solo, ni
varianza con más días.
