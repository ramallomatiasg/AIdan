# P147 — Vault LLP de Lighter contra la letra: criterio declarado ANTES de medir (30-dic-2026)

**Hipótesis:** el LLP cobra lo mismo que el HLP (ser la contraparte y liquidar) en otro exchange, y paga más que la letra. Tipo **A**.
**Prior:** bueno en el signo; dudoso en cuánto queda después de poder entrar.
**Ya visto (declarado):** el rendimiento anual que anuncia la API, cerca de 17%. Ningún otro valor de la serie.

## Qué se averiguó antes de declarar (cambia la cuenta)
- Desde ene-2026 **solo entra quien tiene LIT en staking: 1 LIT por cada 10 USDC** (doc de Lighter). Con USD 1.000 hacen falta 100 LIT.
- Salida del vault: 5 minutos según la configuración de la API; sacar el LIT del staking, 3 días.
- Por eso se mide el vault solo (2025) y, en la reserva, **lo que de verdad se puede armar**: vault + LIT con el precio cubierto.

## Datos (verificado: solo cobertura, **ningún retorno mirado**)
API pública de Lighter, sin cuenta: cuota diaria del LLP (16-ene-2025 → hoy), LIT spot (30-dic-2025 →), perpetuo de LIT y su funding por hora
(2-ene-2026 →) → `.cache_p147/`. Letra: DTB3 (`.cache_p148/`), pasada a rendimiento: 365d/(360 − 91d).

## Regla (fija)
- Premio diario = cambio de la cuota − letra − costo de 1% por año (como P57); pesimista 3% por año.
- **Versión armable:** USD 1.000 en el vault, 100 LIT comprados, 100 LIT vendidos en el perpetuo con margen igual a su valor. Capital =
  1.000 + 2 × valor del LIT. Resultado = vault + (spot − perpetuo) + funding cobrado, menos letra y 1% por año sobre todo el capital. El pago
  del staking no se cuenta (no hay serie).

## Muestra
Descubrimiento 18-mar-2025 → 31-dic-2025 (los primeros 60 días afuera). Reserva 2-ene-2026 → 29-dic-2026, solo si pasa.

## Criterio de PASA (los 6, en el descubrimiento)
1. Premio > 0. 2. CI95 bootstrap en bloques de 30 días, inferior > 0. 3. > 0 en las dos mitades. 4. Pesimista > 0.
5. Caída máxima de la cuota mejor que −5%. 6. Peor día mejor que −2%.
**Reserva:** 1, 2, 5 y 6 del vault solo, y **7: premio de la versión armable > 0**.
Descriptivo: por trimestre, correlación mensual con HLP y con el carry, versión con LIT sin cubrir.

## Límites
Historia corta y un solo exchange nuevo. Hackeo o falla del contrato no están en la serie. No se cuentan puntos ni regalos.

## Si NO PASA
Cerrado: no se prueban otros vaults de Lighter ni otra cobertura.
