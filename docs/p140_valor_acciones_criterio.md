# P140 — Acciones baratas contra caras (IWD/IWF e IWN/IWO): criterio declarado ANTES de medir (29-dic-2026)

**Hipótesis:** las acciones baratas pagan un premio porque son de empresas en problemas (Fama y French 1993). Tipo **A**.
**Prior:** el descubrimiento arranca con la caída de las puntocom, que favorece a las baratas; por eso se agrega el criterio 6. La década de
2010 fue mala para las baratas y cae en la reserva (sabido de antemano por la literatura, no medido acá).

## Datos (verificado: solo descarga y fechas, **ningún retorno mirado**)
Yahoo, cierre ajustado diario: IWD, IWF (desde 26-may-2000), IWN, IWO (desde 28-jul-2000), SPY → `.cache_p140/`. Letra: FRED DTB3
(`.cache_p50/`).

## Regla (fija)
- Cada mes: mitad en grandes (compra IWD, vende IWF) y mitad en chicas (compra IWN, vende IWO), mismo monto por pata.
- Regresión de esa diferencia sobre el exceso de SPY; se cubre con esa beta. **Beta solo del descubrimiento**, congelada.
- **Costo:** 0,05% por mes; pesimista 0,15% (suma el alquiler de los ETF vendidos).

## Muestra
Descubrimiento sep-2000 → dic-2012. Reserva ene-2013 → nov-2026, solo si pasa.

## Criterio de PASA (los 7, en el descubrimiento)
1. Alfa neto medio > 0. 2. CI95 bootstrap en bloques de 6 meses, inferior > 0. 3. > 0 en las dos mitades. 4. Pesimista > 0.
5. Grandes y chicas > 0 cada una. 6. Alfa neto > 0 sin los meses hasta dic-2002 (que no sea solo las puntocom).
7. Caída máxima mejor que −20%. **Reserva:** 1, 2 y 7.
Descriptivo: beta, por año, peor mes, Sharpe, y las baratas solas (IWD − SPY), que es lo único que entra sin vender en corto.

## Si NO PASA
Cerrado: no se prueban otros ETF de valor, solo grandes o solo chicas, otras coberturas ni ventanas.
