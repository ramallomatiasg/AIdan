# P141 — Bonos atados a la inflación contra los comunes (ETF TIP): criterio declarado ANTES de medir (29-dic-2026)

**Hipótesis:** los TIPS se negocian menos que el bono común y pagan de más por eso (Fleckenstein, Longstaff y Lustig 2014). Tipo **A-B**.
**Prior:** bajo a moderado. El premio del paper sale de cubrir la inflación con swaps, que acá no se puede: DBC es una cobertura tosca, así que
lo que se mide también incluye inflación sorpresa.

## Datos (verificado: solo descarga y fechas, **ningún retorno mirado**)
Yahoo, cierre ajustado diario: TIP (desde 5-dic-2003), IEF, SPY y DBC (**desde 6-feb-2006**) → `.cache_p141/`. Letra: FRED DTB3 (`.cache_p50/`).
**Cambio contra la cola:** el descubrimiento arranca en mar-2006 y no en 2004, porque antes no hay DBC.

## Regla (fija)
- Comprar TIP y cubrir tasas (IEF) e inflación esperada (DBC) con los betas de la regresión de retornos mensuales en exceso de la letra.
  **Betas solo del descubrimiento**, congelados.
- **Costo:** 0,05% por mes; pesimista 0,10%.

## Muestra
Descubrimiento mar-2006 → dic-2014. Reserva ene-2015 → nov-2026, solo si pasa.

## Criterio de PASA (los 6, en el descubrimiento)
1. Alfa neto > 0. 2. CI95 bootstrap en bloques de 6 meses, inferior > 0. 3. > 0 en las dos mitades. 4. Pesimista > 0.
5. Caída máxima de la pieza cubierta mejor que −10%. 6. Alfa neto > 0 agregando SPY a la regresión. **Reserva:** 1, 2 y 5.
Descriptivo: exceso de TIP sin cubrir, betas, por año, peor mes, Sharpe.

## Si NO PASA
Cerrado: no se prueban otros plazos (VTIP, STIP, LTPZ), otras coberturas ni ventanas.
