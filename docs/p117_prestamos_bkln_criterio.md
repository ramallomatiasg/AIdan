# P117 — Préstamos bancarios apalancados (BKLN), criterio declarado ANTES de medir (10-dic-2026)

**Hipótesis:** los préstamos apalancados pagan tasa flotante y son deuda senior garantizada ⇒ cobran el spread de crédito
sin riesgo de duración. Si es un premio propio, el exceso sobre la letra no se explica con bolsa (SPY) ni con plazo (IEF).
Tipo **A**. Riesgo declarado: liquidación en estrés (mar-2020, ETF diario sobre activo ilíquido); el ETF cobra ~0,65%/año
(ya neto en el precio).

## Datos (verificado antes de declarar: solo la descarga, **ningún retorno mirado**)
- Yahoo cierre ajustado diario: BKLN (desde 3-mar-2011), HYG, SPY, IEF → `.cache_p117/`. FRED DTB3 como letra.

## Regla (fija)
- Retornos mensuales en exceso sobre la letra. Regresión OLS del exceso de BKLN sobre el exceso de SPY y de IEF;
  **betas SOLO de descubrimiento**, congelados para la reserva. Estrategia = largo BKLN, corto beta_SPY·SPY + beta_IEF·IEF.
- **Costo:** 0,05% por mes; pesimista 0,10%.

## Muestra
- **Descubrimiento:** retornos de abr-2011 → dic-2018. **Reserva:** ene-2019 → nov-2026 (incluye 2020 y 2022), solo si pasa.

## Criterios (descubrimiento)
1. Alfa neto mensual > 0. 2. CI95 bootstrap en bloques de 6 meses: inferior > 0. 3. > 0 en las dos mitades.
4. > 0 con costo pesimista. **Reserva:** 1 y 2.
Descriptivo (no decide): exceso de BKLN sobre la letra sin cubrir, BKLN − HYG, Sharpe de BKLN/HYG/SPY, peor mes y caída
máxima de BKLN, peor caso con USD 500.

## Si PASA
No se activa: reserva y propuesta al user.
## Si NO PASA
Cerrado: no se prueban SRLN, otras coberturas ni ventanas.
