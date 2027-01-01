# P152 — Carry de funding en oro (PAXG): criterio declarado ANTES de medir (1-ene-2027)

**Hipótesis:** los que compran oro apalancado pagan por la posición, y no son los mismos que compran cripto: sería otro motor con la mecánica de P15.
Tipo **A**. **Prior:** bajo a moderado; el carry de cripto quedó debajo de la letra en 2025-26.

## Datos (verificado: solo fechas y huecos, **ningún funding ni precio mirado**)
Públicos, sin cuenta, en `.cache_p152/`: spot PAXGUSDT de Binance (velas de 8 h), perpetuo PAXGUSDT de Binance (27-mar-2025 → 31-dic-2026, cobra
cada 4 h) y perpetuo PAXG de Hyperliquid (funding por hora desde el 6-abr-2025). Sin huecos. Letra: DTB3 a rendimiento.

## Regla
La de P15 sin tocar nada (`simulate` se IMPORTA): entra con funding medio de 7 días ≥ 0,005% por 8 h, sale < 0, costo 0,38% ida y vuelta, capital
2 × nocional, rebalanceo ±50%, sin posición rinde 0. Hyperliquid con el costo de P21-A (0,37%) y spot de Binance. Pesimista: el doble de costo.

## Muestra
Descubrimiento: Binance, 3-abr-2025 (primera señal posible) → 31-mar-2026. Reserva, solo si pasa: Binance abr → dic-2026 e Hyperliquid entero
(13-abr-2025 → dic-2026). Hyperliquid no es independiente: es el mismo oro en las mismas fechas.

## Criterio de PASA (los 6, en el descubrimiento, por año sobre el capital)
1. Neto − letra > 0. 2. CI95 de eso, bootstrap en bloques de 30 días, inferior > 0. 3. > 0 en las dos mitades. 4. Pesimista − letra > 0.
5. Caída máxima del neto menor a 3%. 6. Peor período de 8 h mejor que −1% del capital.
**Reserva:** 1, 2, 4 y 5 en Binance, y 1 en Hyperliquid.
Descriptivo: funding, base y costo por separado, siempre adentro, correlación mensual con el carry de BTC/ETH de P15, volumen mediano del spot.

## Límites
Un año de descubrimiento y nueve meses de reserva, con el oro en un tramo particular. Suma el riesgo del emisor de PAXG.

## Si NO PASA
Cerrado: no se prueban XAUT, plata, otros exchanges ni umbrales.
