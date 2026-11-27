# Meta WhatsApp Cloud API — costo de octubre completo y noviembre 1–25 de 2026 (BLOQUEADA)

| Versión | Fecha de consulta | Estado |
|---|---|---|
| 0.1 | 2026-11-25 | **Sin datos de octubre ni de noviembre.** La recolección no se pudo ejecutar. Ninguna cifra de este documento es una medición del período |

Período pedido: octubre 2026 completo y noviembre 1–25 de 2026. Fuentes previstas: `pricing_analytics` de la Graph API (`scripts/meta/pricing_analytics.py`) y el CSV de Facturación de Meta que baja Andres cada mes.

## Costo: no medido

| Período | Costo | Tipo de cifra |
|---|---|---|
| Septiembre 2026 | USD 0,06 (total de las WABA de Andres; real 0,0452 y estimado 0,0113) | Medido (`mediciones/meta/2026-10-plan-linea-base.md`) |
| Octubre 2026 | **no medido** | — |
| Noviembre 1–25 | **no medido** | — |

No se proyecta ningún importe: sin datos no hay estimación. Como referencia de lo que cambia en octubre, desde el 1 de octubre de 2026 los mensajes de servicio fuera de la ventana de 24 h se cobran, y la autenticación (OTP) se cobra desde el primer mensaje.

## Por qué no se midió (bloqueos)

1. **No hay token de este proyecto.** `datos/meta/` está vacío: no existe `datos/meta/token` ni `datos/meta/wabas.txt`. `scripts/meta/pricing_analytics.py` no puede correr.
2. **No se usó el token de otro proyecto.** El comando `costos:meta` de WhatsApp-Modular usa su propio token. La línea base de este proyecto prohíbe usar tokens ajenos (mínimo privilegio), así que no se ejecutó.
3. **No hay CSV de Facturación de octubre** en `~/Descargas` ni en `~/CLAUDE_DESCARGAS` (revisión de nombres de archivo, sin abrir ninguno).

## Qué se necesita de Andres (una de dos vías)

- **Vía A (token de este proyecto):** un token de solo lectura de Meta guardado con `scripts/meta/guardar_token.sh` (paso que hace una persona, sin mostrar el valor) y la lista de WABA en `datos/meta/wabas.txt`. Con eso Claude corre el script de octubre y de noviembre 1–25.
- **Vía B (sin token):** el CSV de Facturación de Meta de octubre y de noviembre hasta la fecha, descargado por Andres. Es el cierre exacto de las cinco WABA sin costo real por la API.

## Costo de la recolección

Ninguna consulta paga. Ninguna llamada se hizo a la Graph API.

## Huecos

Octubre y noviembre: sin datos. Lista de WABA de este proyecto: no existe. Vigencia del token de WhatsApp-Modular: vence el 2026-11-30 (según la línea base), pero no se usa.

## Actualización 2026-11-25: cifras de WhatsApp-Modular (`costos:meta`, solo lectura; llegan solo agregados)

Fuente: sesión «WhatsApp-Modular sesión principal», con el token de AAB1 (vence el **30-nov**; no sale de ese proyecto). WABA por sus últimos 4 dígitos. Costo **real** solo para …2820 (la WABA de la empresa dueña de la app); el resto es **estimado** (volumen × tarifa de Bolivia), noviembre hasta el 25.

| WABA | Dueño / paga | Octubre (USD) | Noviembre 1–25 (USD) | Tipo |
|---|---|---|---|---|
| …2820 (OTP, AAB1) | Andres | 0,136 (12 mensajes, autenticación PY/BO) | 0 | **real** |
| …1573 SeguroLoTengo | Andres | 0,034 (43 msj; +40 sin tarifa PY) | 0,011 (4 msj; +3 sin tarifa) | estimado |
| …1048 NovuChat | Andres | 0,170 (133 msj) | 0,011 (25 msj) | estimado |
| …3951 Bellido | Andres | 0,836 (824 msj, 74 utilidad) | 0,791 (668 msj, 70 utilidad) | estimado |
| …4125 Silvana | **paga ella** | 0,147 (612 msj) | 0,090 (204 msj) | estimado |
| …7545 Platinum | — | el token no la lista | — | ignorada (no es cliente) |

