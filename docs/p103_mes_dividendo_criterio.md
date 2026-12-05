# P103 — Prima del mes de dividendo (Hartzmark & Solomon 2013) en el S&P 100: criterio declarado ANTES de medir (4-dic-2026)

**Hipótesis:** los inversores que buscan dividendo compran antes de cobrarlo ⇒ las acciones rinden más en el mes en que se
espera su dividendo. Tipo **B** (demanda de un grupo de inversores, no un patrón de precio). El "mes esperado" se predice
con lo público: la acción tuvo fecha ex-dividendo en el mismo mes del año anterior. Riesgos declarados: (a) **sesgo de
supervivencia**: composición ACTUAL del S&P 100 (101 tickers, Wikipedia 4-dic-2026) para todo el período; afecta a las dos
patas, pero las sobrevivientes que pagan dividendo puede que se parezcan entre sí; (b) el efecto publicado se puede haber
arbitrado; (c) el corto en acciones necesita margen.

## Datos (verificado antes de declarar: solo la descarga, **ningún retorno mirado**)
- Yahoo, por ticker: cierre ajustado diario (incluye dividendos ⇒ retorno total) y fechas ex-dividendo (`events=div`)
  → `.cache_p103/`. La cantidad de tickers con datos se reporta en la corrida.

## Regla (fija)
- Al cierre del último día hábil del mes m−1: grupo LARGO = acciones con precio ese día y con **al menos una fecha
  ex-dividendo en el mes calendario m del año anterior** (m−12); grupo CORTO = el resto de las acciones con precio que
  tienen historia de al menos 13 meses. Pesos iguales dentro de cada pata; retorno del mes = media(LARGO) − media(CORTO).
  Mes válido solo si cada pata tiene ≥ 10 acciones.
- **Costo:** 0,05% por unidad de rotación (Σ|Δpeso| de las dos patas, pesos de 1 por pata); pesimista 0,10%.

## Muestra
- **Descubrimiento:** meses ene-2001 → dic-2012. **Reserva:** ene-2013 → nov-2026, solo si pasa.

## Criterios
1. Retorno medio mensual neto > 0. 2. CI95 bootstrap en bloques de 6 meses: inferior > 0. 3. > 0 en las dos mitades.
4. > 0 con costo pesimista. 5. Media bruta > p95 de 1000 carteras al azar (cada mes, la misma cantidad de acciones en la
pata larga elegidas al azar entre las elegibles). **Reserva:** 1, 2 y 5.
Descriptivo (no decide): pata larga sola contra el promedio de las elegibles.

## Si PASA
No se activa: reserva y, si pasa, propuesta al user (con capital chico solo la pata larga sería practicable; se mediría
aparte).
## Si NO PASA
Cerrado el mes de dividendo: no se prueban otros universos (S&P 500), la predicción por 3/6/9 meses ni solo la pata larga.
