# P127 — Carry de monedas G10 en cartera: criterio declarado ANTES de medir (23-dic-2026)

**Pregunta:** ¿tener las 3 monedas de tasa más alta contra las 3 de tasa más baja paga un premio neto de lo que cobra un
broker minorista? (Lustig & Verdelhan 2007). Tipo **A**. **Prior:** bajo: P11/P14 (2020-26, por par, semanal) dieron cero.
Lo nuevo es la cartera transversal y la historia larga (1999 →, incluye 2008).

## Datos (solo se miró la cobertura)
FRED: spot diario H.10 de EUR, JPY, GBP, CHF, CAD, AUD, NZD (los de `hyp_data`), SEK (`DEXSDUS`) y NOK (`DEXNOUS`), último
dato del mes; tasas a 3 meses de la OCDE (`IR3TIB01xxM156N`). Huecos: JPY arranca en abr-2002 y CHF en jul-1999 ⇒ antes
de eso la moneda no participa; EUR y GBP terminan en ene-2026 ⇒ se arrastra el último valor (afecta solo la reserva).

## Regla
- A fin del mes m, ordenar por la tasa del mes **m−1** (ya publicada). Largo las 3 más altas, corto las 3 más bajas,
  1/3 cada una (bruto 200%). Se tiene el mes m+1.
- Retorno del mes = variación simple del spot (USD por moneda) + (tasa moneda − tasa USD)/12 con esas mismas tasas.
- **Costo:** 0,05% por lado sobre lo rotado + recargo de swap del broker de **1% anual por cada pata** (2% anual sobre el
  bruto de 200%). Pesimista: 2% por pata.

## Períodos
Descubrimiento ene-1999 → dic-2012; reserva ene-2013 → nov-2026, solo si pasa.

## Criterio de PASA (los 6, en el descubrimiento)
1. Media mensual neta > 0.  2. CI95 bootstrap en bloques de 6 meses, inferior > 0 (5000, semilla 20261223).
3. > 0 en las dos mitades.  4. Pesimista > 0.
5. Media neta > p95 de 1000 carteras de 3 contra 3 al azar, sorteadas UNA vez por corrida y rotadas con la misma
   frecuencia (permutación fija de los nombres de las monedas), con el mismo costo.
6. Caída máxima < 25%.
**Reserva:** 1, 2 y 5.

Descriptivo: precio vs tasas, peor mes, resultado sin JPY y con costo cero.

## Si NO PASA
Se cierra el carry de monedas (con P11 y P14). No se prueban 2 contra 2, otras tasas, filtros de VIX ni emergentes.
