# P57b — seguimiento en papel del vault HLP de Hyperliquid: criterio declarado ANTES de juntar (11-dic-2026)

**Qué es:** un depósito VIRTUAL de USD 1.000 en el vault HLP (`0xdfc24b077bc1425ad1dea75bcb6f8158e10df303`), valuado
con la serie pública del propio vault. No se deposita nada, no hay cuenta ni claves. Pedido del user (11-dic): "armalo".

**Por qué:** P57 pasó descubrimiento y reserva con la serie de ~14 días, que no ve caídas dentro del tramo (el
episodio JELLY de mar-2025 casi no aparece) y cuyo rendimiento venía bajando (141% → 44% → 17% → 11%/año).
El papel mide lo que la serie de P57 no podía: el rendimiento DÍA A DÍA y las caídas intradiarias, hacia adelante.

## Datos y cálculo (fijos)
- Cada corrida (tarea diaria `aidan-shadow-hlp`, 06:15 AR): `info` → `vaultDetails`, ventana `week`
  (~65 puntos cada ~2,6 h). Cada par de puntos consecutivos de UNA misma respuesta da un tramo
  `r = Δpnl / valor al inicio` (el pnl de la ventana arranca en 0 en cada respuesta, por eso nunca se restan puntos
  de dos respuestas distintas). Los tramos se encadenan sin solaparse (orden por inicio, se toma el siguiente que
  empieza en o después del fin del anterior).
- Arranque: el 1er día también se guarda la ventana `month` (30 días hacia atrás) como historia marcada
  `backfill`; **la lectura usa solo lo juntado hacia adelante** (desde el 11-dic-2026).
- Libro: USD 1.000 al inicio, menos USD 1 de retiro al final (comisión de retiro de HL). Letra: FRED `DTB3` diaria.

## Lectura ~11-mar-2027 (90 días) — PASA si se cumplen las 4
1. Rendimiento anualizado − letra media del período > **+2 puntos** (por debajo no compensa el riesgo de exchange).
2. Caída máxima de la cuota (con los tramos de ~2,6 h) < **5%**.
3. Peor día (24 h) > **−2%**.
4. Días positivos ≥ 60%.

**Si PASA:** propuesta al user de depositar un monto que acepte perder entero (USD 100-200). **Si NO PASA:** se cierra
el HLP; no se prueban otros vaults de HL. **Corte temprano:** si en cualquier momento la caída supera 10%, el reporte
lo marca y se cierra sin esperar.
