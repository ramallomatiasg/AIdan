# P130 — Carry del peso argentino en dólares (plazo fijo contra el dólar CCL), criterio declarado ANTES de medir (15-dic-2026)

**Hipótesis:** quien se queda en pesos cobra por bancarse una devaluación de golpe (carry de moneda emergente,
Lustig-Verdelhan, Burnside). Si el premio existe, pasar dólares a pesos por CCL, hacer plazo fijo y volver al dólar CCL
rinde en promedio más que la letra de EE.UU. Tipo **A**. Riesgo declarado: las devaluaciones (2014, 2018-19, 2023)
pueden comerse años de tasa; el perfil esperado es el de vender un seguro (muchos meses chicos a favor, pocos grandes en
contra).

## Datos (verificado antes de declarar: solo la descarga y que el CCL implícito da valores plausibles, **ningún retorno
de la estrategia mirado**)
- Tasa: BCRA API v4, variable 1189 "Tasa de interés de depósitos a plazo fijo en pesos" (% TNA, diaria desde 2003).
- Dólar CCL implícito = cierre CRUDO de GGAL.BA × 10 / cierre crudo de GGAL (ADR, 1 ADR = 10 acciones), Yahoo.
  Control de sanidad: 2,86 (jun-03), 14,79 (dic-15), 945 (dic-23) — coinciden con el CCL conocido. Proxy declarado.
- Letra: FRED DTB3 (`.cache_p50/dtb3.json`). Todo en `.cache_p130/`.

## Regla (fija)
- Fechas = último día de cada mes con precio de GGAL.BA y GGAL el mismo día. En la fecha t: dólares → pesos a CCL_t,
  plazo fijo a la tasa r_t de ese día (factor 1 + r_t/100 × días/365, días reales hasta la fecha t+1), en t+1 pesos →
  dólares a CCL_{t+1}. Exceso mensual = retorno en USD − letra (DTB3_t × días/360).
- **Versión A (siempre en pesos):** costo 0,5% (ida y vuelta del CCL) una sola vez al entrar; no se rota.
- **Versión B (con filtro):** en pesos solo si la tasa mensual r_t/12 supera la suba promedio mensual del CCL de los 3
  meses previos (tasa real esperada > 0, con datos hasta t); si no, en la letra. Costo 0,5% por cada entrada a pesos
  (ida y vuelta).
- **Pesimista:** costo 1% en lugar de 0,5%, y en la versión A además 0,5% cada 12 meses.

## Muestra
- **Descubrimiento:** retornos feb-2003 → dic-2014. **Reserva:** ene-2015 → nov-2026, solo si pasa.

## Criterios (descubrimiento, por versión)
1. Exceso neto mensual medio > 0. 2. CI95 bootstrap en bloques de 6 meses: inferior > 0. 3. > 0 en las dos mitades.
4. > 0 con el costo pesimista.
**PASA** si alguna versión cumple las 4 (dos intentos declarados ⇒ la reserva es obligatoria antes de llevarlo al user).
**Reserva:** 1 y 2 de la versión que pasó.
Descriptivo (no decide): % de meses positivos, ganancia media de un mes bueno / pérdida media de un mes malo (cuántos
meses malos cubre uno bueno), peor mes y caída máxima, peor mes con USD 500.

## Si PASA
No se activa: reserva y propuesta al user.
## Si NO PASA
Cerrado: no se prueban caución, LECAP, otras tasas, otros filtros ni otro dólar.
