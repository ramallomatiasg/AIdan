# P151 — Fondos cerrados municipales a fin de año (venta fiscal): criterio declarado ANTES de medir (1-ene-2027)

**Hipótesis:** los tenedores son personas que venden en diciembre para descontar impuestos, sin mirar el precio; en enero rebota (Starks, Yong &
Zheng 2006). Vendedor obligado con fecha fija. Tipo **B**. **Prior:** moderado en bruto, dudoso después de puntas.

## Datos (verificado: solo fechas y splits, **ningún retorno mirado**)
- Los 27 fondos municipales de la lista fija de P136 (`.cache_p136/`, precio ajustado; todos desde 2003 o antes). Ya visto en P136: el retorno de
  estos fondos por su descuento, sin calendario. **Sesgo declarado:** son fondos vivos hoy.
- Vara: VWLTX (fondo municipal largo de Vanguard, desde 1980), porque MUB arranca recién en 2007. Letra: FRED DTB3 a rendimiento.

## Regla (fija)
- Compra al cierre de la última rueda hasta el 15 de diciembre; venta al cierre de la última rueda de enero. Peso igual entre los fondos.
- **Resultado del año** = retorno medio de los fondos − retorno de VWLTX − costo. Costo 0,30% ida y vuelta; pesimista 0,60%.
- **Control:** la misma ventana (del 15 de un mes al fin del siguiente) arrancando entre febrero y octubre del mismo año. Se sortea un mes por año,
  10.000 veces. Noviembre y enero quedan afuera porque se pisan con la ventana medida.

## Muestra (una operación por año)
Descubrimiento dic-2003 → ene-2015 (12 años). Reserva dic-2015 → ene-2026 (11 años), solo si pasa.

## Criterio de PASA (los 7, en el descubrimiento)
1. Media neta > 0. 2. Media bruta mayor que el p95 del control. 3. > 0 en las dos mitades. 4. Pesimista > 0. 5. Gana al menos el 70% de los años.
6. Media neta > 0 sin el mejor año (2008 puede pesar mucho). 7. Fondos − letra − costo > 0 (es lo que se cobra, sin vender la vara).
**Reserva:** 1, 2, 5, 6 y 7.
Descriptivo: cada año, diferencia contra MUB desde 2007, USD por año cada USD 1.000.

## Límites
12 y 11 operaciones: solo un efecto grande se distingue. Cierre, no puntas; en diciembre se negocia bastante.

## Si NO PASA
Cerrado: no se prueban otras fechas, listas ni tipos de fondo cerrado.
