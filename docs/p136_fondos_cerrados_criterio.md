# P136 — Fondos cerrados con descuento grande (Pontiff 1995): criterio declarado ANTES de medir (25-dic-2026)

**Hipótesis:** los minoristas venden estos fondos por miedo o impuestos y el precio cae por debajo de lo que el fondo tiene
adentro; los grandes no lo arbitran por tamaño. El que compra el descuento inusual cobra cuando se cierra. Tipo **B**.
**Prior:** moderado en bruto (muy documentado), dudoso después de puntas.

## Datos (verificado: solo descarga, fechas y splits; **ningún retorno ni descuento mirado**)
Lista fija de 137 fondos de EE.UU. en `tools/fetch_p134_p136_cache.py` (municipales, bonos, acciones), armada antes de bajar nada.
107 tienen precio y valor de cartera diario en Yahoo (`.cache_p136/`). Se excluyen los que tienen distinta cantidad de splits en
el precio y en la cartera (el descuento quedaría mal). **Sesgo declarado:** lista de fondos vivos hoy; faltan los liquidados o
fusionados. Las dos patas (elegidos y promedio) lo comparten.

## Regla (fija)
- U = última rueda del mes, P = la anterior. Descuento = precio / valor de cartera − 1 en P (sin ajustar), **ejecutable en U**.
- Señal = descuento en P menos su promedio diario de las 252 ruedas previas (mínimo 200 datos). Fondo fuera del mes si el
  descuento está fuera de [−50%, +100%] o si la cartera tiene más de 7 días.
- En cada uno de los 3 tipos (mínimo 5 fondos), se compra el 20% con la señal más baja (redondeado, mínimo 1); peso igual entre
  todos los elegidos; un mes, del cierre de U al siguiente, con dividendos.
- **Comparación:** promedio de todos los fondos del mes, con el mismo peso por tipo que los elegidos.
- **Costo:** 0,20% por lado sobre la rotación real; pesimista 0,35%. La comparación no paga costo.
- **Control:** elegidos al azar, misma cantidad por tipo (1.000).

## Muestra
Descubrimiento ene-2005 → dic-2014. Reserva ene-2015 → nov-2026, solo si pasa.

## Criterio de PASA (los 6, en el descubrimiento)
Sobre elegidos − comparación, por mes: 1. Neto > 0. 2. CI95 bootstrap en bloques de 6 meses, inferior > 0. 3. > 0 en las dos
mitades. 4. Pesimista > 0. 5. Bruto > p95 del control al azar.
6. Como pieza (solo se puede comprar, no vender la comparación): alfa neto de los elegidos sobre SPY e IEF, en exceso de la
letra, > 0. **Reserva:** 1, 2, 5 y 6.
Descriptivo: exceso sobre la letra, peor mes, caída máxima, rotación, resultado por tipo.

## Si PASA
Reserva y propuesta. No se activa. ## Si NO PASA
Cerrado: no se prueban otros cortes, ventanas del promedio ni listas de fondos.
