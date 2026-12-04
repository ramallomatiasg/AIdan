# P99 — Emisión neta de acciones de las empresas (Fed Z.1) → S&P 500: criterio declarado ANTES de medir (3-dic-2026)

**Hipótesis:** las empresas emiten acciones cuando están caras y las recompran cuando están baratas (Baker & Wurgler
2000; Boudoukh et al. 2007) ⇒ con emisión neta alta, el índice rinde menos los meses siguientes; estar en la letra en
esos meses mejora el riesgo/retorno contra tener el índice siempre. Tipo **C** (decisión de los que más saben del valor,
no el precio). **Advertencia declarada:** es otra regla "salir del índice" sobre un período que se cruza con P93/P95/P98
(las tres con el CI cruzando cero). Ya estaba en la cola antes de esa regla; se corre igual, pero un PASA en
descubrimiento se lee con esa familia en mente.

## Datos (verificado antes de declarar: solo fechas y cantidad de filas, **ningún valor ni retorno mirado**)
- FRED `BOGZ1FU103164103Q` (empresas no financieras; acciones; pasivo, transacciones trimestrales sin desestacionalizar,
  304 filas 1946-T4 → 2026-T2) y `NCBEILQ027S` (mismo rubro, saldo a valor de mercado, 305 filas), en `.cache_p99/`.
- VFINX (Yahoo ajustado, 1980-01 → 2026-12), letra FRED `DTB3` (cache de P50).
- **Límite declarado:** FRED trae el dato REVISADO, no el que se conocía en su momento.

## Regla (fija)
- Disponibilidad: el Z.1 sale ~10 semanas después del trimestre ⇒ un trimestre que termina en el mes e se usa recién al
  cierre del mes **e+3**.
- I = suma de las transacciones de los últimos 4 trimestres / saldo del último trimestre.
- Si I está **por encima de la mediana** de los I anteriores (hasta 40 trimestres; mínimo 20) ⇒ mes siguiente 100%
  letra; si no, 100% VFINX.
- **Costo:** 0,05% por cambio (pesimista 0,10%). Sharpe del exceso mensual sobre la letra × √12. Comparación: VFINX.

## Muestra
- **Descubrimiento:** ene-1981 → dic-2002. **Reserva:** ene-2003 → nov-2026, solo si pasa.

## Criterios (los 6 de P93-P98, `evaluate` de `backtest_p93_ebp_sp500.py`)
1. Sharpe regla − Sharpe VFINX > 0. 2. CI95 bootstrap en bloques de 6 meses: inferior > 0. 3. > 0 en las dos mitades.
4. > 0 con costo pesimista. 5. Exceso medio de VFINX sobre la letra: dentro > fuera. 6. Sharpe > p95 de 1000 reglas al
azar con la misma probabilidad de estar dentro. **Reserva:** 1, 2 y 6.

## Si PASA
No se activa: reserva y propuesta al user (ETF del índice, trimestral, entra con $500).
## Si NO PASA
Cerrada la emisión neta como señal: no se prueban otras ventanas, cuantiles, el nivel sin normalizar ni las recompras
solas.
