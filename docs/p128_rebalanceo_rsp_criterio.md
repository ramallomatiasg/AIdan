# P128 — Rebalanceo trimestral del S&P 500 de peso igual: criterio declarado ANTES de medir (23-dic-2026)

**Pregunta:** los fondos de peso igual compran lo que bajó y venden lo que subió al cierre del 3er viernes de mar, jun, sep
y dic. ¿Adelantarse una semana paga? Tipo **B** (flujo forzado con fecha fija). **Prior:** bajo (flujo chico contra el
volumen de las grandes).

## Datos
`.cache_p113/` (Yahoo, cierres ajustados, composición ACTUAL del S&P 500: sesgo de supervivencia igual para las dos patas,
pero favorece a las que cayeron y se recuperaron ⇒ por eso decide el control). No se miró ningún retorno.

## Regla
- R = 3er viernes del mes de rebalanceo (si es feriado, la rueda previa). Entrada E = cierre 5 ruedas antes de R.
- Señal: retorno desde el R anterior hasta E. Largo el quintil que más cayó, corto el que más subió, peso igual; salida al
  cierre de R. Mínimo 100 acciones con precio.
- **Costo:** 0,10% por lado: 0,40% por trimestre (dos patas, ida y vuelta). Pesimista 0,15% por lado (0,60%).
- **Control:** la misma regla (señal desde el mismo R anterior, 5 ruedas) corrida 15 ruedas antes y 15 después; promedio de
  las dos. Mide la reversión semanal común y el sesgo de supervivencia. En la de después la señal sigue
  contando desde el R anterior.

## Períodos
Descubrimiento 2008-2016 (36 trimestres); reserva 2017 → sep-2026 (39), solo si pasa.

## Criterio de PASA (los 5, en el descubrimiento)
1. Media neta por trimestre > 0.  2. CI95 bootstrap por trimestre, inferior > 0 (5000, semilla 20261223).
3. > 0 en las dos mitades.  4. Pesimista > 0.
5. Diferencia bruta contra el control (pareada por trimestre) con CI95 inferior > 0.
**Reserva:** 1, 2 y 5.

Descriptivo: las 5 ruedas después de R (reversión del flujo) y cada pata contra SPY.

## Si NO PASA
Se cierra. No se prueban otras ventanas, cortes, ni otros índices de peso igual.
