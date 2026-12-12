# P120 — Crédito privado con BDCs (BIZD), criterio declarado ANTES de medir (11-dic-2026)

**Hipótesis:** las BDC prestan a empresas medianas que no llegan al mercado de bonos y reparten ~90% de la ganancia ⇒
cobran un premio de iliquidez del crédito privado. Si es un premio propio, el exceso de BIZD sobre la letra no se explica
con bolsa (SPY) ni con bonos high yield (HYG). Tipo **A**. Riesgo declarado: es casi todo beta; el ETF cobra costos
altos (ya netos en el precio).

## Datos (verificado antes de declarar: solo la descarga, **ningún retorno mirado**)
- Yahoo cierre ajustado diario: BIZD (desde feb-2013), SPY, HYG → `.cache_p120/`. FRED DTB3 como letra (`.cache_p50`).

## Regla (fija)
- Retornos mensuales en exceso sobre la letra. Regresión OLS del exceso de BIZD sobre el exceso de SPY y de HYG;
  **betas SOLO de descubrimiento**, congelados para la reserva. Estrategia = largo BIZD, corto beta_SPY·SPY + beta_HYG·HYG.
- **Costo:** 0,05% por mes; pesimista 0,10%.

## Muestra
- **Descubrimiento:** retornos de mar-2013 → dic-2019. **Reserva:** ene-2020 → nov-2026, solo si pasa.

## Criterios (descubrimiento)
1. Alfa neto mensual > 0. 2. CI95 bootstrap en bloques de 6 meses: inferior > 0. 3. > 0 en las dos mitades.
4. > 0 con costo pesimista. **Reserva:** 1 y 2.
Descriptivo (no decide): exceso de BIZD sin cubrir, Sharpe de BIZD/HYG/SPY, peor mes y caída máxima de BIZD, peor mes
con USD 500.

## Si PASA
No se activa: reserva y propuesta al user.
## Si NO PASA
Cerrado: no se prueban BDCs sueltas, otras coberturas ni ventanas.
