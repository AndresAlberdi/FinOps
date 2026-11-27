# OCI — medición de octubre completo y noviembre 1–25 de 2026 (costo leído en la consola; resto bloqueado)

| Versión | Fecha de consulta | Estado |
|---|---|---|
| 0.1 | 2026-11-25 | **Sin datos de octubre ni de noviembre.** La recolección no se pudo ejecutar. Ninguna cifra de este documento es una medición del período |

Período pedido: octubre 2026 completo y noviembre 1–25 de 2026. Fuente prevista: Usage API y consultas de solo lectura de la CLI de OCI, región `us-ashburn-1`, perfil `finops`.

## Actualización 2026-11-25: costo leído en la consola (por Andres, captura de pantalla)

Fuente: consola de OCI → Cost Management → Cost analysis (rango 30-sep a 25-nov, diario, por servicio), mostrada por Andres. No es una consulta de la CLI.

- **Costo acumulado del 30-sep al 25-nov: USD 0,09.** Octubre y la primera quincena de noviembre: 0,00.
- **Desde ~el 19–20 de noviembre aparecen cargos diarios de Object Storage de 0,01 a 0,02 USD** (cinco días seguidos hasta el 24-nov). Los demás servicios (cómputo, bloque, red, telemetría) en 0,00.
- **Lectura (estimación, por verificar):** el bucket de respaldos habría superado los 20 GB gratuitos hacia el 19–20-nov, como se anticipó el 1-oct (tope «hacia mediados de noviembre») porque la retención de 14 días no se aplicaba. Al ritmo actual (~0,02 USD por día) son centavos al mes, pero sigue creciendo mientras no haya retención.
- **Bucket de respaldos (captura de la consola, 2026-11-25):** `respaldos-proyectoa`, creado el 22-ago, nivel Standard, privado, **18,86 GiB** (≈20,25 GB decimales) en **1.180 objetos**; sin versionado ni auto-tiering. Los 20 GB gratuitos se superaron por unos 0,25 GB, lo que cuadra con los cargos desde el 19–20-nov. Crecimiento desde el 1-oct (3,25 GiB): ≈15,6 GiB en 55 días, **≈0,28 GiB por día (~8,5 GiB al mes)**. A la tarifa de lista de Object Storage (por verificar con fecha) cada mes adicional suma centavos; el riesgo es de higiene, no de costo. La regla de retención/ciclo de vida no figura en la pestaña Details (falta ver Management); el crecimiento sugiere que no se aplica.
- **Pendiente de verificar (ya no es el tamaño):** si existe regla de retención o de ciclo de vida (pestaña Management) y si existe regla de retención o ciclo de vida (se pidió a Andres una captura de Object Storage → Buckets). Cómputo A1 y memoria: sin leer.
- **CLI instalada** en `datos/oci/venv` (ignorado por git, v3.97.1), pero la sesión de OCI no se renovó: el inicio de sesión por CLI no se completó; la vía de consola alcanzó para el costo.

## Costo: no medido (estado anterior, hasta la lectura de arriba)

| Período | Costo | Tipo de cifra |
|---|---|---|
| Agosto 2026 | USD 0,00 | Medido (`mediciones/oci/2026-09-linea-base.md`) |
| Septiembre 2026 | USD 0,00 | Medido (ídem) |
| Octubre 2026 | **no medido** | — |
| Noviembre 1–25 | **no medido** | — |

No se proyecta ningún importe: sin datos no hay estimación.

## Por qué no se midió (bloqueos)

1. **La CLI de `oci` no está instalada** en este equipo (`oci: orden no encontrada`). El SDK de Python `oci` tampoco está disponible.
2. **La sesión de OCI venció.** El token del perfil `finops` (`~/.oci/sessions/finops/token`, sin leer su contenido) tiene vencimiento el **2026-10-04 06:06 UTC**. Desde entonces no hay sesión válida. Renovarla exige un inicio de sesión en navegador, que solo puede hacer Andres.
3. **Verificación de identidad no realizada:** sin CLI no se pudo ejecutar `oci iam user get` antes de consultar.

## Umbrales que quedan sin verificar (estado al 2026-10-01)

| Concepto | Último dato | Qué falta verificar |
|---|---|---|
| Object Storage, bucket de respaldos | 3,25 GiB el 2026-10-01 (de 20 GB gratuitos) | Tamaño actual. Con el crecimiento de octubre (183 a 326 MiB en cuatro días), el tope de 20 GB podía alcanzarse hacia mediados de noviembre. **Prioridad**: sin la medición, este riesgo no se puede descartar |
| Retención de 14 días en el bucket | No aplicada el 2026-10-01 (328 objetos con más de 14 días) | Si la regla de retención o de ciclo de vida se aplicó después |
| Cómputo A1 (OCPU y GB-hora) | 96–99 % de lo gratuito en agosto y septiembre | Uso de octubre y noviembre; cualquier exceso se cobra |
| Condición de recuperación por inactividad | Memoria p95 de 21,5 % (umbral 20 %) el 2026-10-01 | Memoria y CPU actuales. No se propone ninguna limpieza sin hablar con los dueños |

## Pasos para completar la medición (los ejecuta Claude tras la autorización de Andres)

1. Instalar la CLI de OCI en este equipo (acción de software; requiere autorización).
2. Renovar la sesión del perfil `finops` (acción de Andres en el navegador).
3. Verificar la identidad con una consulta de solo lectura.
4. Consultar el Usage API de octubre completo y de noviembre 1–25, y el tamaño del bucket.

## Costo de la recolección

Ninguna consulta paga. Ninguna llamada se hizo a OCI.

## Huecos

Octubre y noviembre completos: sin datos. Tamaño del bucket y retención: sin verificar desde el 2026-10-01.
