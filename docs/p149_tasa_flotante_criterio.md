# P149 — Bono del Tesoro a tasa flotante (ETF USFR) contra la letra: criterio declarado ANTES de medir (30-dic-2026)

**Hipótesis:** el flotante a 2 años paga la tasa de la letra más un margen porque se negocia menos (Hartley & Jermann 2024), con el mismo deudor.
Tipo **A-B**. Uso: plata quieta. **Prior:** el margen es de 0,05% a 0,20% por año y la comisión del fondo es 0,15% ⇒ bajo.

## Datos (verificado: solo descarga y fechas, **ningún retorno mirado**)
Yahoo, cierre ajustado: USFR (4-feb-2014 → hoy), BIL, SPY → `.cache_p149/`. Letra: FRED DTB3 (`.cache_p148/`).

## Regla (fija)
- Exceso mensual de USFR sobre la letra, pasada a rendimiento (365d/(360 − 91d)) y acumulada por día calendario, igual que P148.
- Costo 0,01% por mes; pesimista 0,03%. Segunda vara: BIL, sin costo para ninguno.

## Muestra
Descubrimiento mar-2014 → dic-2019. Reserva ene-2020 → nov-2026, solo si pasa.

## Criterio de PASA (los 6, en el descubrimiento)
1. Neto medio sobre la letra > 0. 2. CI95 bootstrap en bloques de 6 meses, inferior > 0. 3. > 0 en las dos mitades. 4. Pesimista > 0.
5. USFR − BIL > 0. 6. Caída máxima del exceso mejor que −0,3%.
**Reserva:** 1, 2, 5 y 6.
Descriptivo: premio en USD por año cada USD 1.000, por año, alfa sobre SPY.

## Límites
En los primeros años el fondo era chico y se negociaba poco: el cierre puede tener ruido.

## Si NO PASA
Cerrado: no se prueban TFLO ni otros flotantes.
