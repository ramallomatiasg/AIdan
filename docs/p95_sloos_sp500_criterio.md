# P95 — Encuesta de crédito de los bancos (Fed SLOOS) → S&P 500: criterio declarado ANTES de medir (1-dic-2026)

**Hipótesis (Lown & Morgan 2006):** cuando muchos bancos endurecen el crédito a empresas, caen la inversión y las
ganancias ⇒ con endurecimiento alto el índice rinde peor que la letra; estar en el S&P 500 solo cuando el endurecimiento
está en o por debajo de su mediana mejora el riesgo/retorno contra tener el índice siempre. Tipo **C** (encuesta a los
bancos, no el precio). Prior bajo: dato trimestral (pocos cambios independientes) y puede ser "salir después de caídas".

## Datos (verificado antes de declarar: solo fechas y cantidad de filas, **ningún retorno mirado**)
- FRED `DRTSCILM` (`.cache_p95/DRTSCILM.csv`): trimestral, fechas 1990-04-01 → 2026-10-01, 147 filas.
- SPY (cierre ajustado diario de Yahoo, 29-ene-1993 → 30-nov-2026, `.cache_p95/SPY.json`, copia del de P91).
- Letra: FRED `DTB3` (cache de P50).

## Regla (fija)
- Disponibilidad: la encuesta con fecha FRED del mes q (ene/abr/jul/oct) se publica en el mes siguiente ⇒ al cierre del
  mes m se usa la última observación con fecha **≤ primer día del mes m−1**.
- D = ese valor. Si D está **por encima de la mediana** de las observaciones anteriores a ella (hasta 40 = 10 años;
  mínimo 12) ⇒ mes siguiente 100% letra; si no (≤ mediana), 100% SPY.
- **Costo:** 0,05% por cambio (pesimista 0,10%). Sharpe = media/desvío del exceso mensual sobre la letra × √12.
- **Comparación:** SPY siempre.

## Muestra
- **Descubrimiento:** desde el primer mes con 12 observaciones previas → dic-2009. **Reserva:** ene-2010 → oct-2026,
  solo si pasa.

## Criterios (descubrimiento; PASA = los 6)
1. Sharpe regla − Sharpe SPY > 0.
2. CI95 de esa diferencia por bootstrap en bloques de 6 meses (5000): inferior > 0.
3. Diferencia > 0 en las dos mitades cronológicas.
4. Diferencia > 0 con el costo pesimista.
5. Exceso medio de SPY sobre la letra en los meses DENTRO > en los meses FUERA.
6. **Control al azar:** 1000 reglas dentro cada mes con la misma probabilidad (mismo costo): Sharpe de la regla > p95.

**Reserva:** criterios 1, 2 y 6.

## Si PASA
No se activa. Reserva y propuesta al user (ETF del S&P 500, entra con $500).
## Si NO PASA
Cerrada la SLOOS como señal del índice: no se prueban otras preguntas de la encuesta (consumo, demanda), cuantiles ni
ventanas.
