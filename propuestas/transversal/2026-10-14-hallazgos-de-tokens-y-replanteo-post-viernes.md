# Encargo para la sesión de FinOps-Ecosistema: incorporar los hallazgos del 14-oct y replantear actividades después del viernes

Origen: Andres, 14-oct-2026. Escrito en FinOps por excepción expresa de Andres desde la sesión «laughing-bhaskara» (SeguroLoTengo); lo adopta y ejecuta la sesión de FinOps.
Insumo medido: `mediciones/claude/2026-10-14-consumo-de-tokens.md`.
Decisión ya tomada: Andres autorizó leer solo contadores de tokens de `~/.claude/projects` (nunca contenido); resuelve la decisión 4 de la auditoría del 10-oct.

## Hallazgos (medidos, margen ±30 %)
1. **El plan Max 20x rinde ~30 veces lo que rinden los créditos de uso.** Ventana semanal 09→14-oct ≈ 1.600 USD equivalentes a
   tarifa de API contra 200 USD/mes del plan. Los créditos se cobran a tarifa de API: 64 USD ≈ 4 % de una semana del plan.
2. **El gasto es el contexto, no el modelo.** >90 % del volumen es relectura de caché; ~300.000 tokens de contexto por llamada
   en las sesiones largas; costo medio ≈ 0,064 USD por llamada. Con 100.000 de contexto, cerca de un tercio.
3. **Sonnet 5.5 pesa ~2.760 de ~4.030 USD equivalentes (1–14 oct); Opus 5.5 ~930; Fable casi nada.** El modelo por rol ya estaba bien aplicado.
4. **Sesiones con más gasto:** SeguroLoTengo «v5-analysis» ≈ 771; NovuChat «rearquitectura» ≈ 718; «cartera de clientes» ≈ 559;
   «chat-tone» ≈ 406; NovuChat principal ≈ 367. Son sesiones largas retomadas, como anticipó la auditoría del 10-oct.
5. **El 14-oct el plan se agotó y entraron los créditos:** en menos de una hora se gastaron ~50 USD. Con el tope mensual en 60 USD
   el saldo comprado no era utilizable; Andres lo subió a 120 USD el mismo día. Recarga automática desactivada.
6. **La serie diaria de cuota tiene un hueco:** la tarea `finops-serie-cuota-diaria` se pausó el 14-oct (y `app-check-hipatia`)
   para frenar gasto. Reactivar el viernes 16-oct después de las 04:00 (reinicio semanal a las 08:00 UTC).

## Recomendaciones (para que Andres replantee sus actividades)
1. **Una tarea = una sesión corta; no retomar sesiones largas tras una pausa** (con créditos la caché dura 5 minutos).
   Llevar el estado en archivos (bitácora, encargos), no en el historial.
2. **Tope de contexto de trabajo ~100.000 tokens** y cerrar la sesión al terminar el bloque; las 5 sesiones de mayor gasto
   son las que más lo superaron.
3. **Máximo 1 sesión escritora a la vez** (3 como techo absoluto, según la auditoría) y sin agentes ni workflows en paralelo
   salvo necesidad probada; cada subagente recarga CLAUDE.md y memoria.
4. **Medir cada bloque:** leer `get_usage` al empezar y al terminar y anotar el gasto real (así se afinan las estimaciones).
5. **Usar los créditos solo como desborde**, con tope mensual y recarga automática apagada; trabajo pesado dentro de la semana del plan.
6. **Reservar el plan para lo que más rinde:** planificar con Opus en una sesión corta; ejecutar con Sonnet a esfuerzo `medium`;
   exploración con Haiku.
7. **Pausar las tareas programadas que no sean de producción** cuando la cuota esté cerca del 100 %.
8. **Ofrecer la medición de tokens como tarea periódica de FinOps** (script de solo contadores, informe semanal a `~/CLAUDE_DESCARGAS/`).
   El script está en el scratchpad de la sesión «laughing-bhaskara»; FinOps debe escribir el suyo, revisado, en su carpeta.
9. **Contratación:** no hay plan individual superior a Max 20x; Team premium rinde ~6× Pro por 100–125 USD (peor por dólar).
   Ver la comparación de planes y la discrepancia de precio del asiento premium (125 vs 150 USD) antes de decidir.

## Qué debe hacer la sesión de FinOps
- Registrar estos hallazgos en su estado/bitácora y enlazar el informe de tokens.
- Marcar resuelta la decisión 4 de la auditoría del 10-oct y reflejar el hueco de la serie diaria (14→16-oct).
- Proponer a Andres el replanteo de actividades después del viernes, priorizando por ventana semanal y no por urgencia percibida.
- Costo: sesión corta, Sonnet, esfuerzo medio, sin agentes. Tope sugerido 2 USD.
