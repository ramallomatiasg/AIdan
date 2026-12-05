# P106 — Momentum de factores (Ehsani & Linnainmaa 2022) con la biblioteca de Ken French: criterio declarado ANTES de medir (5-dic-2026)

**Hipótesis:** los premios de los factores son persistentes: un factor que rindió > 0 en los 12 meses previos rinde más
el mes siguiente que uno que rindió < 0 ⇒ estar solo en los factores con retorno positivo de 12 meses mejora el
riesgo/retorno contra tenerlos todos siempre. Tipo **A** (premio por riesgo), otra clase de activo que la cartera actual.
Riesgos declarados: (a) los factores de French son carteras largo/corto **sin costos ni restricciones de corto**: una
implementación con ETFs solo-largo cobra una parte; (b) incluir el factor momentum (UMD) dentro de la canasta mezcla
momentum de acciones con momentum de factores — se declara y no se saca (regla del paper).

## Datos (se verifican solo fechas y cantidad de filas antes de medir)
- `F-F_Research_Data_5_Factors_2x3_CSV.zip` (Mkt-RF, SMB, HML, RMW, CMA, RF; mensual desde 1963-07) y
  `F-F_Momentum_Factor_CSV.zip` (Mom), sitio público de Ken French → `.cache_p106/`.
- Los 6 retornos son **excesos** (largo/corto, o mercado − letra) ⇒ "fuera" = la letra = exceso 0.

## Regla (fija)
- Al cierre del mes m: para cada factor f, si la suma de sus retornos de los meses m-11..m es > 0 ⇒ en el mes m+1 está
  dentro. Cartera = promedio igual de los factores dentro; si ninguno, letra (exceso 0).
- **Comparación:** los 6 factores a peso igual siempre.
- **Costo:** 0,10% por cambio por factor × |Δpeso| (pesimista 0,20%). Sharpe anualizado del exceso mensual (× √12).

## Muestra
- **Descubrimiento:** 1964-07 → 1993-12 (12 meses de historia antes de la 1ra decisión). **Reserva:** 1994-01 → último
  mes publicado, solo si pasa.

## Criterios (descubrimiento: los 6; reserva: 1, 2 y 6)
1. Sharpe regla − Sharpe de los 6 a peso igual > 0.
2. CI95 bootstrap en bloques de 6 meses (5000 réplicas, semilla fija) de esa diferencia: inferior > 0.
3. > 0 en las dos mitades.
4. > 0 con costo pesimista.
5. Retorno medio del mes siguiente de un factor con 12 meses > 0 mayor que con 12 meses ≤ 0 (pool de los 6).
6. Sharpe > p95 de 1000 reglas al azar que eligen cada mes la MISMA cantidad de factores, al azar.

## Si PASA
No se activa: reserva y propuesta al user (ETFs de factores solo-largo, mensual, con el costo real de implementarlo).
## Si NO PASA
Cerrado el momentum de factores: no se prueban otras ventanas (1, 6, 36 meses), el ranking (top-k), otros factores
(industria, internacional) ni la versión "series temporales con volatilidad".
