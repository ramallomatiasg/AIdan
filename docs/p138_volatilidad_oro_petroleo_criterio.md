# P138 — Prima de volatilidad en oro y petróleo (GVZ y OVX): criterio declarado ANTES de medir (28-dic-2026)

**Hipótesis:** productores y tenedores de oro pagan seguro y el que lo vende cobra (Trolle & Schwartz 2010). Tipo **A**.
**Prior:** moderado en la media, dudoso en la cola (petróleo, abril de 2020, cae en la reserva).

## Datos (verificado: solo descarga y fechas, **ningún retorno ni prima mirados**)
Yahoo diario: ^GVZ (desde 3-jun-2008), ^OVX (desde 10-may-2007), ^VIX, y cierre ajustado de GLD, USO y SPY → `.cache_p138/`.

## Regla (fija)
- Última rueda de cada mes (U): se vende varianza a un mes al nivel K = índice al cierre de U menos el costo. Se cierra en la última rueda
  del mes siguiente. Realizada RV = raíz(252 × promedio de retornos logarítmicos diarios al cuadrado) entre las dos fechas, en puntos.
- **Resultado del mes = (K² − RV²) / (2K)**, en puntos de volatilidad (un swap de varianza vendido, con su convexidad, como P39).
- Siempre vendido, sin filtro. **Una sola principal: promedio simple de oro y petróleo.**
- **Costo:** 1 punto; pesimista 2. **Límite declarado:** es una aproximación optimista (los índices incluyen las opciones de las puntas, caras).
- Prima del S&P 500 con la misma cuenta (VIX y SPY, mismo costo), para ver si es otra cosa.

## Muestra (mes de cierre)
Descubrimiento jul-2008 → dic-2016. Reserva ene-2017 → nov-2026, solo si pasa.

## Criterio de PASA (los 7, en el descubrimiento)
1. Neto medio > 0. 2. CI95 bootstrap en bloques de 6 meses, inferior > 0. 3. > 0 en las dos mitades. 4. Pesimista > 0.
5. Oro y petróleo > 0 cada uno. 6. Alfa sobre la prima del S&P 500 > 0. 7. **El peor mes no se lleva más de 12 meses de ganancia media.**
**Reserva:** 1, 2, 6 y 7.
Descriptivo: % de meses ganados, peor mes de cada uno, correlación con la prima del S&P 500, resultado por año.

## Si PASA
Se mide la versión con opciones de riesgo acotado antes de proponer nada (con USD 500-1.000 no se vende varianza suelta).
## Si NO PASA
Cerrado: no se prueban filtros, plata, otros plazos, ni solo oro o solo petróleo.
