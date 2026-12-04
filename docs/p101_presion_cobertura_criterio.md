# P101 — Presión de cobertura en commodities (Basu & Miffre 2013) con ETFs: criterio declarado ANTES de medir (3-dic-2026)

**Hipótesis:** los productores que cubren su producción pagan un seguro a los especuladores que toman el otro lado ⇒
las commodities donde los coberturistas están más cortos (relativo al interés abierto) rinden más que aquellas donde
están más largos. Largo 2 / corto 2 con ETFs, mensual. Tipo **A** (premio por riesgo) con un dato de posicionamiento
(COT), no el precio. Riesgos declarados: 7 activos solamente; ETFs con contango propio (USO, UNG) que pueden comerse el
premio; el COT "comercial" incluye swap dealers (no son solo productores).

## Datos (verificado antes de declarar: solo fechas, cantidad de filas y nombres de mercado, **ningún valor ni retorno mirado**)
- CFTC COT legacy, solo futuros (Socrata `6dca-aqww`), reporte del martes, en `.cache_p101/cot_*.json`: oro 088691,
  plata 084691, WTI 067651, gas natural 023651, maíz 002602, trigo SRW 001602, soja 005602 (1986/1990/1998 → 24-nov-2026;
  el nombre del mercado cambió de rótulo en WTI, gas y trigo pero el código es el mismo).
- ETFs (Yahoo ajustado, `.cache_p101/`): GLD, SLV, USO, UNG, CORN, WEAT, SOYB; los 7 existen desde el 19-sep-2011.

## Regla (fija)
- HP = (comerciales largos − comerciales cortos) / interés abierto, del último reporte publicado al cierre del mes m
  (el reporte del martes t se publica el viernes ⇒ usable si t + 3 días ≤ último día hábil del mes).
- Mes m+1: largo (50% cada uno) las 2 con HP más bajo (coberturistas más cortos) y corto (50% cada uno) las 2 con HP
  más alto. Retorno = media de los largos − media de los cortos, con precios de cierre ajustado de fin de mes.
- **Costo:** 0,10% × Σ|cambio de peso| al rebalancear (pesimista 0,20%). Sin costo de préstamo del corto (límite
  declarado).

## Muestra
- **Descubrimiento:** oct-2011 → dic-2018. **Reserva:** ene-2019 → nov-2026, solo si pasa.

## Criterios (descubrimiento; PASA = los 6)
1. Retorno mensual medio neto > 0.
2. CI95 de la media por bootstrap en bloques de 6 meses (5000): inferior > 0.
3. Media > 0 en las dos mitades cronológicas.
4. Media > 0 con el costo pesimista.
5. **Control al azar:** 1000 carteras de 2 largos contra 2 cortos elegidos al azar cada mes (mismo costo): Sharpe de la
   regla > p95.
6. Las dos patas aportan: media de la pata larga > media de los 7 con peso igual > media de la pata corta.

**Reserva:** criterios 1, 2 y 5.

## Si PASA
No se activa: reserva y propuesta al user (4 ETFs, mensual; el corto necesita cuenta con margen).
## Si NO PASA
Cerrada la presión de cobertura con ETFs: no se prueban promedios de HP de otras ventanas, 1 contra 1, solo largos ni
otras commodities.
