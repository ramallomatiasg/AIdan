# AIdan 2 — cartera estable automática (diseño, 15-dic-2026)

> **Reemplazado el 15-dic-2026** por el diseño del repo nuevo (`F:\AIdan2\docs\diseno.md`).
> **Corrección:** la expectativa de "~5-7%/año, poco más que la letra" estaba mal. Los +4,9% (2025) y +2,1% (ene-oct 2026)
> son el rendimiento total de la cartera de 6, no lo que queda sobre la letra: en 2026 rindió MENOS que la letra (~4%).

**Decisión del user (15-dic-2026):** *"rearmemos AIdan desde 0 si hace falta meter un cambiazo, pero pongámonos de
objetivo final conseguir ese proyecto que funcione"*. Lo que tiene que funcionar es lo que pidió antes: **algo estable,
que dé positivo, nada kamikaze**, automatizable y con capital chico.

## Por qué el cambio
- El bot de EUR/USD no tiene ventaja: 801 trades, 37,6% de acierto, −$594. Ninguna señal de precio dentro del día le
  gana al costo (Fases 2-6, ~130 propuestas). Lo que falla es la idea de base, no un parámetro.
- Lo único que pasó descubrimiento y reserva es **cobrar por un riesgo en cripto**: HLP (P57), préstamo en Bitfinex
  (P80) y carry de funding (P15/P21/P45/P74/P76). Juntos, en jun-2023 → oct-2026: +10,6%/año, caída máx 0,07%, peor mes
  −0,07% (`docs/cartera_de_lo_que_pasa.md`).
- **Expectativa honesta para hoy:** ~5-7%/año, poco más que la letra (2025 +4,9%, 2026 +2,1% sobre capital). Es estable,
  no es rápido. El riesgo que queda no está en los precios: que un exchange quiebre, lo hackeen o lo manipulen.

## Objetivo y cómo se sabe que funciona
Una cartera que corre sola, reparte la plata entre estrategias que pasaron las pruebas y reporta cada día.
**Criterio para pasar de papel a real (declarado ahora, no se mueve):** 8 semanas en papel con precios reales y
- rendimiento de la cartera > letra en el período;
- peor día > −0,5% y caída máxima < 2%;
- cero días sin datos sin alerta (ningún módulo muerto en silencio).

## Partes
1. **Núcleo**
   - *Libro*: posición y valor por estrategia y por exchange, un registro por día (SQLite propio, nada de la DB vieja).
   - *Motor de riesgo* (reglas fijas, el código no las puede saltear):
     - máximo 1/3 del capital en un mismo exchange;
     - sin apalancamiento (salvo la cobertura del carry, que es neutral: largo contado = corto perpetuo);
     - si la cartera cae −3% desde el máximo, todo vuelve a dólares estables y avisa;
     - una estrategia que pierde 3 meses seguidos contra la letra se apaga y avisa.
   - *Salud*: cada fuente de datos tiene un tripwire; si no actualiza en 24 h, alerta (la clase de bug que mató M15/SMC).
2. **Conectores por exchange** (Hyperliquid, Bitfinex, Binance): primero solo lectura (datos públicos, como hoy los
   shadows). En real, claves que solo operan y **nunca pueden retirar**.
3. **Estrategias** (cada una con la misma forma: cuánto quiere tener, cuánto ganó hoy, cuánto riesgo tiene):
   - HLP de Hyperliquid (depósito; reutiliza `tools/shadow_hlp.py`);
   - préstamo de USD/USDT en Bitfinex (reutiliza `tools/backtest_p80_prestamo_bitfinex.py`, P129 en cola para USDT);
   - carry de funding Binance + Hyperliquid, solo cuando paga más que la letra (reutiliza `simulate` de P15 y
     `tools/shadow_funding.py`).
   - Reparto inicial: peso igual, respetando el tope por exchange. Sin optimizar pesos sobre el pasado.
4. **Reporte**: mensaje diario por Telegram (lo que dejó cada estrategia en USD, peor día, caída máxima) y un tablero
   web chico. Nada de LLM en el camino de la plata.
5. **Investigación**: la rutina de propuestas sigue, pero ahora alimenta la cartera: una estrategia entra solo si pasó
   descubrimiento + reserva + papel. Buscar **otros motores** (no otro exchange del mismo carry: correlación 0,86-0,96).

## Etapas
| Etapa | Qué | Sale con |
|---|---|---|
| F0 | Este diseño | OK del user |
| F1 | Esqueleto: núcleo + 3 estrategias en papel + reporte diario + tests de frontera (ningún camino de orden real) | papel corriendo solo |
| F2 | 8 semanas en papel | el criterio de arriba |
| F3 | Real chico (USD 100-300), claves sin retiro | OK del user (cuentas y claves las crea él) |
| F4 | Sumar lo que pase y subir capital de a poco | OK del user en cada paso |

## Qué pasa con el AIdan viejo
Se congela: el bot de EUR/USD no vuelve a operar, el código queda en el repo como historia. Las tools de investigación
y los shadows que corren (HLP, funding, loop de hipótesis) se mudan o se reutilizan en AIdan 2.

## Decisiones abiertas (del user)
1. Dónde vive: repo nuevo **privado** (recomendado: el actual es público y ya filtró claves) o carpeta nueva en este.
2. Si la investigación nocturna sigue a 3 por noche o baja a 1 por semana enfocada en motores nuevos.
