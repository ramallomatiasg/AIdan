# P111 — Carry de funding de P15 en dYdX v4, reglas congeladas: criterio declarado ANTES de medir (8-dic-2026)

**Pregunta:** el carry de P15 (spot comprado + perpetuo vendido) pasó en Binance (P15) y Hyperliquid (P21-A) y no en Bybit
(P74, +2,66%/año). ¿La MISMA regla con el funding de dYdX v4 (exchange descentralizado, otro mecanismo de funding por hora)
rinde más que la tasa libre? Si pasa y NO está pegado al de Binance, baja el riesgo de contraparte de la cartera. Tipo **A**.

## Datos (solo se verificó que el indexer responde; ningún funding ni precio mirado antes de declarar)
- Indexer público de dYdX v4, sin cuenta: `/v4/historicalFunding/{ticker}` (tasa POR HORA) y
  `/v4/candles/perpetualMarkets/{ticker}` (4 h; el open de las velas de las 00/08/16 UTC = open de la vela de 8 h). Cache
  `.cache_p111/`. La pata spot se toma del cache de Binance de P15 (`.cache_p15`, opens de 8 h). La base se mide entonces
  contra el perpetuo de dYdX.
- **Monedas:** las 10 de P15 (BTC, ETH, SOL, BNB, XRP, DOGE, ADA, AVAX, LINK, LTC) que existan en dYdX con ≥ 12 meses de
  historia; una ranura igual cada una. Si una moneda no existe en dYdX se cuenta y se excluye.
- El funding de 8 h en la marca B = suma de las tasas horarias con `effectiveAt` en (B−8 h, B] (equivale a cobrar cada hora).

## Regla (la de P15, sin cambios; simulador IMPORTADO de `tools/backtest_p15_funding.py`)
- Decisión cada 8 h; señal = funding de 8 h sumado en 7 días / 21; entrar si ≥ 0,005%, salir si < 0; spot largo + perpetuo
  corto al mismo nocional; rebalanceo ±50%; capital 2 × nocional; costo 0,38% del nocional por ida y vuelta + **0,05%
  adicional por ida y vuelta de puente/retiro** (declarado: dYdX opera con USDC en la cadena dYdX) ⇒ 0,43%.

## Muestra
- **Descubrimiento:** desde la primera marca con las tres series de cada moneda (≈ nov-2023) hasta 31-dic-2024.
  **Reserva:** 1-ene-2025 → 30-nov-2026, solo si pasa.

## Criterios (cartera de monedas disponibles, descubrimiento)
1. Rendimiento neto anualizado > tasa libre media del período. 2. CI95 bootstrap en bloques de una semana (`block_boot`,
5000, semilla 20261208): inferior > 0. 3. > 0 en las dos mitades. 4. Caída máxima < 10%. 5. ≥ 60% de las monedas con neto > 0.
**Reserva:** 1, 2 y 4. Descriptivo (no decide): correlación diaria con el carry de Binance en la misma ventana y por año
funding / base / costos.

## Si PASA
No se activa. Reserva, luego entra a `docs/cartera_de_lo_que_pasa.md` si no es ≈ Binance (correlación < 0,9).
## Si NO PASA
Cerrado: no se prueban otros umbrales ni subconjuntos de monedas.
