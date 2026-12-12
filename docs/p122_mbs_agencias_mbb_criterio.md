# P122 — MBS de agencias (MBB), criterio declarado ANTES de medir (11-dic-2026)

**Hipótesis:** el tenedor de un MBS le vendió al deudor la opción de precancelar ⇒ cobra un premio por esa convexidad
negativa, con garantía del gobierno (no es crédito). Si es un premio propio, el exceso de MBB sobre la letra no se explica
con bolsa (SPY) ni con plazo (IEF). Tipo **A**. Riesgo declarado: 2022 fue muy malo para los MBS.

## Datos (verificado antes de declarar: solo la descarga, **ningún retorno mirado**)
- Yahoo cierre ajustado diario: MBB (desde mar-2007), SPY, IEF → `.cache_p122/`. FRED DTB3 como letra (`.cache_p50`).

## Regla (fija)
- Retornos mensuales en exceso sobre la letra. Regresión OLS del exceso de MBB sobre el exceso de SPY y de IEF;
  **betas SOLO de descubrimiento**, congelados para la reserva. Estrategia = largo MBB, corto beta_SPY·SPY + beta_IEF·IEF.
- **Costo:** 0,05% por mes; pesimista 0,10%.

## Muestra
- **Descubrimiento:** retornos de abr-2007 → dic-2016. **Reserva:** ene-2017 → nov-2026, solo si pasa.

## Criterios (descubrimiento)
1. Alfa neto mensual > 0. 2. CI95 bootstrap en bloques de 6 meses: inferior > 0. 3. > 0 en las dos mitades.
4. > 0 con costo pesimista. **Reserva:** 1 y 2.
Descriptivo (no decide): exceso de MBB sin cubrir, MBB − IEF, Sharpe de MBB/IEF/SPY, peor mes y caída máxima de MBB.

## Si PASA
No se activa: reserva y propuesta al user.
## Si NO PASA
Cerrado: no se prueban VMBS, GNMA, otras coberturas ni ventanas.
