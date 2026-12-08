# P105 — Ser la contraparte de los traders de perpetuos con JLP (Jupiter), cubierto: criterio declarado ANTES de medir (7-dic-2026)

**Enmienda de diseño antes de medir (declarada acá):** la propuesta original incluía GLP de GMX y "pesos publicados" de la
canasta. (a) El precio de GLP **no incluye** el 70% de las comisiones (se pagan aparte en ETH/esGMX) ⇒ medirlo por precio
sesga en contra y no hay serie gratuita de esas recompensas ⇒ **GLP queda fuera**. (b) No hay serie gratuita de los pesos
históricos de JLP ⇒ en vez de pesos se usa una **regresión** del retorno diario de JLP sobre SOL, ETH y BTC (betas fijados
en el descubrimiento): lo que queda (alfa) = comisiones + PnL de los traders + la parte estable, lo que cobraría un LP
que cubre el riesgo de precio con perpetuos. Lo único mirado antes: primer y último precio de JLP en la descarga (1,47 →
3,65 hasta mar-2025).

**Hipótesis:** JLP cobra comisiones y es contraparte de los traders (que en promedio pierden) ⇒ el alfa cubierto es
positivo. Tipo **A** (premio por ser contraparte). Riesgos declarados: hackeo/manipulación del pool, costo de la cobertura
(funding y comisiones de perpetuos), betas que cambian con los pesos del pool.

## Datos (verificado antes de declarar: solo la descarga)
- JLP: precio diario de CoinGecko vía DefiLlama (22-nov-2023 → hoy), `.cache_p105/JLP.json`. SOL-USD, ETH-USD, BTC-USD de
  Yahoo. La cobertura (1 cierre diario UTC) es la misma para todos.

## Regla (fija)
- r_jlp(t) = a + b_sol·r_sol + b_eth·r_eth + b_btc·r_btc + e (OLS diario, **betas estimados solo en el descubrimiento** y
  aplicados fijos en la reserva).
- Retorno cubierto diario = r_jlp − Σ b_i·r_i. **Costo:** 0,05% por semana del nocional cubierto (rebalanceo de la
  cobertura, Σ|b_i|); sin costo de funding en el principal (puede ser a favor o en contra); **pesimista:** además −10% anual
  de funding sobre el nocional cubierto.
- Es una medida del alfa, no un retorno de cartera: el nocional del LP se mide aparte.

## Muestra
- **Descubrimiento:** 1-dic-2023 → 31-dic-2024. **Reserva:** 1-ene-2025 → 30-nov-2026, solo si pasa.

## Criterios (descubrimiento)
1. Alfa cubierto neto anualizado > 0. 2. CI95 bootstrap en bloques de 14 días: inferior > 0. 3. > 0 en las dos mitades.
4. > 0 con el costo pesimista. 5. R² de la regresión ≥ 0,50 (si los 3 activos no explican el JLP, la cobertura no
representa lo que se cubre y el resultado no vale). **Reserva:** 1, 2 y 4.

## Si PASA
No se activa: reserva y propuesta al user (el pool de Solana + la cobertura en perpetuos exigen cuenta y código; con
$500-1.000 la comisión de la cobertura pesa).
## Si NO PASA
Cerrado: no se prueban otros pools, GLP, otras ventanas ni betas móviles.
