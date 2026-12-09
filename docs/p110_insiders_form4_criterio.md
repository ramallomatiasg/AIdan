# P110 — Compras de insiders (Formulario 4 de la SEC) en el S&P 500, criterio declarado ANTES de medir (8-dic-2026)

**Hipótesis:** los directivos saben más de su empresa y comprar con plata propia en el mercado (código P) es la señal
publicada más robusta (Lakonishok & Lee 2001; Cohen, Malloy & Pomorski 2012). Tipo **C** (información que el precio aún no
tiene). Riesgos declarados: (a) composición ACTUAL del S&P 500 (sesgo de supervivencia, declarado como en P103/P107; sesga
a favor); (b) en acciones grandes el efecto es más chico; (c) bajar y parsear lleva tiempo ⇒ si faltan >30% de los
trimestres o de los tickers, "sin veredicto".

## Datos (solo descarga; ningún retorno mirado)
- SEC "Insider Transactions Data Sets" trimestrales (2006q1 → 2026q3): SUBMISSION (ISSUERTRADINGSYMBOL, FILING_DATE),
  NONDERIV_TRANS (TRANS_CODE, TRANS_DATE, acquired/disposed) y REPORTINGOWNER (RPTOWNERCIK). → `.cache_p110/`.
- Lista actual del S&P 500 de Wikipedia; Yahoo cierre ajustado diario de cada ticker (se queda el primer precio de cada mes).

## Regla (fija)
- Cada fin de mes t, para cada acción del S&P 500 actual: n_comp = cantidad de insiders DISTINTOS (RPTOWNERCIK) con
  compra en mercado abierto (TRANS_CODE = 'P', adquirida) con fecha de transacción en los últimos 3 meses Y fecha de
  presentación (FILING_DATE) ≤ fin de t (solo lo público ese día).
- Grupo A = acciones con n_comp ≥ 2. Grupo B = el resto. Retorno del mes t+1: media igual-ponderada de A menos media de B.
- **Costo:** 0,10% por mes (0,05% por lado, rebalanceo completo, conservador). Mes sin ≥3 acciones en A: se excluye y se cuenta.
- **Control:** cada mes, 1.000 sorteos de |A| acciones al azar del universo del mes; el diferencial del control de cada
  mes es la media de los sorteos; se compara la media del diferencial real contra la distribución (bootstrap sobre meses
  con las mismas cantidades) ⇒ p unilateral.

## Muestra
- **Descubrimiento:** señales abr-2006 → dic-2015 (retornos may-2006 → ene-2016). **Reserva:** señales 2016 → oct-2026, solo si pasa.

## Criterios (descubrimiento)
1. Diferencial medio neto > 0. 2. CI95 bootstrap en bloques de 6 meses: inferior > 0. 3. > 0 en las dos mitades.
4. El diferencial real supera el percentil 95 del control al azar. 5. ≥ 60 meses válidos (con ≥3 en A).
**Reserva:** 1, 2 y 4. Descriptivo (no decide): solo pata A contra SPY; n medio del grupo A.

## Si PASA
No se activa: reserva, luego propuesta al user (broker sin comisión, capital mínimo, peor caso).
## Si NO PASA
Cerrado: no se prueban otros umbrales (≥1, ≥3), ventanas ni subconjuntos (por tamaño, por cargo).
