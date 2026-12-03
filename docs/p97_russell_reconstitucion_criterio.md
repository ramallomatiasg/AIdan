# P97 — Reconstitución del Russell en junio (IWM contra SPY): criterio declarado ANTES de medir (2-dic-2026)

**Hipótesis (Madhavan 2003; Chang, Hong & Liskovich 2015):** entre el día de ranking (fin de abril) y la reconstitución
(último viernes de junio) los flujos forzados de los fondos índice del Russell 2000 mueven a las chicas contra las
grandes ⇒ largo IWM / corto SPY en esa ventana rinde > 0 neto de costo, y más que una ventana igual en otro momento del
año. Tipo **B** (flujo forzado con fecha fija). Riesgo declarado: con ETFs se ve el neto de las que entran y salen, que
puede ser chico; el efecto se arbitró desde 2004.

## Datos (verificado antes de declarar: solo fechas y cantidad de filas, **ningún retorno mirado**)
- IWM (cierre ajustado diario de Yahoo, 26-may-2000 → 1-dic-2026, 6668 filas, `.cache_p97/IWM.json`).
- SPY (ídem, 29-ene-1993 → 1-dic-2026, `.cache_p97/SPY.json`).

## Regla (fija)
- Por año y: entrada al cierre del último día hábil de abril; salida al cierre del último viernes de junio (si no hubo
  rueda ese viernes, el último día hábil anterior). Fecha fija de regla, sin mirar los anuncios de FTSE Russell.
- Resultado del año = (IWM_salida/IWM_entrada − 1) − (SPY_salida/SPY_entrada − 1) − costo.
- **Costo:** 4 operaciones × 0,05% = 0,20% por año (pesimista 0,40%).
- **Descriptivo, no decide:** la pata inversa (corto IWM / largo SPY) del cierre de la reconstitución a 10 ruedas después.

## Muestra
- **Descubrimiento:** 2001 → 2013 (13 años). **Reserva:** 2014 → 2026 (13 años), solo si pasa.

## Criterios (descubrimiento; PASA = los 6)
1. Media neta por año > 0.
2. CI95 por bootstrap de años (5000): inferior > 0.
3. Media > 0 en las dos mitades (2001-2007, 2008-2013).
4. Media > 0 con el costo pesimista.
5. Mediana neta > 0.
6. **Control:** 1000 sorteos donde cada año se toma una ventana de igual cantidad de ruedas que arranca en una rueda al
   azar de ese año fuera del 15-abr → 31-jul (y que termina dentro del año); media de la regla > p95 de las medias.

**Reserva:** criterios 1, 2 y 6. Poder bajo (13 años): se declara.

## Si PASA
No se activa. Reserva y propuesta al user (2 ETFs, una vez por año; el corto de SPY necesita cuenta con margen o un
ETF inverso).
## Si NO PASA
Cerrada la reconstitución del Russell con ETFs: no se prueban otras fechas de entrada/salida, IWM solo, ni la pata
inversa como estrategia.
