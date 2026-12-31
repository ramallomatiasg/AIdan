# P148 — Letra sintética con opciones (ETF BOXX) contra la letra: criterio declarado ANTES de medir (30-dic-2026)

**Hipótesis:** prestar con opciones del S&P 500 paga más que la letra, porque la letra se paga cara por ser casi dinero (van Binsbergen, Diamond
& Grotteria 2022). Tipo **A-B**. Uso: la plata quieta de la cartera. **Prior:** el premio existe en las opciones; dudoso que sobreviva a la
comisión del fondo (0,19% por año).

## Datos (verificado: solo descarga y fechas, **ningún retorno mirado**)
Yahoo, cierre ajustado: BOXX (28-dic-2022 → hoy), BIL, SPY → `.cache_p148/`. Letra: FRED DTB3 hasta el 29-dic-2026.

## Regla (fija)
- Exceso mensual de BOXX sobre la letra. Como acá se discuten centésimas, **la letra se pasa de descuento a rendimiento**: 365d/(360 − 91d),
  y se acumula por día calendario. Es más exigente que lo usado en P139 y P145.
- Costo 0,02% por mes; pesimista 0,04%. La comisión del fondo ya está en el precio.
- Segunda vara: BIL (el fondo de letras que uno compraría en su lugar), sin costo para ninguno.

## Muestra
Descubrimiento ene-2023 → dic-2024 (24 meses). Reserva ene-2025 → nov-2026, solo si pasa.

## Criterio de PASA (los 6, en el descubrimiento)
1. Neto medio sobre la letra > 0. 2. CI95 bootstrap en bloques de 3 meses, inferior > 0. 3. > 0 en las dos mitades. 4. Pesimista > 0.
5. BOXX − BIL > 0. 6. Caída máxima del exceso mejor que −0,5%.
**Reserva:** 1, 2, 5 y 6.
Descriptivo: premio en USD por año cada USD 1.000, por año, alfa sobre SPY.

## Límites
Historia corta. Impuestos no contados (la ventaja que más se cita del fondo es fiscal, de EE.UU.).

## Si NO PASA
Cerrado: no se prueban otros fondos de cajas de opciones ni plazos.
