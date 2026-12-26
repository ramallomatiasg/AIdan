# P135 — Curva de materias primas (USCI contra DBC): criterio declarado ANTES de medir (25-dic-2026)

**Hipótesis:** los productores que se cubren le pagan a quien compra el futuro cuando hay escasez (curva invertida). USCI
elige cada mes los futuros con esa curva ⇒ debería rendir más que una canasta fija (DBC) a igual riesgo. Tipo **A**.
**Prior bajo:** P66 y P101 (roll y presión de cobertura) no pasaron.

## Datos (verificado: solo descarga y fechas, **ningún retorno mirado**)
Yahoo, cierre ajustado diario: USCI (desde 10-ago-2010), DBC, SPY → `.cache_p135/`. Letra: FRED DTB3 (`.cache_p50/`).

## Regla (fija)
- Retornos mensuales en exceso de la letra. Regresión del exceso de USCI sobre el de DBC; **beta solo del descubrimiento**,
  congelado para la reserva. Estrategia = largo USCI, corto beta·DBC. Las comisiones de los fondos ya están en el precio.
- **Costo:** 0,05% por mes; pesimista 0,10%.

## Muestra
Descubrimiento sep-2010 → dic-2017. Reserva ene-2018 → nov-2026, solo si pasa.

## Criterio de PASA (los 4, en el descubrimiento)
1. Alfa neto mensual > 0. 2. CI95 bootstrap en bloques de 6 meses, inferior > 0. 3. > 0 en las dos mitades. 4. Pesimista > 0.
**Reserva:** 1 y 2. Descriptivo (no decide): USCI − DBC simple, exceso de USCI, Sharpe de cada uno, peor mes, caída máxima.

## Si NO PASA
Cerrada la curva de materias primas con ETF: no se prueban otros fondos, coberturas ni ventanas.
