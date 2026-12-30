# P143 — Cóndor de hierro mensual del S&P 500 (índice CNDR): criterio declarado ANTES de medir (29-dic-2026)

**Hipótesis:** vender seguro de volatilidad con la pérdida máxima comprada de antemano deja premio. Tipo **A**.
**Prior:** bajo. Las opciones lejanas que se compran son las más caras, y P88 (put cubierto) no pasó.

## Datos (verificado: solo descarga y fechas, **ningún retorno mirado**)
CNDR diario de Cboe (20-jun-1986 → hoy) y `^SP500TR` de Yahoo (con dividendos, desde ene-1988; SPY no llega a 1990) → `.cache_p143/`.
Letra: FRED DTB3 (`.cache_p50/`). Ningún mes con menos de 15 ruedas comunes.

## Regla (fija)
- Exceso mensual del índice sobre la letra (el índice ya incluye la plata en letras), último día común de cada mes.
- **Principal: exceso menos el costo.** Costo 0,10% por mes (cuatro patas); pesimista 0,20%. El índice no descuenta puntas.
- Alfa sobre `^SP500TR` con el beta sacado en el descubrimiento y congelado.

## Muestra
Descubrimiento ene-1990 → dic-2008. Reserva ene-2009 → nov-2026, solo si pasa.

## Criterio de PASA (los 6, en el descubrimiento)
1. Neto medio > 0. 2. CI95 bootstrap en bloques de 6 meses, inferior > 0. 3. > 0 en las dos mitades. 4. Pesimista > 0.
5. Alfa neto sobre el S&P 500 > 0. 6. El peor mes no se lleva más de 12 meses de ganancia media.
**Reserva:** 1, 2, 5 y 6.
Descriptivo: beta, Sharpe, caída máxima, por año.

## Límites
Es un índice, no una cuenta. Parte de la historia es reconstruida por Cboe con precios viejos.

## Si NO PASA
Cerrado: no se prueban otros strikes, plazos, filtros de VIX ni la mariposa (BFLY).
