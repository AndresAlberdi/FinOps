# Identidades de solo lectura que faltan (resumen público)

| Dato | Valor |
|---|---|
| Fecha | 2027-01-01 |
| Estado | Borrador. Guardián y `seguridad`: aprobada con condiciones, salvo el bloque de Meta, rechazado tal como está |
| Costo | USD 0 previsto; no ahorra, permite medir |

| Bloque | Qué es | Dueño |
|---|---|---|
| G1 a G3 | Lectura de las exportaciones de facturación de Google | FinOps y NovuChat |
| O1 | Lectura de costos en OCI | n8n/OCI |
| M1 | Lectura de costos en Meta (pendiente de rediseño) | WhatsApp-Modular |
| H1 | Lectura de facturación de GitHub | Titular |

Reglas: solo lectura y solo de costos, sin claves estáticas de nube, permiso en el recurso más pequeño, cada creación con su botón. Para Anthropic y n8n se recomienda no crear identidad.

La versión completa, con el detalle, está fuera de git en la carpeta principal: `datos/notas-2027-01-01/propuestas/transversal/2027-01-identidades-de-solo-lectura.md`.
