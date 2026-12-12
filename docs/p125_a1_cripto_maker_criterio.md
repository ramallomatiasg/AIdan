# P125 — A1 (reversión a 2σ) en perpetuos de BTC/ETH con órdenes límite (maker), criterio declarado ANTES de medir (11-dic-2026)

**Hipótesis:** A1 le gana al azar en FX (Fase 3b) pero el costo se lo come. En perpetuos cripto con orden límite el costo
es ~0,015% por lado (Hyperliquid maker, nivel base) y hay muchos trades por día ⇒ si la reversión intradía tiene
información, acá es donde el costo deja de matarla. **Prior bajo, declarado:** la entrada por límite sufre selección
adversa (se llena justo cuando el precio sigue en contra). Si no pasa, se cierra la reversión intradía en todo instrumento.

## Datos (verificado antes de declarar: solo que la descarga existe, **ningún retorno mirado**)
- Velas M15 de los perpetuos BTCUSDT y ETHUSDT de Binance USDⓈ-M (data.binance.vision, archivos mensuales públicos),
  dic-2020 → nov-2026 → `.cache_p125/`. Son el proxy de precio de Hyperliquid (mismo activo, arbitrado entre sí).
- Funding: Binance cada 8 h, ya en `.cache_p15/{BTC,ETH}.json` (proxy del funding horario de HL; se suma por posición).

## Regla (fija)
- Señal = la banda de `gen_A1` (`tools/screen_generators.py`): media y desvío de 20 cierres M15. Con la media `m` y el
  desvío `s` de la última vela CERRADA `i`, se dejan dos órdenes límite para la vela `i+1`: compra en `m − 2s` y venta en
  `m + 2s` (sin mirar el futuro).
- **Llenado pesimista (cola):** la compra se llena solo si el mínimo de `i+1` queda por debajo de `m − 2s` por más de un
  tick (tick = 0,01% del precio); la venta, igual con el máximo. Precio de entrada = la banda. Si en la misma vela se
  cruzan las dos bandas, no se cuenta (ambigua).
- **Salida:** con la posición abierta, en cada vela siguiente `j` se deja un límite en la media de la vela `j−1`; se llena
  si el precio la cruza por más de un tick (salida maker a la media). Si no pasa en 32 velas (8 h), se cierra al cierre de
  la vela 32 a mercado (taker). Sin stop (como A1 en Fase 3b); se reporta el peor trade.
- Una posición por instrumento a la vez; mientras hay una abierta no se dejan órdenes de entrada.
- **Costo principal:** maker 0,015%, taker 0,045% (HL nivel base) + funding de Binance de cada corte de 8 h que cruce la
  posición (largo paga la tasa, corto la cobra). **Pesimista:** maker 0,02%, taker 0,05% (Binance VIP0) y tick de 0,02%.

## Muestra
- **Descubrimiento:** ene-2021 → dic-2023. **Reserva:** ene-2024 → nov-2026, solo si el descubrimiento pasa.

## Criterios (descubrimiento, BTC y ETH juntos, retorno neto por trade en %)
1. Media neta > 0 con n ≥ 200.
2. CI95 bootstrap en bloques por semana (trades de la misma semana van juntos): inferior > 0.
3. Media > 0 en las dos mitades (por fecha).
4. Media > 0 en BTC y en ETH por separado.
5. Mejor que el azar: media > p95 de 200 controles (mismo número de entradas por instrumento en velas al azar, dirección
   al azar, entrada maker al precio de apertura de esa vela, misma salida y costos).
6. Media > 0 con el costo pesimista.
**Reserva:** 1, 2 y 4.
Descriptivo (no decide): trades por día, % de salidas por la media, peor trade, retorno anual con USD 500 a 1x y peor
día en USD, y lo mismo con salida siempre taker.

## Si PASA
No se activa: reserva y, si pasa, propuesta al user (papel en vivo con el WebSocket de HL).
## Si NO PASA
Cerrado: no se prueban otras bandas, ventanas, horizontes, stops, otras monedas ni otros exchanges. Se cierra la
reversión intradía en todo instrumento.
