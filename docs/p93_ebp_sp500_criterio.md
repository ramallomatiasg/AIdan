# P93 — Prima excesiva de bonos (EBP, Gilchrist & Zakrajšek 2012) → S&P 500: criterio declarado ANTES de medir (1-dic-2026)

**Hipótesis:** la EBP es la parte del spread de crédito corporativo que no explican las quiebras esperadas; mide el
apetito de riesgo de los bancos e inversores. Con EBP baja (apetito alto) el índice rinde más que la letra; con EBP alta,
peor ⇒ estar en el S&P 500 solo con EBP baja mejora el riesgo/retorno contra tener el índice siempre. Tipo **C**
(información del mercado de crédito, no el precio del índice). Prior bajo-medio: puede ser "salir después de las caídas".

## Datos (verificado antes de declarar: solo fechas y cantidad de filas, **ningún retorno mirado**)
- `.cache_p93/ebp.csv`: CSV público de la Fed (feds-notes `ebp_csv.csv`), mensual ene-1973 → oct-2026, 646 filas, sin
  vacíos. **Sesgo declarado:** es la versión de hoy; el modelo que separa la EBP se estima con toda la muestra ⇒ hay algo
  de mirar adelante que el backtest no puede sacar. Se acepta y se anota; por eso pesa la reserva.
- VFINX (cierre ajustado diario de Yahoo, 2-ene-1980 → 25-nov-2026, `.cache_p93/VFINX.json`, copia del de P89).
- Letra: FRED `DTB3` (cache de P50), último dato hacia atrás, /252 por día.

## Regla (fija)
- Al cierre del último día hábil del mes m: E = EBP del mes **m−1** (promedio mensual; se usa m−1 para que ya exista).
- Si E está **por debajo de la mediana** de los valores mensuales anteriores (hasta 120 = 10 años; mínimo 60) ⇒ mes
  siguiente 100% VFINX; si no, 100% letra.
- **Costo:** 0,05% por cambio (pesimista 0,10%). Sharpe = media/desvío del exceso mensual sobre la letra × √12.
- **Comparación:** VFINX siempre.

## Muestra
- **Descubrimiento:** meses con retorno de ene-1981 → dic-2002. **Reserva:** ene-2003 → oct-2026, solo si pasa.

## Criterios (descubrimiento; PASA = los 6)
1. Sharpe regla − Sharpe VFINX > 0.
2. CI95 de esa diferencia por bootstrap en bloques de 6 meses (5000): inferior > 0.
3. Diferencia > 0 en las dos mitades cronológicas.
4. Diferencia > 0 con el costo pesimista.
5. Exceso medio de VFINX sobre la letra en los meses DENTRO > en los meses FUERA.
6. **Control al azar:** 1000 reglas dentro cada mes con la misma probabilidad (mismo costo): Sharpe de la regla >
   percentil 95 del azar.

**Reserva:** criterios 1, 2 y 6.

## Si PASA
No se activa. Reserva y propuesta al user (ETF del S&P 500, mensual, entra con $500).
## Si NO PASA
Cerrada la EBP como señal del índice: no se prueban otros cuantiles, ventanas, el GZ spread entero ni el cambio de la EBP.
