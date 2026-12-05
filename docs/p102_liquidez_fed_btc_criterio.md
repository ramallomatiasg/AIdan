# P102 — "Liquidez neta" de la Fed → bitcoin (semanal): criterio declarado ANTES de medir (4-dic-2026)

**Hipótesis:** BTC sube cuando la Fed inyecta liquidez neta (balance − cuenta del Tesoro − reverse repo) y baja cuando la
retira. Tipo **C** (información que no sale del precio: el balance de la Fed). Es la tesis macro más repetida de cripto;
si no pasa, se cierra con data propia. Riesgos declarados: (a) hay pocos ciclos independientes (QE 2020, QT 2022-25) ⇒
pocas decisiones independientes; (b) BTC tuvo una tendencia enorme en 2015-2021: cualquier regla que esté adentro gana
contra la letra, por eso se compara contra **BTC siempre**; (c) Yahoo `BTC-USD` es un índice agregado (no el precio de
un exchange): límite declarado.

## Datos (verificado antes de declarar: solo fechas y cantidad de filas, **ningún valor ni retorno mirado**)
- FRED `WALCL` (millones de USD, miércoles, 2002-12-18 → 2026-12-02, 1251 filas), `WTREGEN` (miles de millones,
  miércoles, mismas fechas), `RRPONTSYD` (miles de millones, diario, 2003-02-07 → 2026-12-04; se toma el valor del mismo
  miércoles o el último anterior) → `.cache_p102/`.
- Yahoo `BTC-USD` (cierre diario UTC, 2014-09-17 → 2026-12-05). Letra FRED `DTB3` (cache de P50).

## Regla (fija)
- Liquidez neta L(w) = WALCL(w)/1000 − WTREGEN(w) − RRPONTSYD(w) en miles de millones, w = miércoles.
- El H.4.1 se publica el jueves a la tarde ⇒ la decisión se toma al **cierre del viernes** siguiente a w: si
  L(w) > L(w − 4 semanas) ⇒ 100% BTC del cierre de ese viernes al cierre del viernes siguiente; si no, letra.
- **Costo:** 0,10% por cambio (pesimista 0,20%). Sharpe del exceso semanal sobre la letra × √52. Comparación: BTC siempre.

## Muestra
- **Descubrimiento:** semanas que arrancan ene-2015 → dic-2021. **Reserva:** ene-2022 → nov-2026, solo si pasa.

## Criterios (los 6 de P93-P101, adaptados a semanas)
1. Sharpe regla − Sharpe BTC > 0. 2. CI95 bootstrap en bloques de 4 semanas: inferior > 0. 3. > 0 en las dos mitades.
4. > 0 con costo pesimista. 5. Exceso medio de BTC sobre la letra: semanas adentro > semanas afuera. 6. Sharpe > p95 de
1000 reglas al azar con la **misma probabilidad de estar adentro y la misma cantidad de cambios** (cadena de Markov con
las probabilidades de transición de la regla), así el azar paga el mismo costo. **Reserva:** 1, 2 y 6.

## Si PASA
No se activa: reserva y propuesta al user (BTC spot semanal, entra con $500).
## Si NO PASA
Cerrada la liquidez de la Fed como señal para BTC: no se prueban otras ventanas (2, 8, 13 semanas), umbrales, ETH ni la
versión diaria.

## Enmienda 1 (4-dic, después de la 1ra corrida; error de unidades, no de parámetro)
`WTREGEN` viene en **millones** de USD (no en miles de millones como se declaró arriba): con la fórmula declarada la
cuenta del Tesoro pesaba 1000 veces más y la "liquidez" era casi solo la TGA. Se corrige a
L(w) = WALCL(w)/1000 − WTREGEN(w)/1000 − RRPONTSYD(w). Nada más cambia (ventana, umbral, costos, criterios). La corrida
con el error dio NO PASA en los 6 criterios y queda anotada en el registro.
