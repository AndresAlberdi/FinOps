# Google Cloud — octubre completo y noviembre parcial (1 al 25-nov) frente a septiembre

| Versión | Fecha | Estado |
|---|---|---|
| 0.1 | 2026-11-25 | Lectura de solo SELECT sobre la exportación de facturación a BigQuery. Octubre completo y noviembre 1 al 25 (la exportación llega con retraso de hasta un día: el 25 puede estar incompleto). Cifras agregadas; los resultados crudos están en `datos/gcp/` (ignorado por git). |

**Fuentes.** Exportación de facturación a BigQuery, costo de uso estándar, en UTC:
- Cuenta principal (…3EC8): dataset `billing_export` en `US`, proyecto `novuchatstaging`.
- Cuenta C (…BD7A): dataset `billing_export` en `US`, proyecto de la cuenta C.
- No exportadas: PRETSO (…5B3F) e Hipatia producción (…44F7). Sin medición en este documento.

**Consultas.** Cuatro SELECT por cuenta (`datos/gcp/q-2026-11-{proyecto,creditos,diario,servicio}.sql`), filtro `usage_start_time` de 2026-10-01 a 2026-11-25. Consultadas el 2026-11-25. Crudos en `datos/gcp/2026-11-{P,C}-*.json`.

## 1. Totales por cuenta (USD)

| Cuenta | Mes | Bruto | Créditos | Neto | Días con datos |
|---|---|---|---|---|---|
| Principal (…3EC8) | Oct completo | **30,70** | −30,70 | **0,00** | 31 |
| Principal (…3EC8) | Nov 1–25 | **21,34** | −21,35 | **0,00** | 25 |
| C (…BD7A) | Oct completo | **4,75** | −3,08 | **1,67** | 31 |
| C (…BD7A) | Nov 1–25 | **12,75** | −11,05 | **1,70** | 25 |
| **Total** | Oct completo | **35,45** | −33,78 | **1,67** | |
| **Total** | Nov 1–25 | **34,09** | −32,40 | **1,70** | |

Referencia: septiembre, bruto principal 10,40 y bruto C 24,91 (ver `2026-09-linea-base-cuenta-principal.md` y `…-cuenta-c.md`). Octubre bruto total es **35,45**, frente a 35,31 de septiembre; el peso se mueve de la cuenta C (Gemini) a la principal (instancia mínima de NovuChat) y a RAG.

## 2. Por negocio (docs/06-costos-por-negocio.md, versión 0.3)

| Negocio | Proyectos (cuenta) | Bruto oct | Neto oct | Bruto nov 1–25 | Neto nov 1–25 |
|---|---|---|---|---|---|
| **NovuChat** | `novuchat-demo`, `novuchat-site`, `novuchatstaging` (…3EC8); `novuchatdemo` Gemini (…BD7A) | 31,96 | 1,67 | 22,05 | 1,02 |
| **Hipatia** | `puntosnb` (…3EC8) | 0,03 | 0,00 | 0,00 | 0,00 |
| **AAB1 / WhatsApp-Modular** | `whatsappmodular` (…3EC8); `aab1-landing` sin cargos | 0,38 | 0,00 | 0,31 | 0,00 |
| **Comunes** | `rag-generico` (…BD7A); cargo de factura («Invoice») | 3,09 | 0,00 | 11,73 | 0,68 |
| **SeguroLoTengo** | Ningún proyecto en las exportaciones | 0,00 | 0,00 | 0,00 | 0,00 |
| **PRETSO** | No exportado (…5B3F) | n. d. | n. d. | n. d. | n. d. |
| **Encuéntrame.BO** | `encuentramebo` (…BD7A): costo cero | 0,00 | 0,00 | 0,00 | 0,00 |
| **ManejoQRSimple** | Sin cargos en las exportaciones | 0,00 | 0,00 | 0,00 | 0,00 |

Notas de asignación. `rag-generico` se asigna a «Comunes» según docs/06 (línea «Comunes», RAG-Generico). Si Andres lo asigna a otro negocio, cambia esta tabla y no los totales. `novuchatdemo` (Gemini de producción) se asigna a NovuChat según docs/06.

## 3. Por proyecto y servicio (principales)

| Cuenta | Proyecto | Mes | Bruto | Servicios principales |
|---|---|---|---|---|
| Principal | novuchat-demo | Oct | 26,97 | Cloud Run Functions 17,59; Vertex AI 7,38; Secret Manager 1,66; Cloud Scheduler 0,24 |
| Principal | novuchat-demo | Nov 1–25 | 18,17 | Cloud Run Functions 15,12; Secret Manager 1,93; App Engine 0,75; Cloud Scheduler 0,38; sin Vertex AI |
| Principal | novuchatstaging | Oct / Nov | 2,86 / 2,68 | Secret Manager 1,61 / 1,40; Cloud Run Functions 1,00 / 0,90 |
| Principal | novuchat-site | Oct / Nov | 0,46 / 0,18 | Vertex AI 0,24 (Oct); Secret Manager 0,22 / 0,18 |
| Principal | whatsappmodular | Oct / Nov | 0,38 / 0,31 | Secret Manager |
| Principal | puntosnb | Oct / Nov | 0,03 / 0,00 | Cloud Run Functions |
| C | rag-generico | Oct (desde el 10) / Nov 1–25 | 3,08 / 11,73 | Vertex AI 1,08 / 9,12; Artifact Registry 1,89 / 2,31; Cloud Run 0,11 / 0,30 |
| C | novuchatdemo | Oct / Nov | 1,67 / 1,02 | Gemini API (sin crédito, prepago) |

