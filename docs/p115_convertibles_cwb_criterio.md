# P115 — Prima de las obligaciones convertibles (CWB), criterio declarado ANTES de medir (9-dic-2026)

**Hipótesis:** las convertibles se emiten baratas (prima de iliquidez y complejidad por la opción embebida) y muchos fondos
no pueden tenerlas ⇒ rinden más que la mezcla de acciones y bonos que replica su riesgo. Tipo **A** (premio por riesgo).
Riesgo declarado: el alfa esperado es chico y el ETF cobra 0,40%/año (ya neto en el precio ajustado).

## Datos (verificado antes de declarar: solo la descarga, **ningún retorno mirado**)
- Yahoo cierre ajustado diario (retorno total): CWB (desde 16-abr-2009), SPY, IEF → `.cache_p115/`. FRED DTB3 como letra.

## Regla (fija)
- Retornos mensuales en exceso sobre la letra. Regresión (OLS) del exceso de CWB sobre el exceso de SPY y de IEF,
  **betas estimados SOLO en descubrimiento** y congelados para la reserva. Estrategia = largo CWB, corto la mezcla
  beta_SPY·SPY + beta_IEF·IEF. **Costo:** 0,05% por mes (rebalanceo de la cobertura); pesimista 0,10%.

## Muestra
- **Descubrimiento:** retornos de may-2009 → dic-2017. **Reserva:** ene-2018 → nov-2026 (incluye 2020 y 2022), solo si pasa.

## Criterios (descubrimiento)
1. Alfa neto mensual (media del residuo + constante, menos costo) > 0. 2. CI95 bootstrap en bloques de 6 meses: inferior > 0.
3. > 0 en las dos mitades. 4. > 0 con costo pesimista. **Reserva** (con los betas de descubrimiento): 1 y 2.
Descriptivo (no decide): Sharpe de CWB solo, de SPY y de la mezcla 60/40; betas; caída máxima.

## Si PASA
No se activa: reserva y propuesta al user (con $500, cubrirse con SPY/IEF en corto no es trivial; se diría cómo).
## Si NO PASA
Cerrado: no se prueban otros ETFs de convertibles (ICVT, CVY), otras coberturas ni ventanas.
