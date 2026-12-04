# P100 — Prima por plazo del Tesoro (ACM, Fed de Nueva York) → bonos intermedios: criterio declarado ANTES de medir (3-dic-2026)

**Hipótesis:** la prima por plazo es lo que se cobra por bancarse el riesgo de tasa; cuando está alta, los bonos rinden
más que la letra los meses siguientes (Adrian, Crump & Moench 2013) ⇒ estar en bonos intermedios solo con prima alta
mejora el riesgo/retorno contra tenerlos siempre. Tipo **A** (premio por riesgo), otra clase de activo que la cartera
actual (cripto). Riesgos declarados: (a) 1992-2008 son años de tasas bajando: cualquier regla que esté en bonos gana
contra la letra; por eso la comparación es contra VFITX siempre, no contra la letra; (b) **el modelo ACM se estima con
toda la muestra** ⇒ la serie de la prima usa información futura en sus parámetros (no en el dato del mes); límite
declarado.

## Datos (verificado antes de declarar: solo fechas y cantidad de filas, **ningún valor ni retorno mirado**)
- `ACMTermPremium.xls` (NY Fed, hoja "ACM Monthly", columna `ACMTP10`, fin de mes jun-1961 → nov-2026, 786 filas) →
  `.cache_p100/acm_tp10_monthly.csv`.
- VFITX (Vanguard Tesoro intermedio, Yahoo ajustado, 28-oct-1991 → 2-dic-2026), letra FRED `DTB3` (cache de P50).

## Regla (fija)
- Al cierre del mes m (el dato de fin de mes se conoce ese día): si ACMTP10(m) está **por encima de la mediana** de los
  120 meses anteriores (mínimo 60) ⇒ mes siguiente 100% VFITX; si no, 100% letra.
- **Costo:** 0,05% por cambio (pesimista 0,10%). Sharpe del exceso mensual sobre la letra × √12. Comparación: VFITX.

## Muestra
- **Descubrimiento:** dic-1991 → dic-2008. **Reserva:** ene-2009 → nov-2026, solo si pasa.

## Criterios (los 6 de P93-P99, `evaluate` de `backtest_p93_ebp_sp500.py`)
1. Sharpe regla − Sharpe VFITX > 0. 2. CI95 bootstrap en bloques de 6 meses: inferior > 0. 3. > 0 en las dos mitades.
4. > 0 con costo pesimista. 5. Exceso medio de VFITX sobre la letra: dentro > fuera. 6. Sharpe > p95 de 1000 reglas al
azar con la misma probabilidad de estar dentro. **Reserva:** 1, 2 y 6.

## Si PASA
No se activa: reserva y propuesta al user (ETF de bonos intermedios, mensual, entra con $500).
## Si NO PASA
Cerrada la prima por plazo como señal de timing: no se prueban otros plazos (2, 5 años), cuantiles, ventanas ni TLT.
