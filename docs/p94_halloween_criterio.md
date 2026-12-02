# P94 — Efecto Halloween en el S&P 500 (Bouman & Jacobsen 2002): criterio declarado ANTES de medir (1-dic-2026)

**Hipótesis:** el índice rinde más de noviembre a abril que de mayo a octubre ⇒ estar en el S&P 500 nov-abr y en la letra
may-oct mejora el riesgo/retorno contra tener el índice siempre, y no es solo "estar menos tiempo en el mercado". Tipo
**B** (calendario / flujos). Regla sin parámetros. Documentado en 36 de 37 países (Jacobsen & Zhang 2018).

## Datos (verificado antes de declarar: solo fechas y cantidad de filas, **ningún retorno mirado**)
- VFINX (cierre ajustado diario de Yahoo, 2-ene-1980 → 25-nov-2026, `.cache_p94/VFINX.json`, copia del de P89).
- Letra: FRED `DTB3` (cache de P50).

## Regla (fija)
- Retorno del mes m = cierre del último día hábil de m sobre el de m−1.
- Meses de **noviembre a abril**: 100% VFINX; **mayo a octubre**: 100% letra. 2 cambios por año.
- **Costo:** 0,05% por cambio (pesimista 0,10%). Sharpe = media/desvío del exceso mensual sobre la letra × √12.
- **Comparación:** VFINX siempre.

## Muestra
- **Descubrimiento:** ene-1981 → dic-2002. **Reserva:** ene-2003 → oct-2026, solo si pasa.

## Criterios (descubrimiento; PASA = los 6)
1. Sharpe regla − Sharpe VFINX > 0.
2. CI95 de esa diferencia por bootstrap en bloques de 6 meses (5000): inferior > 0.
3. Diferencia > 0 en las dos mitades cronológicas.
4. Diferencia > 0 con el costo pesimista.
5. Exceso medio de VFINX sobre la letra nov-abr > may-oct.
6. **Control al azar:** 1000 reglas donde **cada año** se elige al azar el mes de arranque de una ventana de 6 meses
   consecutivos dentro (misma fracción de tiempo, mismos 2 cambios por año, mismo costo): Sharpe de la regla > p95.

**Reserva:** criterios 1, 2 y 6.

## Si PASA
No se activa. Reserva y propuesta al user (ETF del S&P 500, 2 operaciones por año, entra con $500).
## Si NO PASA
Cerrado el efecto Halloween: no se prueban otros meses de corte, índices ni la versión con largo/corto.
