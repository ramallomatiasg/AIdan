# P123 — Premio del mes de anuncio de resultados, criterio declarado ANTES de medir (14-dic-2026)

**Hipótesis:** las acciones rinden más en los meses en que se espera que anuncien resultados (Frazzini & Lamont 2007,
Barber et al. 2013): el anuncio concentra riesgo y atrae compra de minoristas. La fecha se sabe de antemano por el ciclo
trimestral, así que no es la deriva post-resultados (P17, que mira la sorpresa). Tipo **A** (premio por riesgo).
Prior bajo: el efecto documentado es ~0,5%/mes en todo el mercado y menor en acciones grandes, y la cartera rota casi
entera cada mes.

## Datos (verificado antes de declarar: solo cobertura, **ningún retorno mirado**)
- **Universo:** las 400 empresas del universo principal de P17 (`universe()[:400]` de `tools/backtest_p17_pead.py`,
  orden de `company_tickers.json` de la SEC = las más grandes HOY; sesgo de supervivencia declarado, igual para las dos
  patas). Las 300 siguientes (401-700, ya reservadas en P17) NO se usan.
- **Anuncios:** 8-K con ítem 2.02 de EDGAR con hora de aceptación (`.cache_p17/sec/`), pasada a fecha de Nueva York con
  `to_et` de P17. **Precios:** Yahoo cierre ajustado (`.cache_p17/px/`, 2008-06 → 2026-10-23). Fin de mes = último hábil
  del mes con precio de SPY.

## Reglas (fijas)
- Mes t. Acción **elegible** si tiene precio al cierre del mes t−1 y del mes t, y al menos un anuncio en los meses
  t−12…t−1 (reporta resultados).
- **Esperada (larga):** tuvo un anuncio en el mes t−3. **No esperada (corta):** elegible sin anuncio en t−3.
- Retorno del mes = cierre ajustado fin de t / fin de t−1 − 1. Cada pata con peso igual. **Spread** = larga − corta.
- **Costo:** 0,10% por lado sobre la rotación real de cada pata (Σ|w_t − w_{t−1}|, compras + ventas); pesimista 0,20%.

## Control (fijo)
- 1.000 réplicas en las que a cada acción se le corre su ciclo de anuncios 1 o 2 meses al azar (semilla 20261214) ⇒ la
  pata "esperada" queda mal asignada por construcción. Control = distribución de la media BRUTA del spread.

## Muestra
- **Descubrimiento:** meses 2010-01 a 2017-12 (96). **Reserva:** 2018-01 a 2026-09, solo si pasa.

## Criterios (descubrimiento, todos)
1. Spread medio mensual neto (0,10% por lado) > 0.
2. CI95 bootstrap por bloques de 6 meses (5.000 réplicas): inferior > 0.
3. > 0 en las dos mitades (2010-2013 y 2014-2017).
4. Spread medio neto con costo pesimista (0,20% por lado) > 0.
5. Spread medio bruto > p95 del control.
**Reserva:** 1, 2 y 5.

Descriptivo (no decide): la pata larga contra el universo elegible entero (versión solo-largo), rotación media, cuántas
acciones por pata.

## Si PASA
No se activa nada: propuesta al user (largo-corto mensual de ~130 contra ~270 acciones no entra con capital chico; la
versión solo-largo sí, y se mediría aparte en papel).
## Si NO PASA
Cerrado: no se prueban otros rezagos (t−12), ventanas semanales alrededor del anuncio, ni el universo reservado.
