# P131 — Estacionalidad entre acciones del S&P 500 (Heston & Sadka 2008): criterio declarado ANTES de medir (25-dic-2026)

**Pregunta:** las acciones que rindieron bien en un mes del año, ¿lo repiten ese mismo mes? Tipo **A-B** (flujos recurrentes).
**Prior:** bajo: el efecto publicado es ~0,5-1% por mes en todo el mercado, menor en las grandes, y rota casi entera.

## Datos
`.cache_p113/` (Yahoo, cierres ajustados, composición ACTUAL del S&P 500: sesgo de supervivencia en las dos patas ⇒ decide
el control). No se miró ningún retorno. Retornos mensuales entre últimas ruedas de cada mes.

## Regla
- Mes t: señal = retorno promedio de la acción en el mismo mes calendario de los 10 años previos (rezagos 12, 24 … 120
  meses), con al menos 5 datos. Mínimo 100 acciones.
- Largo el decil más alto, corto el más bajo, peso igual, un mes. Entrada y salida al cierre de fin de mes (la señal usa
  datos de hace 12 meses o más ⇒ se conoce antes).
- **Costo:** 0,10% por lado sobre la rotación real (Σ|w_t − w_{t−1}| de las dos patas). Pesimista 0,20%.
- **Control:** la misma regla con el mes equivocado: rezagos 12a − k (a = 1…10), con k al azar entre 1 y 11 cada mes; 1.000
  réplicas. Mide lo que da ser "ganadora de siempre" sin que importe el mes.

## Períodos
Descubrimiento 2005-01 → 2015-12 (132 meses); reserva 2016-01 → 2026-11, solo si pasa.

## Criterio de PASA (los 5, en el descubrimiento)
1. Media neta mensual > 0.  2. CI95 bootstrap en bloques de 6 meses (5000, semilla 20261225), inferior > 0.
3. > 0 en las dos mitades.  4. Pesimista > 0.  5. Media bruta > p95 del control.
**Reserva:** 1, 2 y 5.

Descriptivo: solo la pata larga contra el promedio de las acciones elegibles, rotación, acciones por pata.

## Si NO PASA
Se cierra. No se prueban otros rezagos, cortes (quintiles), ni estacionalidad en otros universos de acciones.
