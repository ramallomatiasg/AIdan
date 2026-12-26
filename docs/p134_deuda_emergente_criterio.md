# P134 — Deuda soberana emergente en dólares (EMB): criterio declarado ANTES de medir (25-dic-2026)

**Hipótesis:** quien le presta en dólares a países emergentes cobra por el riesgo de default soberano, que muchos fondos no
pueden tener por mandato. Si es un premio propio, el exceso de EMB sobre la letra no se explica con bolsa (SPY), plazo (IEF)
ni crédito de empresas (HYG). Tipo **A**. **Prior bajo:** P115-P122 mostraron que casi todos los ETF de crédito son bolsa + tasas.

## Datos (verificado: solo descarga y fechas, **ningún retorno mirado**)
Yahoo, cierre ajustado diario: EMB (desde 19-dic-2007), SPY, IEF, HYG → `.cache_p134/`. Letra: FRED DTB3 (`.cache_p50/`).

## Regla (fija)
- Retornos mensuales en exceso de la letra. Regresión del exceso de EMB sobre los de SPY, IEF y HYG; **betas solo del
  descubrimiento**, congelados para la reserva. Estrategia = largo EMB menos beta por cada uno.
- **Costo:** 0,05% por mes; pesimista 0,10%.

## Muestra
Descubrimiento ene-2008 → dic-2016. Reserva ene-2017 → nov-2026, solo si pasa.

## Criterio de PASA (los 4, en el descubrimiento)
1. Alfa neto mensual > 0. 2. CI95 bootstrap en bloques de 6 meses, inferior > 0. 3. > 0 en las dos mitades. 4. Pesimista > 0.
**Reserva:** 1 y 2. Descriptivo (no decide): exceso de EMB sin cubrir, Sharpe de cada uno, peor mes, caída máxima.

## Si NO PASA
Cerrado: no se prueban PCY, VWOB, EMLC, otras coberturas ni ventanas.
