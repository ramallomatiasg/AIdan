# P132 — Reversión semanal entre acciones cuando hay miedo (Nagel 2012): criterio declarado ANTES de medir (25-dic-2026)

**Pregunta:** con el VIX alto, ¿comprar lo que más cayó en la semana y vender lo que más subió paga por dar liquidez?
Tipo **B**. **Prior:** bajo a moderado en 2000-2012 (incluye 2008), bajo después.

## Datos
`.cache_p113/` (Yahoo, cierres ajustados, composición ACTUAL del S&P 500) y `^VIX` (`.cache_p114/`, desde 1990). No se miró
ningún retorno. **Sesgo que juega a favor:** las que más caían en una crisis y hoy siguen en el índice son las que
sobrevivieron ⇒ un PASA valdría menos de lo que parece; un NO PASA es más firme.

## Regla
- U = última rueda de la semana, P = la rueda anterior a U. Señal con datos hasta P (ejecutable): retorno de cada acción desde
  el U previo hasta P. Mínimo 100 acciones.
- **Activa** si el VIX en P está por encima del percentil 80 de toda su historia hasta el día anterior a P.
- Largo el decil que más cayó, corto el que más subió, peso igual, del cierre de U al cierre del U siguiente. Si no, afuera.
- **Costo:** 0,10% por lado sobre la rotación real (incluye entrar y salir). Pesimista 0,15%.
- **Control A:** deciles al azar en las mismas semanas (1.000). **Control B:** la misma regla en las semanas no activas.

## Períodos
Descubrimiento 2000-2012; reserva 2013 → nov-2026, solo si pasa.

## Criterio de PASA (los 6, en el descubrimiento)
Sobre la serie de TODAS las semanas (las inactivas valen 0):
1. Media neta > 0.  2. CI95 bootstrap en bloques de 4 semanas (5000, semilla 20261225), inferior > 0.
3. > 0 en las dos mitades (por fecha).  4. Pesimista > 0.
5. Bruto por semana activa > p95 del control A.
6. Bruto por semana activa − bruto por semana no activa: CI95 inferior > 0 (es lo que dice la hipótesis).
**Reserva:** 1, 2, 5 y 6.

Descriptivo: cada pata contra SPY, cuánto aporta 2008-09, peor semana, caída máxima, semanas activas por año.

## Si NO PASA
Se cierra la reversión semanal entre acciones. No se prueban otros cortes de VIX, deciles ni plazos.