**Hallazgo a analizar (no es propuesta):** en noviembre, `rag-generico` gasta 9,12 USD en Vertex AI, concentrados en los días 3 al 9 de noviembre (ver §5). Es el mayor movimiento nuevo de la cuenta C.

## 4. Créditos y estado

La exportación trae los importes de cada crédito, **no el saldo** disponible ni el tope. Los saldos los ve solo Andres (Facturación → Créditos).

| Cuenta | Crédito | Tipo | Oct (USD) | Nov 1–25 (USD) |
|---|---|---|---|---|
| Principal | Promoción mensual (`CREDIT_TYPE_MONTHLY`) | PROMOTION | −25,48 | −16,13 |
| Principal | «CPU Time (2nd Gen)» | DISCOUNT (capa gratuita) | −5,22 | −5,22 |
| C | Crédito de prueba («FreeTrialUpgrade») | PROMOTION | −2,97 | −10,75 |
| C | «CPU Allocation Time» | DISCOUNT | −0,11 | −0,30 |

- **Principal:** la promoción mensual cubre el 100 % del bruto de octubre y de noviembre hasta el 25. El ritmo de noviembre (0,65 USD por día) es menor que el de octubre (0,82). El tope y el vencimiento de la promoción siguen **sin verificar** (solo los ve Andres).
- **Cuenta C:** aparece por primera vez un crédito de prueba. Cubrió 3,08 en octubre y 10,75 en noviembre hasta el 25, y ya no cubre todo: el neto es 1,70. Cuando se agote, la cuenta pagará el bruto. **Saldo restante: no disponible en el export; verificar en la consola de facturación (Andres).**

## 5. Noviembre: proyección lineal (estimación, no medición)

Método: promedio diario de los días 1 al 24 de noviembre por 30 días. El día 25 no se usa porque puede estar incompleto.

| Cuenta | Promedio diario (1–24) | Proyección a fin de mes (bruto) | Escenario alterno (promedio 18–24) |
|---|---|---|---|
| Principal | 0,86 | **≈ 25,7** (estimación) | ≈ 28,5 (con el ritmo de la última semana) |
| C | 0,53 | **≈ 15,9** (estimación; sobreestima: la proyección incluye el pico del 3 al 9 de noviembre) | ≈ 2,9 (ritmo de la última semana, 0,10 por día) |
| **Total** | | **≈ 41,6** (estimación) | ≈ 31,4 |

La proyección lineal **no es un pronóstico**: el pico de Vertex AI de la cuenta C pesa mucho en el promedio, y el ritmo de los últimos días es bajo. Ninguna cifra de esta sección cuenta como gasto medido. El neto de noviembre depende del tope de las promociones, que no está verificado.

## 6. Diario (bruto, USD)

Octubre y noviembre diarios están en `datos/gcp/2026-11-{P,C}-diario.json`. Resumen: la principal sube de unos 0,7 USD al día en la primera semana de octubre a unos 0,8–1,0 en noviembre. La cuenta C tiene picos el 12 de octubre (1,02) y del 3 al 9 de noviembre (de 1,0 a 2,7 por día), y después vuelve a ritmo bajo (0,02 a 0,35 por día).

## 7. Huecos de datos

- PRETSO (…5B3F) e Hipatia producción (…44F7): cuentas no exportadas. Sin medición.
- SeguroLoTengo: sin proyectos en las exportaciones de este documento. Su gasto de Google (si existe) está fuera de este alcance.
- Saldos y topes de créditos: no están en el export.
- Noviembre: datos hasta el 25; el día 25 puede estar incompleto por el retraso de la exportación.
- Identidad de la cuenta C: la identidad de solo lectura prevista (`finops-lectura`, `docs/04-accesos.md` §2.2) sigue pendiente. El dataset de la cuenta C solo fue accesible con una cuenta que tiene el rol de propietario del proyecto (ver §8). Se documenta la desviación para decidir el otorgamiento de `roles/bigquery.dataViewer` y `roles/bigquery.jobUser` a la identidad de lectura.

## 8. Costo de la recolección y permisos

- Cuatro consultas de SELECT por cuenta (ocho en total) y ocho previsualizaciones (`--dry_run`, sin coste), facturadas por bytes procesados: unos 37 MB en total (principal 35 MB, cuenta C 2,4 MB). Dentro del primer TiB gratuito al mes (https://cloud.google.com/bigquery/pricing, consultado el 2026-11-25 vía catálogo de precios). **USD 0,00.**
- Identidades usadas (solo lectura de SELECT, sin cambios en ningún recurso): la principal con la cuenta de usuario del titular; la cuenta C con la cuenta de usuario que es propietaria del proyecto de la cuenta C. La cuenta del titular no tiene acceso al dataset de la cuenta C. Esta desviación de `docs/04-accesos.md` se reporta para decisión.
