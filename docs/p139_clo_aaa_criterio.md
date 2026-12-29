# P139 — Deuda AAA de CLO (ETF JAAA) contra la letra: criterio declarado ANTES de medir (28-dic-2026)

**Hipótesis:** la parte más segura de los préstamos a empresas, a tasa flotante, paga más que la letra porque es compleja y muchos fondos no
la pueden tener. Serviría como lugar para la plata quieta de la cartera. Tipo **A**. **Prior:** moderado, con historia corta y sin crisis de
crédito adentro.

## Datos (verificado: solo descarga y fechas, **ningún retorno mirado**)
Yahoo, cierre ajustado diario: JAAA (desde 19-oct-2020), SPY, HYG → `.cache_p139/`. Letra: FRED DTB3 (`.cache_p50/`).

## Regla (fija)
- Comprar y mantener JAAA. Retornos mensuales en exceso de la letra. Como la pieza es solo compra, decide el exceso sin cubrir; además se
  exige que no sea bolsa ni crédito disfrazado: regresión sobre los excesos de SPY y HYG, **betas solo del descubrimiento**, congelados.
- **Costo:** 0,05% por mes; pesimista 0,10%.

## Muestra
Descubrimiento nov-2020 → dic-2023 (38 meses). Reserva ene-2024 → nov-2026, solo si pasa.

## Criterio de PASA (los 6, en el descubrimiento)
1. Exceso neto > 0. 2. CI95 bootstrap en bloques de 6 meses, inferior > 0. 3. > 0 en las dos mitades. 4. Pesimista > 0.
5. Alfa neto sobre SPY y HYG > 0. 6. Caída máxima del exceso mejor que −5%. **Reserva:** 1, 2, 5 y 6.
Descriptivo: exceso sin costo, por año, peor mes, betas.
**Límite declarado:** aun si pasa, no hay 2008 ni 2020 en la muestra ⇒ la propuesta lo diría arriba.

## Si NO PASA
Cerrado: no se prueban otros ETF de CLO (CLOA, JBBB), costos ni ventanas.
