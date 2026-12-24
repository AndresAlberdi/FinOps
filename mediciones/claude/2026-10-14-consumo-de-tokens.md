# Consumo de tokens de Claude Code: 1 a 14-oct-2026 (solo contadores)

Autorizado por Andres el 14-oct-2026: leer de `~/.claude/projects` solo los contadores de tokens
(`usage`, modelo, fecha, proyecto), nunca el contenido. Hecho desde la sesión «laughing-bhaskara».
Cubre solo las sesiones de esta máquina. 62.862 llamadas contadas, deduplicadas por id de mensaje y petición.

## Método
Costo equivalente a tarifa de API, con los precios de platform.claude.com/docs/en/about-claude/pricing
(Opus 5.5 4/20 USD por millón, Sonnet 5.5 2/10, Opus 5 5/25, Fable 5.1 10/50; lectura de caché y escritura de
caché a 5 min según la tabla). **Supuestos:** toda la escritura de caché se tarifó a 5 min; los créditos de uso se
cobran a tarifa de API. Margen de error estimado: ±30 %.

## USD equivalentes a tarifa de API por día (UTC)
| Día | USD | Día | USD |
|---|---|---|---|
| 01-oct | 456 | 08-oct | 90 |
| 02-oct | 469 | 09-oct | 400 |
| 03-oct | 332 | 10-oct | 473 |
| 04-oct | 231 | 11-oct | 356 |
| 05-oct | 388 | 12-oct | 360 |
| 06-oct | 183 | 13-oct | 74 |
| 07-oct | 126 | 14-oct (parcial) | 95 |

Por modelo (1 al 14-oct): Sonnet 5.5 ≈ 2.760 · Opus 5.5 ≈ 930 · Opus 5 ≈ 205 · Fable 5.1 ≈ 137 · resto ≈ 0.

## Proyectos con más consumo (USD equivalentes)
SeguroLoTengo, sesión «v5-analysis» ≈ 771 · NovuChat «rearquitectura» ≈ 718 · NovuChat «cartera de clientes» ≈ 559 ·
NovuChat «chat-tone» ≈ 406 · NovuChat principal ≈ 367 · ChatBotRAG ≈ 150 · NovuChat «byoc-docs» ≈ 133 ·
WhatsApp-Modular ≈ 122 · SeguroLoTengo «Integración Bancard» ≈ 105 · Hipatia ≈ 98.

## Lectura
- **Más del 90 % del volumen es lectura de caché**: cada llamada relee el contexto entero. El promedio ronda
  300.000 tokens de contexto por llamada en las sesiones largas (p. ej. 12-oct: 1.408 M de lectura de caché en 4.595 llamadas de Sonnet).
- Costo medio por llamada ≈ 0,064 USD. Con el contexto en 100.000 en vez de 300.000, bajaría a cerca de un tercio.
- Ventana semanal del plan (viernes 09-oct 08:00 UTC hasta que se agotó, 14-oct): ≈ 1.600 USD equivalentes a tarifa de API,
  frente a 200 USD/mes del plan. Es decir, el plan rinde del orden de 30 veces lo que rinden los créditos por el mismo dinero.
- Verificación cruzada: el 14-oct el cálculo da ≈ 95 USD y la consola mostró ≈ 59 USD de créditos gastados ese día
  (el resto cayó dentro del cupo del plan). El orden de magnitud es coherente.
