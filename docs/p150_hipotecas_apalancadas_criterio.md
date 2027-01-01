# P150 — Hipotecas apalancadas (ETF REM de mortgage REITs): criterio declarado ANTES de medir (1-ene-2027)

**Hipótesis:** cobran la diferencia entre la hipoteca y el financiamiento corto, con el riesgo de prepago adentro (Gabaix, Krishnamurthy &
Vigneron 2007). Tipo **A**. **Prior:** bajo; cayeron mucho en 2008, en marzo de 2020 y con la suba de tasas de 2022.

## Datos (verificado: solo descarga y fechas, **ningún retorno mirado**)
Yahoo, cierre ajustado: REM (4-may-2007 → hoy), SPY, IEF, HYG → `.cache_p150/`. Letra: FRED DTB3 a rendimiento, acumulada por día (como P148).

## Regla (fija)
- Exceso mensual de REM sobre la letra, de fin de mes a fin de mes.
- **Cubierto** = exceso de REM − betas × exceso de SPY, IEF y HYG. Betas de una regresión con los meses del descubrimiento, congelados.
- Costo 0,05% por mes; pesimista 0,10%.

## Muestra
Descubrimiento jun-2007 → dic-2015. Reserva ene-2016 → dic-2026, solo si pasa.

## Criterio de PASA (los 6, en el descubrimiento)
Sobre el cubierto neto: 1. Media > 0. 2. CI95 bootstrap en bloques de 6 meses, inferior > 0. 3. > 0 en las dos mitades. 4. Pesimista > 0.
Sobre REM solo, que es lo que se compraría con USD 500: 5. Exceso neto > 0. 6. Peor mes ≤ 12 meses de ganancia media y caída máxima
mejor que −35%.
**Reserva:** 1, 2, 5 y 6.
Descriptivo: betas, por año, peor mes, caída máxima de las dos versiones.

## Si NO PASA
Cerrado: no se prueban MORT, REIT sueltos ni otras coberturas.
