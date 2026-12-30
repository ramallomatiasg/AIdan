# P146 — Bonos cortos apalancados contra largos: criterio declarado ANTES de medir (29-dic-2026)

**Hipótesis:** el que no puede apalancarse compra bonos largos y los encarece; el corto paga más por unidad de riesgo (Frazzini & Pedersen
2014). Tipo **A**. **Prior:** moderado en el descubrimiento (el paper lo midió en esos años, así que no es evidencia nueva); bajo después.
**Entra hoy porque P144 no se puede medir** (la SEC no entrega los documentos de las ofertas sin declarar un contacto).

## Datos (verificado: solo descarga y fechas, **ningún retorno mirado**)
FRED DGS1, DGS2, DGS7, DGS10 (el de 2 años desde 1-jun-1976) y Yahoo SHY e IEF (desde 30-jul-2002) → `.cache_p146/`. Letra: DTB3.

## Regla (fija)
- Retorno mensual de un bono a la par de 2 y de 10 años: se compra al rendimiento del último día del mes y se valúa un mes después con un mes
  menos de plazo, al rendimiento interpolado (entre 1 y 2 años; entre 7 y 10), cupón semestral con el interés corrido.
- Exceso de cada uno sobre la letra. **Razón L** = volatilidad del de 10 / la del de 2, con los 36 meses previos (sin el mes operado), tope 6.
- **Resultado = L × exceso(2) − exceso(10) − financiación − costo**, por unidad de bono a 10 años.
- **Financiación** sobre lo prestado: (L − 1) × 0,30% por año; pesimista (L − 1) × 1%. **Costo** 0,02% por mes; pesimista 0,05%.

## Muestra
Descubrimiento jul-1979 → dic-2002. Reserva ene-2003 → nov-2026, solo si pasa, y ahí además con SHY e IEF (ago-2005 en adelante).

## Criterio de PASA (los 6, en el descubrimiento)
1. Neto medio > 0. 2. CI95 bootstrap en bloques de 6 meses, inferior > 0. 3. > 0 en las dos mitades. 4. Pesimista > 0.
5. Alfa neto sobre el exceso del bono a 10 años > 0 (que no sea una apuesta a la baja de tasas). 6. Caída máxima mejor que −20%.
**Reserva:** 1, 2, 4 y 6, y además neto con SHY/IEF > 0.
Control del tool: bono con rendimiento fijo da el rendimiento; premio sintético cero no pasa, con premio pasa.
Descriptivo: L media y rango, volatilidad, por año.

## Límites
Rendimientos de curva interpolada, no precios operados. Con USD 1.000 solo se podría con ETF y margen o futuros de rendimiento chicos.

## Si NO PASA
Cerrado: no se prueban otros plazos, ventanas de volatilidad, topes ni países.
