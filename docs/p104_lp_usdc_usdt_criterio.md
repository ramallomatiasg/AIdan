# P104 — Dar liquidez en el pool USDC/USDT 0,01% de Uniswap v3 contra la letra: criterio declarado ANTES de medir (4-dic-2026)

**Hipótesis:** proveer liquidez entre dos dólares cobra comisiones por un riesgo chico (que uno pierda la paridad) y eso
paga más que la letra. Tipo **A** (premio por riesgo, "seguro" como HLP en P57 pero sin apalancamiento). Prior BAJO:
prestar stablecoins en Aave (P50) pagó menos que la letra. Riesgos declarados: (a) el rendimiento de DefiLlama
(`apyBase`) es el PROMEDIO del pool (comisiones / TVL): un LP con rango más angosto cobra más, uno fuera de rango nada; se
asume el promedio y **sin rebalanceos** (optimista en costo); (b) hackeo del contrato/puente: no está en los datos;
(c) el precio diario de Yahoo no captura el mínimo intradía de un despegue.

## Datos (verificado antes de declarar: solo fechas y cantidad de filas, **ningún rendimiento mirado**)
- DefiLlama yields, `apyBase` diario (solo comisiones, sin incentivos): Ethereum 0,01% (`e737d721…`, 2022-03-27 →
  2026-12-05, 1687 filas) y Arbitrum 0,01% (`ba3fb5f5…`, 2023-06-11 → 2026-12-05, 1213 filas) → `.cache_p104/`.
- Yahoo `USDC-USD` y `USDT-USD` (cierre diario). Letra FRED `DTB3` (cache de P50).

## Modelo (fijo)
- Valor del LP: retorno diario = (1 + apyBase/100/365) × m(t)/m(t−1) − 1, con m = **mínimo** entre el precio de USDC y el
  de USDT (en un rango angosto, el LP termina con todo en la moneda que se despega: pesimista).
- Gas: entrada + salida una vez por año con capital de **USD 1.000**: USD 40 en Ethereum, USD 1 en Arbitrum, restado del
  rendimiento anual (4% y 0,1% por año). Letra diaria = DTB3/365.

## Muestra
- **Descubrimiento:** hasta 31-dic-2024 (Ethereum desde 2022-03-27, Arbitrum desde 2023-06-11). **Reserva:** 2025-01 →
  2026-11, solo si pasa.

## Criterios
1. Ethereum: exceso anual neto de gas sobre la letra > 0. 2. Ethereum: CI95 bootstrap (bloques de 30 días) del exceso
neto: inferior > 0. 3. Ethereum: exceso neto > 0 en las dos mitades. 4. Arbitrum: exceso neto > 0 (otra red, mismo
contrato). 5. Caída máxima del LP en Ethereum mejor que −5% (con el despegue de USDC de mar-2023 adentro).
**Reserva:** 1, 2 y 4.

## Si PASA
No se activa: reserva y propuesta al user (posición única, capital chico, peor caso en USD).
## Si NO PASA
Cerrado el LP entre stablecoins: no se prueban otros pools (DAI, 0,05%), otras redes, Curve ni rangos.
