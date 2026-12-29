# P142 — Carry de P15 prestando además la moneda en Bitfinex: criterio declarado ANTES de medir (29-dic-2026)

**Hipótesis:** la moneda comprada del carry queda quieta; prestarla suma interés sin otra apuesta de precio. Tipo **A**.
**Prior:** bajo. Las tasas de BTC y ETH suelen ser casi cero.
**Lo que ya se sabe (declarado):** el carry de P15 se midió entero en BTC y ETH (2019-2026) y desde 2022 rinde menos que la letra ⇒ la reserva no
está sin mirar para el carry; lo nuevo es solo el interés de la moneda, que nunca se miró.

## Datos (verificado: solo descarga y fechas, **ninguna tasa mirada**)
Velas diarias públicas `trade:1D:fBTC:a30:p2:p30` y `fETH` (desde 31-jul-2016) → `.cache_p142/`. Funding y precios de Binance de P15
(`.cache_p15/`, hasta el 22-oct-2026). Letra: FRED DTB3 (`.cache_p50/`).

## Regla (fija)
- P15 sin tocar (entra con funding de 7 días ≥ 0,005%, sale con < 0, capital 2× el nocional, rebalanceo a ±50%, costo 0,38%), mitad BTC y mitad ETH.
- Mientras la posición está abierta, la moneda comprada cobra la tasa del día (tope 0,3% por día, como P80 y P129) × valor de la moneda / 3
  por cada 8 h. Día sin vela = última tasa.
- **Base:** 100% prestado, comisión 15%. **Pesimista:** 70% prestado, 18%, día sin vela = 0 y 0,20% del nocional de más por cada entrada o
  rebalanceo (llevar la moneda a otro exchange).
- **Premio** = rendimiento sobre el capital − letra. La plata sin posición rinde 0, como en P15.

## Muestra
Descubrimiento: desde que hay perpetuos de las dos monedas hasta el 31-mar-2023. Reserva: 1-abr-2023 → 22-oct-2026, solo si pasa.

## Criterio de PASA (los 5, en el descubrimiento)
1. Premio anual > 0. 2. CI95 bootstrap en bloques de 21 períodos (una semana, como P15), inferior > 0. 3. > 0 en las dos mitades. 4. Pesimista > 0.
5. **El préstamo suma ≥ 0,50% por año sobre el capital** contra P15 solo (menos no justifica sumar el riesgo de otro exchange).
**Reserva:** 1, 2 y 5.
Descriptivo: tasa media de cada moneda, P15 solo, por año, caída máxima. Control del tool: las entradas y rebalanceos reconstruidos tienen que
coincidir con los de P15 o aborta.

## Límites
La vela no dice cuánto de una oferta chica se presta. Un préstamo dura al menos 2 días: al salir, la moneda puede tardar en volver (no modelado).
La quiebra de un exchange no está en la historia.

## Si NO PASA
Cerrado: no se prueban otras monedas, plazos ni exchanges para prestar la pata comprada.
