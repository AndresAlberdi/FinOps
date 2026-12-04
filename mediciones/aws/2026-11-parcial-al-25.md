# AWS — octubre completo y noviembre parcial al 25 (cuenta demo …8663)

Lectura: Cost Explorer y Budgets con el perfil de solo lectura `finops-lectura`, 2026-11-25. Cifras en USD, costo no mezclado, agregadas. El resumen consolidado de la cuenta de producción (…7115) no se lee por separado: la factura consolidada se paga por la cuenta demo.

| Servicio | Octubre completo | Noviembre 1–25 |
|---|---|---|
| AWS Amplify | 35,49 | 29,79 |
| AWS WAF | 18,50 (desde el 12/10) | 33,58 |
| AWS KMS | 2,03 | 3,33 |
| Secrets Manager | 1,64 | 1,65 |
| Rekognition | 1,63 | — |
| Transfer Family | 0,95 | 1,14 |
| CloudWatch | 0,01 | 1,75 |
| Cost Explorer | 0,55 | 0,10 |
| Resto (S3, DynamoDB, SES) | 0,27 | 0,23 |
| **Total** | **61,07** (factura ya pagada el 2026-11-15) | **71,57** |

- **Proyección de noviembre:** 88,54 (Cost Explorer) y 89,53 (Budgets). Es estimación, no resultado.
- **Presupuestos:** mensual 50 → gastado 73,62, previsto 89,53 (**superado**); firewall 30 → gastado 23,89, previsto 29,01 (dentro, al 97 % de lo previsto); identidad 20 → 0,00 (intacto).
- **Lectura:** el gasto mensual ya no cabe en el presupuesto de 50. Dos partidas explican casi todo el salto frente a septiembre (5,30): WAF (control protegido, `docs/03` §1.4) y Amplify (única palanca candidata). WAF cuesta ~0,92 por día en octubre (desde el 12/10) y ~1,34 por día en noviembre: **subió el ritmo diario**, la causa (más reglas o más solicitudes) no está medida. Amplify: 35,49 en octubre y 29,79 en 25 días de noviembre (ritmo similar, ~36 proyectado).
- **Corrección importante (Cost Explorer por tipo de uso, 2026-11-25):** la línea «AWS Amplify» incluye un **WAF propio de Amplify** (`AmplifyWAF`): 16,65 en octubre y **24,00 en noviembre**. El WAF total (AWS WAF 33,58 + AmplifyWAF 24,00) es **57,58 de los 71,57 (80 %)** de noviembre. Lo que sí es de Amplify propiamente: compilaciones 18,28 en octubre y **3,55 en noviembre** (bajaron ~80 %, la palanca de las ramas `staging` y `pruebas` ya rindió), cómputo de alojamiento 0,51 → 1,16 y salida de datos 0,04 → 1,03.
- **Consecuencia:** Amplify ya no es una palanca de ahorro relevante (quedan 3,55 de compilaciones). Casi todo el gasto es WAF, control protegido (`docs/03` §1.4): no se propone apagarlo. Lo analizable es su **configuración** (reglas y volumen de solicitudes) con la propuesta de control de costo del WAF ya escrita, sin quitar protección. Sin esto, el presupuesto de 50 no es alcanzable: el gasto mensual realista es ~90.
- **Sin ahorro medido todavía** (invariante 8): ninguna propuesta de AWS está ejecutada.
- **No leído:** la consola de pagos de AWS (sesión caducada y exige credenciales de Andres), por lo que el estado de pago de la factura de noviembre (se emite a inicios de diciembre) no está verificado.

## Corrección y cierre de noviembre (lectura del 2026-12-01)
- **Corrección de rótulo:** las cifras de arriba (71,57 al 25-nov) son el total de **las dos cuentas** de la organización, no solo de la demo.
- **Noviembre completo (estimado, Cost Explorer, costo no mezclado):** cuenta de producción 60,07 + cuenta de pruebas/demo 34,54 = **94,61 USD**. Principales: WAF 42,06; Amplify 38,92 (incluye su WAF propio); Transfer Family 4,44; KMS 4,18; CloudWatch 2,45; Secrets Manager 2,07. Supera la proyección de 88,5–89,5.
- Estado de pago de la factura de noviembre: no verificado (se emite a inicios de diciembre).
