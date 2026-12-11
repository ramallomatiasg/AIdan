# P118 — Baja volatilidad / apuesta contra el beta con ETFs (USMV, SPLV), criterio declarado ANTES de medir (10-dic-2026)

**Hipótesis:** quien no puede apalancarse sobrepaga las acciones de beta alto ⇒ las de beta bajo rinden más de lo que su
beta predice (Frazzini & Pedersen 2014). Si es cierto, un ETF de baja volatilidad apalancado a beta 1 le gana a SPY.
Tipo **A** (restricción de financiamiento). Riesgo declarado: factor muy conocido y concurrido; puede estar arbitrado.

## Datos (verificado antes de declarar: solo la descarga, **ningún retorno mirado**)
- Yahoo cierre ajustado diario: USMV (desde 20-oct-2011), SPLV (desde 5-may-2011), SPY → `.cache_p118/`. FRED DTB3.

## Regla (fija)
- Retornos mensuales en exceso sobre la letra. Para cada ETF, beta sobre SPY por OLS **solo en descubrimiento**
  (congelado). Pata de cada ETF = exceso_ETF / beta − exceso_SPY (apalancado a beta 1, corto SPY).
- **Costo por mes y por ETF:** 0,05% (rebalanceo) + financiamiento del apalancamiento (1/beta − 1) × 1%/año sobre la letra;
  pesimista: 0,10% + (1/beta − 1) × 2%/año.
- **Principal = promedio 50/50 de las dos patas** (USMV y SPLV), meses comunes.

## Muestra
- **Descubrimiento:** retornos de nov-2011 → dic-2018. **Reserva:** ene-2019 → nov-2026 (incluye 2020 y 2022), solo si pasa.

## Criterios (descubrimiento, sobre el principal)
1. Alfa neto mensual > 0. 2. CI95 bootstrap en bloques de 6 meses: inferior > 0. 3. > 0 en las dos mitades.
4. > 0 con costo pesimista. **Reserva:** 1 y 2.
Descriptivo (no decide): betas, cada pata por separado, Sharpe de USMV/SPLV/SPY, caída máxima.

## Si PASA
No se activa: reserva y propuesta al user (con $500 el apalancamiento sería con margen del broker; se diría el peor caso).
## Si NO PASA
Cerrado: no se prueban otros ETFs de baja vol o de calidad, otros apalancamientos ni ventanas.
