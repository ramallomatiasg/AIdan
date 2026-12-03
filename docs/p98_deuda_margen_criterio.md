# P98 — Deuda de margen de los minoristas (FINRA) → S&P 500: criterio declarado ANTES de medir (2-dic-2026)

**Hipótesis:** cuando la deuda de margen crece muy rápido hay euforia apalancada y el mercado queda expuesto a ventas
forzadas (llamadas de margen) ⇒ salir del S&P 500 cuando el crecimiento anual de la deuda de margen está en el 20% más
alto de su historia reciente mejora el riesgo/retorno contra tener SPY siempre. Tipo **B** (posicionamiento /
apalancamiento, no el precio). Riesgo declarado: la deuda de margen sube CON el precio ⇒ puede ser momentum disfrazado
(salir en las subas fuertes); el criterio 5 lo mira.

## Datos (verificado antes de declarar: solo fechas y cantidad de filas, **ningún valor ni retorno mirado**)
- FINRA `margin-statistics.xlsx` (hoja "Customer Margin Balances", columna "Debit Balances in Customers' Securities
  Margin Accounts", mensual 1997-01 → 2026-10, 358 filas, `.cache_p98/margin-statistics.xlsx`).
- SPY (cierre ajustado diario de Yahoo, 29-ene-1993 → 1-dic-2026, `.cache_p98/SPY.json`).
- Letra: FRED `DTB3` (cache de P50).

## Regla (fija)
- Disponibilidad: FINRA publica el mes q a mediados del mes q+1 ⇒ al cierre del mes m se usa el dato del mes **m−2**
  (conservador, como estaba en la cola).
- G = deuda(m−2)/deuda(m−14) − 1. Si G está **por encima del percentil 80** de los G anteriores (hasta 120 = 10 años;
  mínimo 36) ⇒ mes siguiente 100% letra; si no, 100% SPY.
- **Costo:** 0,05% por cambio (pesimista 0,10%). Sharpe = media/desvío del exceso mensual sobre la letra × √12.
- **Comparación:** SPY siempre.

## Muestra
- **Descubrimiento:** primer mes con 36 G previos (~abr-2001) → dic-2011. **Reserva:** ene-2012 → nov-2026, solo si pasa.

## Criterios (descubrimiento; PASA = los 6, mismos que P93-P95, `evaluate` de `backtest_p93_ebp_sp500.py`)
1. Sharpe regla − Sharpe SPY > 0.
2. CI95 de esa diferencia por bootstrap en bloques de 6 meses (5000): inferior > 0.
3. Diferencia > 0 en las dos mitades cronológicas.
4. Diferencia > 0 con el costo pesimista.
5. Exceso medio de SPY sobre la letra en los meses DENTRO > en los meses FUERA.
6. **Control al azar:** 1000 reglas dentro cada mes con la misma probabilidad (mismo costo): Sharpe de la regla > p95.

**Reserva:** criterios 1, 2 y 6.

## Si PASA
No se activa. Reserva y propuesta al user (ETF del S&P 500, mensual, entra con $500).
## Si NO PASA
Cerrada la deuda de margen como señal: no se prueban otros percentiles, ventanas (6, 24 meses), nivel sobre PBI ni los
saldos acreedores de la misma planilla.
