# P121 — Fin del lock-up de las salidas a bolsa, criterio declarado ANTES de medir (14-dic-2026)

**Hipótesis:** a los ~180 días de la salida a bolsa vence el lock-up y los fondos de capital de riesgo y los empleados
pueden vender: la oferta sube en una fecha conocida y el precio cae alrededor de esa fecha (Field & Hanka 2001: ~−1 a
−2% anormal; Ofek & Richardson 2000). Tipo **B** (flujo forzado). La jugada es VENDER (corto o put).

## Datos (verificado antes de declarar: solo cobertura, **ningún precio mirado**)
- **Prospectos:** índices trimestrales de EDGAR (`full-index/AAAA/QTRn/form.gz`), formulario 424B4, 2012-Q1 → 2026-Q4
  (7.875 presentaciones, 5.370 empresas) → `.cache_p121/idx_*.json`. Por empresa se toma el PRIMER 424B4 del período.
- **Se excluyen:** nombres con "Acquisition" (SPAC: 1.135), empresas sin ticker HOY en `company_tickers.json` de la SEC
  (1.852: deslistadas, compradas o sin acciones comunes ⇒ **sesgo de supervivencia declarado**, se reporta la cuenta) y
  primer 424B4 posterior al 15-may-2026. Quedan 901 candidatas con 424B4 en 2012-2019 y 1.384 en 2020-2026.
- **IPO confirmada** solo si la primera rueda con precio en Yahoo (cierre ajustado, `.cache_p121/px/`) cae entre 3 días
  corridos antes y 7 después del 424B4 (descarta las que ya cotizaban: follow-ons). Día 0 = esa primera rueda.
- **Referencia:** IWM (Russell 2000), Yahoo.

## Reglas (fijas)
- **Fecha del lock-up** L = primera rueda ≥ día 0 + 180 días corridos.
- **Ventana:** del cierre de L−10 ruedas al cierre de L+5 ruedas (15 ruedas). Sin precio en alguna punta ⇒ se excluye
  y se cuenta.
- **Resultado del corto** = −(retorno de la acción − retorno de IWM) − costo. **Costo:** 0,20% ida y vuelta + 0,30% de
  préstamo de la acción por la ventana (IPOs recientes son caras de pedir prestadas) = 0,50%; pesimista 1,00%.

## Control (fijo)
- La MISMA acción en 20 ventanas de 15 ruedas que arrancan en una rueda al azar entre el día 60 y el día 300, sin
  solaparse con [L−10, L+5] (semilla 20261214). Control de la IPO = promedio de esas ventanas (resultado del corto,
  bruto). Diferencia = resultado bruto real − control.

## Muestra
- **Descubrimiento:** IPOs con día 0 en 2012-2019. **Reserva:** 2020 → 15-may-2026, solo si pasa. Con menos de 25 IPOs
  con ventana completa en un período ⇒ sin veredicto.

## Criterios (descubrimiento, todos)
1. Resultado medio neto del corto (0,50%) > 0.
2. CI95 bootstrap agrupado por MES del lock-up (5.000 réplicas): inferior > 0.
3. > 0 en las dos mitades (2012-2015 y 2016-2019).
4. Resultado medio neto pesimista (1,00%) > 0.
5. Diferencia contra el control: media > 0 y CI95 bootstrap por mes con inferior > 0.
**Reserva:** 1, 2 y 5.

Descriptivo (no decide): el retorno anormal en [L−10, L] y en [L, L+5] por separado; mediana; cuántas IPOs se pierden
por cada filtro.

## Si PASA
No se activa nada. Con capital chico el corto de acciones no es viable (préstamo, margen, riesgo sin techo): la
propuesta al user sería en papel y como regla de "no comprar IPOs en esa ventana", o con puts si hubiera liquidez.
## Si NO PASA
Cerrado: no se prueban otras ventanas (−5/+5, −20/+10), cortes por tamaño ni por respaldo de capital de riesgo.
