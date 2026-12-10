# P114 — Premio de la curva de futuros del VIX con SVXY, criterio declarado ANTES de medir (9-dic-2026)

**Hipótesis:** el que está corto volatilidad cobra el "roll" de la curva de futuros del VIX cuando está en contango
(Simon & Campasano 2014; es un seguro que venden pocos). Tipo **A** (premio por riesgo). Riesgo de cola catastrófico
declarado (5-feb-2018: el ETF perdió ~90% en un día; desde el 27-feb-2018 es −0,5x en vez de −1x, ya en el precio ajustado).

## Datos (verificado antes de declarar: solo la descarga, **ningún retorno mirado**)
- Yahoo cierre ajustado diario: SVXY (desde 4-oct-2011), ^VIX, ^VIX3M, SPY → `.cache_p114/`. FRED DTB3 como letra.

## Regla (fija) — UNA principal, para no probar dos veces
- **Principal (con filtro):** cada día, si al cierre ANTERIOR VIX3M/VIX > 1 (contango), estar en SVXY ese día; si no, en la
  letra. **Costo:** 0,05% por cada cambio (entrar o salir); pesimista 0,10%.
- Descriptivo (no decide): SVXY siempre comprado.
- Sin parámetros que elegir (el umbral 1 es la definición de contango).

## Muestra
- **Descubrimiento:** oct-2011 → dic-2018 (incluye feb-2018). **Reserva:** ene-2019 → nov-2026 (incluye 2020 y 2022), solo si pasa.

## Criterios (descubrimiento), sobre el exceso MENSUAL sobre la letra
1. Media neta > 0. 2. CI95 bootstrap en bloques de 6 meses: inferior > 0. 3. > 0 en las dos mitades. 4. > 0 con costo
pesimista. 5. Alfa neto de la regresión del exceso sobre el exceso de SPY > 0 con CI95 inferior > 0 (que no sea solo
beta de bolsa). 6. **Peor día de la estrategia > −50%** (con $500 no se puede perder casi todo en un día).
**Reserva:** 1, 2, 5 y 6. Se reportan siempre caída máxima, peor mes y peor caso en USD con $500.

## Si PASA
No se activa: reserva y propuesta al user con el peor caso en USD.
## Si NO PASA
Cerrado: no se prueban otros umbrales de contango, VIX/VIX9D, UVXY, ni medias móviles.
