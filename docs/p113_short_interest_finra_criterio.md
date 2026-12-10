# P113 — Short interest de FINRA (días para cubrir) en el S&P 500, criterio declarado ANTES de medir (9-dic-2026)

**Hipótesis:** los que venden en corto están entre los inversores mejor informados (Boehmer, Jones & Zhang 2008); las
acciones con mucho corto rinden menos y las de poco corto rinden más, y la señal llega pública con ~1 semana de atraso.
Tipo **C** (información que el precio todavía no tiene).

## Datos (verificado antes de declarar: solo cobertura y descarga, **ningún retorno mirado**)
- **FINRA API pública** `consolidatedShortInterest` (sin cuenta): posición corta y volumen medio diario por acción, dos
  veces por mes. **Arranca el 29-dic-2017** (verificado: 215 fechas en JPM/XOM/KO/AAPL). La propuesta decía 2007-2026; el
  archivo gratis no llega ⇒ se cambia el período ANTES de medir.
- Universo: S&P 500 **actual** (Wikipedia, 502 tickers) ⇒ sesgo de supervivencia declarado (afecta a las dos patas).
- Precios: Yahoo cierre ajustado diario. → `.cache_p113/`.

## Señal (fija)
- **Días para cubrir = posición corta / volumen medio diario** (los dos de FINRA). No se usa short/float porque el float
  histórico no es gratis; días para cubrir predice al menos igual (Hong, Li, Ni, Scheinkman & Yan 2016). Sin parámetros.

## Regla (fija)
- Por cada fecha de liquidación S de FINRA: **entrada al cierre del primer día hábil ≥ S + 10 días corridos** (FINRA publica
  ~7 días hábiles después; 10 corridos es conservador), salida en la entrada siguiente.
- Acciones con precio en la entrada y en la salida y volumen medio > 0. Ordenar por días para cubrir: **largo el 10% más
  bajo, corto el 10% más alto**, pesos iguales.
- **Costo:** 0,05% por lado sobre la rotación REAL de cada pata (suma de |cambio de pesos|, medido, no elegido); pesimista
  0,10%. La primera formación paga la entrada completa.

## Muestra
- **Descubrimiento:** entradas de ene-2018 → dic-2021 (~96 períodos). **Reserva:** ene-2022 → nov-2026, solo si pasa.

## Criterios (descubrimiento)
1. Retorno medio neto por período del largo−corto > 0. 2. CI95 bootstrap en bloques de 6 períodos: inferior > 0.
3. > 0 en las dos mitades. 4. > 0 con costo pesimista. 5. Media bruta > p95 de 1.000 carteras al azar (mismos tamaños de
decil, mismas fechas). **Reserva:** 1, 2 y 5.
Descriptivo (no decide): solo la pata larga contra SPY (es lo único operable con capital chico, sin corto), y el decil alto
contra SPY.

## Si PASA
No se activa: reserva y propuesta al user (con $500 no se puede vender en corto 50 acciones; se mediría la pata larga aparte).
## Si NO PASA
Cerrado: no se prueban otros cortes (quintiles, short/float, cambio del short), otros universos ni otros rezagos.
