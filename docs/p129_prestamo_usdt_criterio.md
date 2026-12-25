# P129 — Prestar USDT en Bitfinex contra la letra: criterio declarado ANTES de medir (25-dic-2026)

**Pregunta:** prestar USDT a los que operan con margen en Bitfinex, ¿rinde más que la letra a 3 meses? Tipo **A** (premio
por riesgo). Es P80 (que pasó con dólares) en otra moneda. **Prior:** moderado para el descubrimiento (2019-22 fue bueno para
todo el préstamo cripto), bajo para la reserva.

**Lo que ya se sabe (declarado):** AIdan 2 midió el 23-dic elegir cada mes entre USD y USDT: no pasó (6,0% contra 7,4% de solo
dólares, jul-2019 a dic-2026). No es esta pregunta, pero usa los mismos datos: la reserva no está del todo sin mirar.

## Datos (solo se miró cantidad y fechas)
- Velas diarias públicas `trade:1D:fUST:a30:p2:p30` (2.927, del 21-dic-2018 al 25-dic-2026) y precio `tUSTUSD`; `fUSD` para
  comparar. Cache `.cache_p129/`. Letra: FRED `DTB3` (`.cache_p50/dtb3.json`), último dato hacia atrás.

## Cálculo
- Rendimiento del día = tasa de cierre (tope 0,3% por día, el mismo de AIdan 2: hay cierres sueltos que nadie cobra) ×
  utilización × (1 − comisión) + cambio diario del precio de USDT en dólares. Día sin vela = última tasa.
- **Base:** utilización 100%, comisión 15%. **Pesimista:** 70%, 18%, día sin vela = 0. Costo de entrada y salida: 1% por año.
- **Premio diario** (log) = rendimiento − letra/365 − 1%/365.

## Muestra
**Descubrimiento:** 1-ene-2019 → 31-dic-2022. **Reserva:** 1-ene-2023 → 24-dic-2026, solo si pasa.

## Criterio de PASA (los 5, en el descubrimiento)
1. Premio anualizado > 0.  2. CI95 bootstrap en bloques de 30 días (5000, semilla 20261225), inferior > 0.
3. > 0 en las dos mitades.  4. Pesimista > 0.  5. ≥ 60% de los meses con premio > 0.
**Reserva:** 1 y 2.

**Para proponerla como pieza** (además de pasar las dos): en la reserva, rendir más que prestar dólares o tener correlación
mensual con `fUSD` menor a 0,5. Si no, es la misma pieza con más riesgo y no se suma.

Descriptivo: por año, correlación con `fUSD`, peor desvío de USDT contra el dólar, caída máxima.

## Límites
La vela no dice cuánto de una oferta chica se presta. Que quiebre Bitfinex o Tether (mismos dueños) no está en la historia.

## Si NO PASA
Cerrado el préstamo en Bitfinex en otras monedas; sin otros plazos, topes ni utilización.
