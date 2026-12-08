# P108 — "Ángeles caídos": ANGL contra HYG, criterio declarado ANTES de medir (7-dic-2026)

**Hipótesis:** los fondos de grado de inversión TIENEN que vender un bono cuando lo bajan a high yield y el precio cae de
más; después se recupera (Ambrose, Cai & Helwege 2012). El ETF ANGL (desde abr-2012) tiene justo esos bonos. Tipo **B**
(venta forzada por regla, no un patrón de precio). Riesgos declarados: (a) ANGL tiene otra duración y otra calidad que HYG
⇒ parte del diferencial es otro riesgo; por eso el criterio 5 le saca el beta a SPY y a IEF; (b) historia corta
(~6,5 años de descubrimiento).

## Datos (verificado antes de declarar: solo la descarga, **ningún retorno mirado**)
- Yahoo, cierre ajustado diario (retorno total) de ANGL, HYG, IEF, SPY → `.cache_p108/`. FRED DTB3 como letra.

## Regla (fija)
- Cada fin de mes: largo ANGL, corto HYG, pesos iguales (1 contra 1). Retorno del mes = r(ANGL) − r(HYG) del mes siguiente.
- **Costo:** 0,10% por mes (0,05% por lado en las dos patas, rebalanceo completo, conservador); pesimista 0,20%.
- Sin parámetros que elegir.

## Muestra
- **Descubrimiento:** retornos de mayo-2012 → dic-2018. **Reserva:** ene-2019 → nov-2026, solo si pasa.

## Criterios (descubrimiento)
1. Retorno medio mensual neto > 0. 2. CI95 bootstrap en bloques de 6 meses: inferior > 0. 3. > 0 en las dos mitades.
4. > 0 con costo pesimista. 5. Alfa neto de la regresión del diferencial sobre r(SPY) y r(IEF) (OLS, mismo bootstrap en
bloques): media neta del alfa > 0 y CI95 inferior > 0. **Reserva:** 1, 2 y 5.
Descriptivo (no decide): ANGL solo contra HYG solo (Sharpe), betas.

## Si PASA
No se activa: reserva y propuesta al user (con $500 sería solo largo ANGL, que no tiene el mismo perfil; se mediría aparte).
## Si NO PASA
Cerrado: no se prueban otros ETFs de bonos caídos, otras duraciones, mezclas HYG/IEF ni ventanas.
