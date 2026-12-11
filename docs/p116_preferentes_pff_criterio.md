# P116 — Premio de las acciones preferentes (PFF sobre LQD), criterio declarado ANTES de medir (10-dic-2026)

**Hipótesis:** las preferentes son subordinadas a la deuda de la misma empresa y los bancos las emiten por regla de capital;
muchos fondos no pueden tenerlas ⇒ cobran un premio de subordinación y complejidad por encima de los bonos corporativos de
grado de inversión, que no es solo más bolsa o más duración. Tipo **A** (premio por riesgo).
Riesgo declarado: 2008-09 y mar-2020 caen muy fuerte; el ETF cobra 0,45%/año (ya neto en el precio ajustado).

## Datos (verificado antes de declarar: solo la descarga, **ningún retorno mirado**)
- Yahoo cierre ajustado diario (retorno total): PFF (desde 30-mar-2007), LQD, SPY, IEF → `.cache_p116/`. FRED DTB3 como letra
  (`.cache_p50/dtb3.json`, hasta 13-nov-2026; después se mantiene el último valor).

## Regla (fija)
- Retornos mensuales (último cierre de cada mes) en exceso sobre la letra. Serie base = exceso de PFF − exceso de LQD
  (largo PFF, corto LQD). Regresión OLS de esa serie sobre el exceso de SPY y de IEF; **betas estimados SOLO en
  descubrimiento** y congelados para la reserva. Estrategia = largo PFF, corto LQD, corto beta_SPY·SPY + beta_IEF·IEF.
- **Costo:** 0,05% por mes (rebalanceo de las patas); pesimista 0,10%.

## Muestra
- **Descubrimiento:** retornos de abr-2007 → dic-2016. **Reserva:** ene-2017 → nov-2026 (incluye 2020 y 2022), solo si pasa.

## Criterios (descubrimiento)
1. Alfa neto mensual (media de la serie cubierta, menos costo) > 0. 2. CI95 bootstrap en bloques de 6 meses: inferior > 0.
3. > 0 en las dos mitades. 4. > 0 con costo pesimista. **Reserva** (betas de descubrimiento): 1 y 2.
Descriptivo (no decide): exceso medio de PFF−LQD sin cubrir, Sharpe de PFF, LQD y SPY, betas, caída máxima de PFF.

## Si PASA
No se activa: reserva y propuesta al user (con $500 el corto de LQD/SPY/IEF no es trivial; se diría cómo).
## Si NO PASA
Cerrado: no se prueban otros ETFs de preferentes (PGX, PFFD), otras coberturas ni ventanas.
