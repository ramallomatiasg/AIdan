# P109 — Premio de reaseguro (bonos catastróficos) con SRRIX, criterio declarado ANTES de medir (8-dic-2026)

**Hipótesis:** quien asegura catástrofes naturales cobra una prima que no depende de la economía ni de cripto. Si paga, es
el diversificador de la cartera de lo que pasa (hoy todo cripto). Tipo **A** (premio por riesgo). Se mide con SRRIX (fondo
de intervalo de Stone Ridge, desde dic-2013, comisión alta ya incluida en el precio ajustado); se implementaría con el ETF
ILS (desde abr-2025, historia demasiado corta para medir). Riesgos declarados: (a) pocos eventos grandes en 6 años de
descubrimiento; (b) SRRIX valúa con precios de modelo y rescata trimestralmente ⇒ el retorno mensual puede estar alisado
(subestima la volatilidad); se reporta la autocorrelación lag-1.

## Datos (solo descarga verificada, **ningún retorno mirado**)
- Yahoo, cierre ajustado diario (retorno total) de SRRIX, SPY, IEF → `.cache_p109/`. FRED DTB3 (letra) de `.cache_p108/`.

## Regla (fija)
- Retorno mensual de SRRIX (fin de mes a fin de mes). Exceso = r(SRRIX) − letra del mes (DTB3 al inicio del mes / 12).
- Sin costo adicional (la comisión del fondo ya va en el precio); costo de implementación 0,05% por mes como pesimista.
- Sin parámetros que elegir.

## Muestra
- **Descubrimiento:** ene-2014 → dic-2019. **Reserva:** ene-2020 → nov-2026 (incluye Ian 2022), solo si pasa.

## Criterios (descubrimiento)
1. Exceso medio mensual > 0. 2. CI95 bootstrap en bloques de 12 meses: inferior > 0. 3. > 0 en las dos mitades.
4. > 0 con costo pesimista 0,05%/mes. 5. Alfa neto de la regresión sobre r(SPY) y r(IEF) (OLS, mismo bootstrap): media del
alfa > 0 y CI95 inferior > 0. **Reserva:** 1, 2 y 5.
Descriptivo (no decide): Sharpe, peor mes, caída máxima, correlación con SPY y con el carry P15 (mensual, si se alinea),
autocorrelación lag-1.

## Si PASA
No se activa: reserva, luego propuesta al user (implementación con ILS, mínimo del fondo/ETF, peor caso en USD).
## Si NO PASA
Cerrado: no se prueban otros fondos de cat bonds ni ventanas.