- **Total a cargo de Andres (real + estimado):** octubre ≈ **1,18** y noviembre 1–25 ≈ **0,81** USD. Todo son centavos; Bellido es el 70–97 % del total.
- **El cobro de 0,16 USD del 25-nov en AAB1** (visto por Andres en Actividad de pago, Visa ••6404) **no coincide** con los 0,136 de octubre: hay que confirmarlo con el CSV de Facturación de AAB1.
- **Faltan:** CSV de Facturación para …1573 (sin tarifa PY), …3951 y …1048 (validar estimados) y las WABA que el script no cubre (Q'Taco, Casa Bermejo, Walisuma, cliente04; Walisuma y Q'Taco no tienen método de pago en la consola).
- **Riesgo:** si el token de AAB1 no se renueva antes del 30-nov, noviembre cerrado no se podrá medir con este método (renovarlo es un paso de Andres en Meta).

## Actualización 2026-11-27: cobros reales leídos por Andres en Facturación y pagos (captura, sin CSV)

Rango 1-oct a 27-nov, vía WhatsApp-Modular:

| Cuenta | Cobros | Detalle |
|---|---|---|
| AAB1 (…4516) | **1** | 25-nov, **USD 0,16**, Visa ••6404, pagado |
| SeguroLoTengo (…9014) | **1** | 25-nov, **USD 0,46**, Visa ••6487, pagado |

- **Total realmente cobrado en el rango: USD 0,62.** Sin más cobros en esas dos cuentas.
- **Conciliación:** el costo real de octubre por API de la WABA …2820 fue 0,136; el cobro de AAB1 es 0,16 (diferencia 0,024, ¿impuesto?, no probado). El estimado de SeguroLoTengo (…1573: octubre 0,034 + noviembre 0,011, solo Bolivia) quedó muy por debajo del cobro real de 0,46, que **incluye Paraguay** (40 + 3 mensajes sin tarifa en la estimación): **la estimación de Paraguay subestima**; el costo de la cuenta de SeguroLoTengo es unos 0,46 y no 0,05.
- **No consultados:** …1048 (NovuChat), …3951 (Bellido) y otras; sus cifras siguen siendo estimadas (~0,81 en noviembre, ~1,0 en octubre para NovuChat con Bellido), sin cobro real visto (en la lista de cuentas figuraban con saldo pendiente 0,00).
- **Token de AAB1 renovado el 27-nov** (vence el 26-ene-2027, cubre las 10 WABA y la de SeguroLoTengo).

## Cierre 2026-11-27: cobros reales de las cuentas restantes (capturas de Andres, 1-oct a 27-nov)

| Cuenta de mensajes | Cobros | Detalle |
|---|---|---|
| NovuChat (…1048, «De NovuChat Produccion», Visa ••6487) | 1 | 25-nov, **USD 0,51**, pagado; saldo 0,00 |
| NovuChat (…4125, «De NovuChat», Visa ••6404) | 0 | sin transacciones en el período |
| Dr. Andrés Bellido (Visa ••6487) | 1 | 5-nov, **USD 1,04**, pagado; **saldo pendiente USD 0,58** |
| Casa Smart Bermejo (Visa ••9221) | — | **No es de Andres**: tiene su propia tarjeta; aparece en su Meta Business, no se le suma costo |
| Walisuma y Q'Taco | — | sin método de pago: no pueden tener cobros |

- **Total cobrado de verdad (1-oct a 27-nov): USD 2,17** (AAB1 0,16 + SeguroLoTengo 0,46 + NovuChat 0,51 + Bellido 1,04) y 0,58 de saldo de Bellido, **que Andres pagó el 27-nov** (total efectivamente pagado: **USD 2,75**). Todo con las Visa ••6404 y ••6487.
- **Validación de las estimaciones:** Bellido estimado 1,63 (0,836 + 0,791) frente a 1,62 real (1,04 + 0,58): **acierta**. NovuChat …1048: estimado 0,18 frente a 0,51 real (subestima, probablemente mensajes fuera de Bolivia o plantillas de otra categoría). …4125: estimado 0,24 frente a 0 real (el volumen fue de servicio, sin cobro). SeguroLoTengo: subestimaba Paraguay (ver arriba).
- **Aclaración de Andres:** «Silvana paga» es lo mismo que «NovuChat paga»: Silvana y él comparten las tarjetas. No es un tercero.
