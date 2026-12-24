# P126 — Carry de funding de P15 en OKX, reglas congeladas: criterio declarado ANTES de medir (23-dic-2026)

**Pregunta:** ¿la regla de P15 (spot comprado + perpetuo vendido) le gana a la tasa libre con los datos de OKX, el
exchange grande que falta (Binance P15, Bybit P74, Deribit P76, Hyperliquid P21, dYdX P111 ya medidos)? Tipo **A**.
**Prior:** bajo; en Binance y Bybit el mismo período quedó debajo de la letra.

## Datos (solo se miró la cobertura y el formato, ningún valor agregado)
- Funding: archivos mensuales públicos de OKX (`/public/market-data-history`, module=3), 2022-01 → 2026-11. La API
  directa solo da ~3 meses; el listado trae además un archivo suelto de 2021-09 que NO se usa (hay hueco).
- Precios: `/market/history-candles` 4H, spot `X-USDT` y perpetuo `X-USDT-SWAP`, open de las 00/08/16 UTC.
- BTC, ETH, SOL, desde el 1-ene-2022 hasta el 30-nov-2026. Cache `.cache_p126/`. Si a una moneda le falta más del 2% de
  los cobros o de las velas ⇒ se reporta y no se rellena.

## Regla
La de P15 sin tocar nada (`simulate` se IMPORTA): entra con funding medio de 7 días ≥ 0,005%/8 h, sale < 0, costo 0,38%
ida y vuelta, capital 2 × nocional, rebalanceo ±50%, ranura vacía rinde 0. Tres ranuras iguales.

## Períodos
Descubrimiento 2022-01 → 2024-06-15 (primera mitad); reserva 2024-06-15 → 2026-11-30, solo si el descubrimiento pasa.

## Criterio de PASA (los 5, en el descubrimiento)
1. Rendimiento anual neto > tasa libre media del período (`docs/p11_policy_rates.csv`).
2. CI95 bootstrap por bloques de una semana, inferior > 0 (5000, semilla 20261223).
3. > 0 en las dos mitades.  4. Caída máxima < 10%.  5. ≥ 2 de 3 monedas > 0.
**Reserva:** 1, 2 y 5.

Descriptivo: por año, y Binance (`.cache_p15`) en la misma ventana con su correlación diaria.

## Si PASA / NO PASA
PASA en las dos: entra a `cartera_de_lo_que_pasa.md` y se propone. NO PASA: se cierra el carry de funding en exchanges
nuevos; no se cambia umbral, monedas ni costo.
