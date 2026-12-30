# P145 — Deuda corporativa ultracorta (ETF MINT) contra la letra: criterio declarado ANTES de medir (29-dic-2026)

**Hipótesis:** prestar a empresas a menos de un año paga algo más que la letra por crédito y liquidez. Tipo **A**. Uso: plata quieta.
**Prior:** moderado en el signo, dudoso en el tamaño (décimas por año).

## Datos (verificado: solo descarga y fechas, **ningún retorno mirado**)
Yahoo, cierre ajustado: MINT (17-nov-2009 → hoy), SPY, HYG → `.cache_p145/`. Letra: FRED DTB3 (`.cache_p50/`).

## Regla (fija)
- Exceso mensual de MINT sobre la letra, sin cubrir. Costo 0,02% por mes; pesimista 0,05%. La comisión del fondo ya está en el precio.
- Alfa sobre SPY y HYG con betas del descubrimiento congelados.

## Muestra
Descubrimiento ene-2010 → dic-2017. Reserva ene-2018 → nov-2026 (incluye marzo de 2020), solo si pasa.

## Criterio de PASA (los 6, en el descubrimiento)
1. Neto medio > 0. 2. CI95 bootstrap en bloques de 6 meses, inferior > 0. 3. > 0 en las dos mitades. 4. Pesimista > 0.
5. Alfa neto > 0. 6. Caída máxima mejor que −3%.
**Reserva:** 1, 2, 5 y 6.
Descriptivo: betas, peor mes, por año, premio por año en USD sobre USD 1.000.

## Límites
La letra de DTB3 es tasa de descuento, apenas menor que el rendimiento real ⇒ favorece a MINT en décimas de centésima.

## Si NO PASA
Cerrado: no se prueban otros ETF ultracortos (JPST, NEAR, ICSH) ni otros plazos.
