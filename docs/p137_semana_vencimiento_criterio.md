# P137 — Semana de vencimiento de opciones en SPY (Stivers & Sun 2013): criterio declarado ANTES de medir (28-dic-2026)

**Hipótesis:** los que vendieron opciones recompran cobertura a medida que vencen ⇒ compra forzada con fecha fija. Tipo **B**.
**Prior bajo:** publicado en 2013, y P32 (vencimientos trimestrales 2020-26 en índices CFD) ya dio NO PASA. Acá son los 12 vencimientos
del año, con 33 años y SPY. El período de P32 cae entero en la reserva.

## Datos (verificado: solo descarga y fechas, **ningún retorno mirado**)
SPY de Yahoo, cierre ajustado diario desde 29-ene-1993 → `.cache_p137/`. Letra: FRED DTB3 (`.cache_p50/`).

## Regla (fija)
- V = tercer viernes del mes. Compra al cierre de la última rueda con fecha ≤ V − 7 días; venta al cierre de la última rueda con fecha ≤ V
  (si V es feriado, el jueves). El resto del tiempo, en la letra. Se mide el exceso de esa semana sobre la letra (tasa × días/360).
- **Costo:** 0,02% por lado (0,04% por mes); pesimista 0,05% por lado (0,10%).
- **Control:** la misma cuenta en otra semana del mismo mes (viernes a viernes, terminada en el 1er, 2do, 4to o 5to viernes), elegida al
  azar en cada mes; 1.000 sorteos.

## Muestra
Descubrimiento mar-1993 → dic-2009. Reserva ene-2010 → nov-2026, solo si pasa.

## Criterio de PASA (los 5, en el descubrimiento)
1. Exceso neto medio > 0. 2. CI95 bootstrap en bloques de 6 meses, inferior > 0. 3. > 0 en las dos mitades. 4. Pesimista > 0.
5. Bruto > p95 del control. **Reserva:** 1, 2 y 5.
Descriptivo: rendimiento por año, peor semana, caída máxima, media de cada semana del mes.

## Si NO PASA
Cerrado: no se prueban otras ventanas, otros índices, solo trimestrales ni solo mensuales.
